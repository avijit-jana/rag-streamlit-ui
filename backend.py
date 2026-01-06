import os
import uuid
import time
import io
from google import genai
from google.genai import types
from pypdf import PdfReader
from dotenv import load_dotenv
from pymongo import MongoClient
from datetime import datetime, timezone
from pinecone import Pinecone, ServerlessSpec
from langchain_text_splitters import RecursiveCharacterTextSplitter
from google.genai.errors import ClientError

load_dotenv()   # Load environment variables from your .env file

# Environment Variables
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = os.getenv("PINECONE_INDEX_NAME") or "default-index"
MONGO_URI = os.getenv("MONGODB_URI")
EMBED_MODEL = "text-embedding-004"
GEN_MODEL = "gemini-2.5-flash-lite"

# Initialize Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)
if INDEX_NAME not in pc.list_indexes().names():
    pc.create_index(
        name=INDEX_NAME,
        dimension=768,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1"),
    )
index = pc.Index(INDEX_NAME)

# Initialize MongoDB
mongo_client = MongoClient(MONGO_URI)
db = mongo_client["rag_streamlit_app"]
chat_collection = db["chat_history"]

# Backend Class
class RAGBackend:
    # Initialization
    def __init__(self):
        self.client = genai.Client(api_key=GOOGLE_API_KEY)
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)

    # Retry Logic for API Calls
    def _call_with_retry(self, func, *args, **kwargs):
        for i in range(5):
            try:
                return func(*args, **kwargs)
            except ClientError as e:
                if "429" in str(e) and i < 4:
                    time.sleep((2 ** i) + 2)
                    continue
                raise e

    # User Verification
    def verify_user(self, user_id=None):
        user_collection = db["users"]
        if user_id:
            user_data = user_collection.find_one({"_id": user_id})
            if user_data:
                user_collection.update_one({"_id": user_id}, {"$set": {"last_login": datetime.now(timezone.utc)}})
                return user_id, "Verified"
            return None, "Invalid ID"
        
        new_id = str(uuid.uuid4())
        user_collection.insert_one({"_id": new_id, "creation_date": datetime.now(timezone.utc), "last_login": datetime.now(timezone.utc)})
        return new_id, "Created"

    # Data Ingestion
    def ingest_data(self, uploaded_files):
        documents = []
        for f in uploaded_files:
            if f.name.endswith(".pdf"):
                reader = PdfReader(io.BytesIO(f.read()))
                text = "".join([p.extract_text() or "" for p in reader.pages])
            else:
                text = f.read().decode("utf-8")
            documents.append({"text": text, "source": f.name})

        vectors = []
        for doc in documents:
            chunks = self.splitter.split_text(doc["text"])
            for i, chunk in enumerate(chunks):
                res = self._call_with_retry(
                    self.client.models.embed_content,
                    model=EMBED_MODEL,
                    contents=chunk,
                    config=types.EmbedContentConfig(task_type="retrieval_document", output_dimensionality=768)
                )
                vectors.append({
                    "id": f"{doc['source']}_{i}_{uuid.uuid4().hex[:4]}",
                    "values": res.embeddings[0].values,
                    "metadata": {"text": chunk, "source": doc["source"]}
                })
                time.sleep(0.5)

        for i in range(0, len(vectors), 100):
            index.upsert(vectors=vectors[i: i + 100])
        return len(vectors)

    # Get Answer
    def get_answer(self, query, user_id):
        embed_res = self._call_with_retry(
            self.client.models.embed_content,
            model=EMBED_MODEL,
            contents=query,
            config=types.EmbedContentConfig(task_type="retrieval_query", output_dimensionality=768)
        )

        results = index.query(vector=embed_res.embeddings[0].values, top_k=3, include_metadata=True)
        history = list(chat_collection.find({"user_id": user_id}).sort("timestamp", -1).limit(3))[::-1]
        history_str = "\n".join([f"User: {c['user_query']}\nAI: {c['bot_response']}" for c in history])

        if results["matches"] and results["matches"][0].score > 0.6:
            context = "\n".join([m["metadata"]["text"] for m in results["matches"]])
            prompt = f"Context:\n{context}\n\nHistory:\n{history_str}\n\nUsing the context, answer: {query}"
        else:
            prompt = f"History:\n{history_str}\n\nAct as a helpful assistant. Answer: {query}"

        gen_res = self._call_with_retry(self.client.models.generate_content, model=GEN_MODEL, contents=prompt)
        chat_collection.insert_one({
            "user_id": user_id, "user_query": query, "bot_response": gen_res.text, "timestamp": datetime.now(timezone.utc)
        })
        return gen_res.text