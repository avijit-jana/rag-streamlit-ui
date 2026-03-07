<div align="center">

# 🧠 RAG Streamlit UI

A production-ready **Retrieval-Augmented Generation (RAG)** application built with **Streamlit**, **FastAPI**, **Pinecone**, **MongoDB**, and **Google Gemini**. Ingest your documents, chat with them intelligently, and maintain conversation history with user authentication.

![GitHub repo size](https://img.shields.io/github/repo-size/avijit-jana/rag-streamlit-ui?style=plastic)
![GitHub language count](https://img.shields.io/github/languages/count/avijit-jana/rag-streamlit-ui?style=plastic)
![GitHub top language](https://img.shields.io/github/languages/top/avijit-jana/rag-streamlit-ui?style=plastic)
![GitHub last commit](https://img.shields.io/github/last-commit/avijit-jana/rag-streamlit-ui?color=red\&style=plastic)

</div>

---

## ✨ Key Features

* **Document Ingestion** – Upload PDF and TXT files; automatic text extraction and chunking
* **Vector Storage** – Efficient similarity search using Pinecone
* **LLM Integration** – Google Gemini for embeddings and content generation
* **User Authentication** – Create or recover user identities with MongoDB persistence
* **Chat History** – Automatic conversation tracking with context-aware retrieval
* **Intent Classification** – Handles greetings, farewells, and thanks without API calls
* **Rate-Limit Resilience** – Exponential backoff retry logic for API stability
* **Modular Architecture** – Streamlit frontend + FastAPI backend with clean separation

---

## 📋 Tech Stack

| Component | Technology |
|-----------|-----------|
| **Frontend** | Streamlit (Python) |
| **Backend** | FastAPI + UVicorn |
| **LLM & Embeddings** | Google Gemini (gemini-2.5-flash-lite) |
| **Vector Database** | Pinecone (serverless) |
| **Chat History** | MongoDB |
| **Text Processing** | PyPDF, LangChain Text Splitters |

---

## 🗂 Project Structure

```
├── src/
│   ├── app.py                    # Streamlit frontend UI
│   └── backend.py                # FastAPI + RAG logic
├── config/
│   └── prompts.yaml              # Prompt templates for RAG
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment template
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
└── SECURITY.md
```

---

## 🚀 Quick Start

### 1️⃣ Clone the repository

```bash
git clone <your-repo-url>
cd rag-streamlit-ui
```

### 2️⃣ Create & activate a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 3️⃣ Install dependencies

See [requirements.txt](requirements.txt) for the full dependency list. Install with:

```bash
pip install -r requirements.txt
```

---

## 🔐 Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

### Required

* **`GEMINI_API_KEY`** – Google Gemini API key (for embeddings & generation)
* **`PINECONE_API_KEY`** – Pinecone API key for vector storage
* **`MONGODB_URI`** – MongoDB connection string for chat history

### Optional

* `PINECONE_INDEX_NAME` – Pinecone index name (defaults to `default-index`)
* `EMBED_MODEL` – Embedding model (defaults to `gemini-embedding-001`)
* `GEN_MODEL` – Generation model (defaults to `gemini-2.5-flash-lite`)

**Note:** MongoDB must be configured for the app to run. Chat history and user authentication require a connected MongoDB instance.

---

## 🚀 Running the Application

### Option 1: Streamlit Frontend Only

Start the Streamlit UI (communicates with a running FastAPI backend):

```bash
streamlit run src/app.py
```

This will open the chat interface in your browser at `http://localhost:8501`.

### Option 2: FastAPI Backend (Standalone)

Start the FastAPI server:

```bash
uvicorn src.backend:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000` with interactive docs at `/docs`.

---

## 📥 Document Ingestion

### Via Streamlit UI

1. Open the app: `streamlit run src/app.py`
2. Go to **Control Panel** (left sidebar)
3. Upload one or more `.pdf` or `.txt` files
4. Click **Ingest Knowledge**
5. Files are processed, chunked, embedded, and stored in Pinecone

### Via FastAPI REST API

```bash
curl -X POST "http://localhost:8000/ingest" \
  -F "files=@document.pdf" \
  -F "files=@notes.txt"
```

Returns: `{"vectors_upserted": <count>}`

---

## 💬 Chat With Your Data

### User Authentication

The app uses MongoDB to track users:

* **Create New Identity** – Get a unique UUID for this session (save it!)
* **Existing Identity** – Enter a previously saved UUID to recover chat history

### Query Processing Flow

1. **Intent Classification** – Detects greetings ("hi", "bye", "thanks") locally
2. **Query Embedding** – Converts natural language to vector via Gemini
3. **Similarity Search** – Retrieves top-3 relevant chunks from Pinecone (score > 0.6)
4. **Context Assembly** – Combines retrieved chunks + last 3 turns of chat history
5. **Generation** – Sends context to Gemini for intelligent answer
6. **Persistence** – Stores interaction in MongoDB for continuity

### Features

* Maintains full conversation history per user
* Cites document sources in responses
* Handles rate limits gracefully with exponential backoff (up to 5 retries)
* Context window optimization (~800 chars per chunk, last 3 history turns)

---

## 🧩 Architecture & Key Files

### [src/app.py](src/app.py) – Streamlit Frontend

- **`login()`** – User authentication (create or recover identity)
- **`main()`** – Chat UI, file upload, conversation rendering
- Manages session state and backend calls
- Real-time chat message display with spinner feedback

### [src/backend.py](src/backend.py) – FastAPI + RAG Core

**RAGBackend class:**
- **`verify_user(user_id)`** – Create or validate users in MongoDB
- **`ingest_data(files)`** – Extract text from PDF/TXT, chunk, embed, upsert vectors
- **`_classify_intent(query)`** – Cheap local detection for common queries
- **`get_answer(query, user_id)`** – Full RAG pipeline: embed → retrieve → generate
- **`_call_with_retry(func, *args)`** – Retry wrapper for rate-limit resilience
- **`_extract_embedding(response)`** – Robust embedding extraction from Gemini responses

**FastAPI routes:**
- `GET /health` – Service health check
- `POST /verify_user` – Create/validate user
- `POST /ingest` – Upload and process files
- `POST /ask` – Query the RAG system

---

## 🛠 Troubleshooting

| Issue | Solution |
|-------|----------|
| **Embedding API errors** | Verify `GEMINI_API_KEY` is valid and has sufficient quota |
| **Pinecone connection fails** | Check `PINECONE_API_KEY` and ensure index exists |
| **MongoDB connection timeout** | Verify `MONGODB_URI` and network access to cluster |
| **Rate limit (429) errors** | Automatic retry with backoff is enabled; if persistent, check API quotas |
| **No chat history after login** | Ensure `MONGODB_URI` is configured and connection works |
| **PDF extraction fails** | Try a different PDF; some encrypted/scanned PDFs may not extract text |
| **Embedding dimension mismatch** | Confirm `EMBED_MODEL` matches Pinecone index dimension (defaults to 768) |

---

## 🧪 Manual Testing

### Test the RAG pipeline directly in Python:

```python
from src.backend import RAGBackend

rag = RAGBackend()

# Verify/create a test user
user_result = rag.verify_user()
test_user_id = user_result["user_id"]
print(f"Test User ID: {test_user_id}")

# Ask a question
response = rag.get_answer("What is the main topic?", user_id=test_user_id)
print(f"Response: {response}")
```

### Test Streamlit locally:

```bash
streamlit run src/app.py --logger.level=debug
```

---

## 📚 Configuration Files

### [config/prompts.yaml](config/prompts.yaml)

Defines prompt templates used for answer generation:
- `rag_prompt` – Template when relevant context is found
- `fallback_prompt` – Template when no matching documents

These are loaded at startup and formatted with runtime context (query, retrieved text, history, sources).

---

<div align="center">

![Developer](https://img.shields.io/badge/Developed%20By-Avijit_Jana-navy?style=for-the-badge)

</div>
