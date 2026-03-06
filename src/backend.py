import os
import io
import uuid
import time
import yaml
from datetime import datetime, timezone
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import uvicorn

from google import genai
from google.genai import types
from google.genai.errors import ClientError
from pypdf import PdfReader
from pymongo import MongoClient
from pinecone import Pinecone, ServerlessSpec
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

# ------------- Configuration & validation -------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "default-index")
MONGO_URI = os.getenv("MONGODB_URI")
EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001")
GEN_MODEL = os.getenv("GEN_MODEL", "gemini-2.5-flash-lite")

missing = [k for k, v in {
    "GEMINI_API_KEY": GEMINI_API_KEY,
    "PINECONE_API_KEY": PINECONE_API_KEY,
    "MONGODB_URI": MONGO_URI,
}.items() if not v]

if missing:
    raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")

with open("config/prompts.yaml", "r") as f:
    prompt_template = yaml.safe_load(f)

# ------------- Initialize services -------------
pc = Pinecone(api_key=PINECONE_API_KEY)

# Use .names() for Pinecone v3+ SDK compatibility
if INDEX_NAME not in pc.list_indexes().names():
    pc.create_index(
        name=INDEX_NAME,
        dimension=768,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1")
    )

index = pc.Index(INDEX_NAME)

mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000)
db = mongo_client["rag_streamlit_app"]
chat_collection = db["chat_history"]

# Create indexes for faster queries
chat_collection.create_index("user_id")
chat_collection.create_index([("timestamp", -1)])


