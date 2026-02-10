<div align="center">

# 🧠 RAG Streamlit UI

A clean, minimal, and practical **Retrieval‑Augmented Generation (RAG)** demo built with **Streamlit**, **Pinecone**, and **Google GenAI**. This project lets you ingest your own documents and chat with them—no magic, just solid engineering.

![GitHub repo size](https://img.shields.io/github/repo-size/avijit-jana/rag-streamlit-ui?style=plastic)
![GitHub language count](https://img.shields.io/github/languages/count/avijit-jana/rag-streamlit-ui?style=plastic)
![GitHub top language](https://img.shields.io/github/languages/top/avijit-jana/rag-streamlit-ui?style=plastic)
![GitHub last commit](https://img.shields.io/github/last-commit/avijit-jana/rag-streamlit-ui?color=red\&style=plastic)

</div>

---

## ✨ What This Project Does

* Ingests local **PDF** and **TXT** files
* Splits them into semantic chunks
* Stores embeddings in **Pinecone** (vector database)
* Retrieves the most relevant context for a query
* Optionally generates answers using **Google GenAI**
* Presents everything in a friendly **Streamlit chat UI**

If generation is unavailable, the system still returns the exact retrieved chunks—so the pipeline always stays honest.

---

## 🗂 Project Structure

```
├── src/                 # Core application code
│   ├── app.py           # Streamlit frontend
│   └── backend.py       # RAG logic (ingestion + retrieval)
├── .env                 # Environment variables (local only)
├── .env.example         # Sample environment config
├── requirements.txt     # Python dependencies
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
venv\\Scripts\\activate         # Windows
```

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔐 Environment Variables

Create a `.env` file in the project root (refer to `.env.example`).

### Required

* `PINECONE_API_KEY` – Pinecone access key
* `GOOGLE_API_KEY` – Google GenAI key (for embeddings & generation)

### Optional

* `PINECONE_INDEX_NAME` – Defaults to `default-index`
* `MONGODB_URI` – Enables chat history logging

If MongoDB is not configured, the app still runs—just without persistence.

---

## 📥 Document Ingestion

### Using the Streamlit UI (recommended)

```bash
streamlit run src/app.py
```

Then:

* Open the **Control Panel**
* Upload `.pdf` or `.txt` files
* Click **Ingest Knowledge**

Each document is chunked, embedded, and stored in Pinecone with metadata:

* `text` → content chunk
* `source` → original filename

---

## 💬 Chat With Your Data

* Choose **New User** to generate a user ID (save it)
* Or **Previous User** to reuse an existing one
* Ask questions in natural language

The backend:

1. Embeds the query
2. Retrieves top‑K relevant chunks
3. Generates an answer (if available)
4. Otherwise returns raw retrieved context

Transparent, debuggable, and predictable.

---

## 🧩 Key Files Explained

* `src/backend.py`

  * `ingest_data()` – chunking, embedding, indexing
  * `get_answer()` – retrieval + optional generation
* `src/app.py`

  * Streamlit UI
  * User handling
  * Chat rendering

---

## 🛠 Troubleshooting

* **Embedding errors** → Verify `GOOGLE_API_KEY` and SDK compatibility
* **Pinecone issues** → Check API key and index name
* **MongoDB missing** → Safe to ignore; logging will be skipped

The system fails gracefully by design.

---

## 🧪 Test Retrieval Manually

```python
from src.backend import RAGBackend

rag = RAGBackend()
response = rag.get_answer("your test query", user_id=None)
print(response)
```

Useful for debugging embeddings and chunk relevance.

---

## 🌱 Ideas for Improvement

* Show document sources directly in the UI
* Add chunk previews and pagination
* Plug in alternative embedding providers
* Add unit tests for ingestion and retrieval

---

<div align="center">

![Developer](https://img.shields.io/badge/Developed%20By-Avijit_Jana-navy?style=for-the-badge)

</div>