# ------------- Backend logic -------------
class RAGBackend:
    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)

    def _call_with_retry(self, func, *args, **kwargs):
        """Retry wrapper with exponential backoff for transient rate-limit errors."""
        for attempt in range(5):
            try:
                return func(*args, **kwargs)
            except ClientError as e:
                msg = str(e)
                if ("429" in msg or "rate" in msg.lower()) and attempt < 4:
                    time.sleep((2 ** attempt) + 1)
                    continue
                raise

    def _extract_embedding(self, response) -> Optional[list]:
        """Extract embedding values from response with fallback handling."""
        if hasattr(response, "embeddings") and response.embeddings:
            emb = (
                getattr(response.embeddings[0], "values", None)
                or getattr(response.embeddings[0], "embedding", None)
            )
            if emb is not None:
                return emb
        return getattr(response, "values", None) or getattr(response, "embedding", None)

    def verify_user(self, user_id: Optional[str] = None) -> dict:
        user_collection = db["users"]
        if user_id:
            result = user_collection.find_one_and_update(
                {"_id": user_id},
                {"$set": {"last_login": datetime.now(timezone.utc)}},
                return_document=True,
            )
            if result:
                return {"user_id": user_id, "status": "Verified"}
            return {"user_id": None, "status": "Invalid ID"}

        new_id = str(uuid.uuid4())
        user_collection.insert_one({
            "_id": new_id,
            "creation_date": datetime.now(timezone.utc),
            "last_login": datetime.now(timezone.utc),
        })
        return {"user_id": new_id, "status": "Created"}

    def _extract_text_from_pdf_bytes(self, pdf_bytes: bytes) -> str:
        """Extract text from PDF bytes."""
        try:
            reader = PdfReader(io.BytesIO(pdf_bytes))
            return "".join((page.extract_text() or "") for page in reader.pages)
        except Exception:
            return ""

    def ingest_data(self, files: List) -> int:
        """
        Ingest files and create embeddings.
        Accepts both dict format {"name": ..., "data": ...} and Streamlit UploadedFile objects.
        Returns number of vectors upserted.
        """
        documents = []
        for f in files:
            if hasattr(f, "name") and hasattr(f, "read"):
                # Streamlit UploadedFile
                name = f.name
                data = f.read()
            else:
                # Dict format (used by FastAPI route)
                name = f.get("name", "unknown")
                data = f.get("data", b"")

            if name.lower().endswith(".pdf"):
                text = self._extract_text_from_pdf_bytes(data)
            else:
                try:
                    text = data.decode("utf-8")
                except Exception:
                    text = ""

            if text.strip():
                documents.append({"text": text, "source": name})

        vectors = []
        for doc in documents:
            chunks = self.splitter.split_text(doc["text"])
            for i, chunk in enumerate(chunks):
                res = self._call_with_retry(
                    self.client.models.embed_content,
                    model=EMBED_MODEL,
                    contents=chunk,
                    config=types.EmbedContentConfig(
                        task_type="retrieval_document", output_dimensionality=768
                    ),
                )

                emb_values = self._extract_embedding(res)
                if emb_values is None:
                    continue

                vectors.append({
                    "id": f"{doc['source']}_{i}_{uuid.uuid4().hex[:8]}",
                    "values": emb_values,
                    "metadata": {"text": chunk, "source": doc["source"]},
                })
                time.sleep(0.05)

        for i in range(0, len(vectors), 500):
            index.upsert(vectors=vectors[i : i + 500])

        return len(vectors)

    # Small sets for zero-cost local intent detection
    _GREETINGS = frozenset({
        "hi", "hello", "hey", "howdy", "hiya", "sup", "what's up", "whats up",
        "good morning", "good afternoon", "good evening", "greetings", "yo",
    })
    _FAREWELLS = frozenset({
        "bye", "goodbye", "see you", "see ya", "later", "take care", "cya",
        "good night", "goodnight", "farewell",
    })
    _THANKS = frozenset({
        "thanks", "thank you", "thank you so much", "thx", "ty", "cheers",
        "appreciated", "much appreciated",
    })

    def _classify_intent(self, query: str) -> str:
        """
        Cheaply classify query intent without any API call.
        Returns: 'greeting' | 'farewell' | 'thanks' | 'rag'
        """
        normalised = query.strip().lower().rstrip("!.,?")
        if normalised in self._GREETINGS:
            return "greeting"
        if normalised in self._FAREWELLS:
            return "farewell"
        if normalised in self._THANKS:
            return "thanks"
        return "rag"

    _CANNED = {
        "greeting": "Hello! How can I help you today?",
        "farewell": "Goodbye! Feel free to come back if you have more questions.",
        "thanks":   "You're welcome! Let me know if there's anything else I can help with.",
    }

    def get_answer(self, query: str, user_id: str) -> str:
        """Classify intent, then either return a canned reply or run the RAG pipeline."""
        # 0. Handle small-talk locally — no embeddings, no LLM call
        intent = self._classify_intent(query)
        if intent in self._CANNED:
            answer_text = self._CANNED[intent]
            chat_collection.insert_one({
                "user_id": user_id,
                "user_query": query,
                "bot_response": answer_text,
                "timestamp": datetime.now(timezone.utc),
            })
            return answer_text

        # 1. Embed the query
        embed_res = self._call_with_retry(
            self.client.models.embed_content,
            model=EMBED_MODEL,
            contents=query,
            config=types.EmbedContentConfig(
                task_type="retrieval_query", output_dimensionality=768
            ),
        )

        emb_values = self._extract_embedding(embed_res)
        if emb_values is None:
            raise RuntimeError("Failed to obtain query embedding.")

        # 2. Retrieve relevant chunks from Pinecone (top_k=3 to save tokens)
        results = index.query(vector=emb_values, top_k=3, include_metadata=True)
        matches = (
            results.get("matches", []) if isinstance(results, dict) else results.matches
        )

        # 3. Fetch last 3 turns of chat history only (keeps prompt small)
        history_docs = list(
            chat_collection.find(
                {"user_id": user_id},
                {"_id": 0, "user_query": 1, "bot_response": 1, "timestamp": 1},
            )
            .sort("timestamp", -1)
            .limit(3)
        )[::-1]

        history_str = "\n".join(
            f"User: {c.get('user_query', '')}\nAI: {c.get('bot_response', '')}"
            for c in history_docs
        )

        # 4. Build context from high-scoring matches, capped at 800 chars each
        scored_matches = [
            m for m in matches
            if m.get("score", 0) > 0.6
            and "metadata" in m
            and "text" in m["metadata"]
        ]
        context_texts = [m["metadata"]["text"][:800] for m in scored_matches]
        source_names = ", ".join(
            dict.fromkeys(m["metadata"].get("source", "unknown") for m in scored_matches)
        ) or "None"
        context_str = "\n\n".join(context_texts)

        # 5. Format the prompt template with actual runtime values
        if context_texts:
            prompt = prompt_template["rag_prompt"].format(
                query=query,
                context=context_str,
                history=history_str,
                sources=source_names,
            )
        else:
            prompt = prompt_template["fallback_prompt"].format(
                query=query,
                history=history_str,
            )

        # 6. Generate response
        gen_res = self._call_with_retry(
            self.client.models.generate_content, model=GEN_MODEL, contents=prompt
        )

        answer_text = getattr(gen_res, "text", None)
        if not answer_text and hasattr(gen_res, "outputs") and gen_res.outputs:
            answer_text = getattr(gen_res.outputs[0], "content", None) or getattr(
                gen_res.outputs[0], "text", None
            )
        if not answer_text:
            answer_text = str(gen_res)

        # 7. Persist conversation turn
        chat_collection.insert_one({
            "user_id": user_id,
            "user_query": query,
            "bot_response": answer_text,
            "timestamp": datetime.now(timezone.utc),
        })

        return answer_text


# ------------- FastAPI app & routes -------------
app = FastAPI(title="RAG Backend")
backend = RAGBackend()


class AskRequest(BaseModel):
    query: str
    user_id: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/verify_user")
def route_verify_user(user_id: Optional[str] = None):
    try:
        return backend.verify_user(user_id=user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest")
async def route_ingest(files: List[UploadFile] = File(...)):
    """Ingest uploaded files and create vector embeddings."""
    try:
        to_process = []
        for f in files:
            content = await f.read()
            to_process.append({"name": f.filename, "data": content})
        created = backend.ingest_data(to_process)
        return {"vectors_upserted": created}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ask")
async def route_ask(body: AskRequest):
    """Query the RAG system and return a grounded answer."""
    if not body.query.strip() or not body.user_id.strip():
        raise HTTPException(status_code=400, detail="query and user_id are required")
    try:
        answer = backend.get_answer(body.query, body.user_id)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)