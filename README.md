<div align="center">

# RAG Streamlit UI

![GitHub repo size](https://img.shields.io/github/repo-size/Avijit-Jana/cnn-architectures-benchmark?style=plastic)
![GitHub language count](https://img.shields.io/github/languages/count/Avijit-Jana/cnn-architectures-benchmark?style=plastic)
![GitHub top language](https://img.shields.io/github/languages/top/Avijit-Jana/cnn-architectures-benchmark?style=plastic)
![GitHub last commit](https://img.shields.io/github/last-commit/Avijit-Jana/cnn-architectures-benchmark?color=red\&style=plastic)

</div>

- **Project**: A lightweight Retrieval-Augmented Generation (RAG) demo using document chunking, embedding storage in Pinecone, optional MongoDB logging, and a Streamlit chat UI.
- **Purpose**: Ingest local PDF/TXT documents into a Pinecone index, then ask questions in the Streamlit app. The backend retrieves the most relevant chunk(s) and — if a Google GenAI generative client is available — generates an answer; otherwise it returns the exact chunk(s) used.

### Quick Start

- **Clone / open**: Project root contains [`src`](https://github.com/avijit-jana/rag-streamlit-ui/blob/main/src/)[`app.py`](https://github.com/avijit-jana/rag-streamlit-ui/blob/main/src/app.py), [`backend.py`](https://github.com/avijit-jana/rag-streamlit-ui/blob/main/src/backend.py), and [`requirements.txt`](https://github.com/avijit-jana/rag-streamlit-ui/blob/main/requirements.txt).
- **Create/activate a virtual environment**: Use your preferred method. Example (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Environment Variables

- **Required**:
	- `PINECONE_API_KEY` : API key for Pinecone (vector DB).
	- `GOOGLE_API_KEY` : API key for Google GenAI (used for embeddings/generation) — optional if you plan to use another embedding method, but required for Google's GenAI flows.

- **Optional but recommended**:
	- `PINECONE_INDEX_NAME` : Name of the Pinecone index. Defaults to `default-index` if not set.
	- `MONGODB_URI` : MongoDB connection string used for chat logging. If omitted, logging is skipped.

Set these in a `.env` file at the project root or export them in your environment. For example: [.env.example](https://github.com/avijit-jana/rag-streamlit-ui/blob/main/.env.example) file.

### Ingest Documents (indexing)

- **Via Streamlit UI** (recommended):
  - Run the app with `streamlit run src/app.py`
  - Log in and use the "Sync Knowledge" file uploader in the Control Panel
  - Select `.pdf` and/or `.txt` files and click "Ingest Knowledge"
  - The ingestion reads files, splits into chunks, embeds each chunk, and upserts to Pinecone

- The ingestion stores metadata for each vector: `text` (chunk) and `source` (filename). This lets the app display the exact chunk used for retrieval.

### Run the Streamlit App

```powershell
streamlit run src/app.py
```

- UI notes:
	- Choose **New User** to create and receive a user id (save it).
	- Choose **Previous User** to paste a saved user id.
	- Ask a question in the chat input. The backend will retrieve top chunk(s) from Pinecone and either return a generated answer (if Google GenAI generation client is available) or the exact chunks found.

### Architecture / Files of Interest

- `src/backend.py`: Core backend logic. Contains:
	- `_read_files()` : read `.pdf` and `.txt` files from `data/`.
	- `ingest_data()` : split into chunks, embed, and index to Pinecone with metadata.
	- `get_answer(query, user_id)` : embed query, query Pinecone, return the top chunk(s) and optionally a generated answer.
- `src/app.py`: Streamlit front-end that calls the backend and displays chat history.

### Troubleshooting & Tips

- If embeddings fail with an error about GenAI methods: verify you have a compatible Google GenAI SDK installed and `GOOGLE_API_KEY` is set. The backend includes a wrapper to handle common SDK shapes, but your installed version must expose embedding methods.
- If Pinecone index creation fails: confirm `PINECONE_API_KEY` is valid and that you have network access to Pinecone. You can also create the index manually in the Pinecone console and set `PINECONE_INDEX_NAME` accordingly.
- If you do not want to use Google GenAI for embeddings, modify `src/backend.py` to call a different embedding provider (OpenAI, Cohere, etc.) and ensure the returned embeddings are lists of floats and stored in Pinecone the same way.
- If Mongo logging fails (missing `MONGODB_URI`): the app continues to run but chat logs won’t be stored.

### Testing retrieval

- After ingesting, test retrieval directly from Python to inspect matches:

```powershell
python - <<'PY'
from src.backend import RAGBackend
b = RAGBackend()
print('Querying...')
print(b.get_answer('search phrase about your documents', user_id=None))
PY
```

### Further improvements

- Show the `source` metadata in the Streamlit UI aside from the assistant text (so users can click/view the original document).
- Add unit tests for ingestion and retrieval flows.
- Add pagination and chunk preview in the UI.

### Installation

```powershell	
pip install -r requirements.txt
```
---

<div align="center">

![Developer](https://img.shields.io/badge/Developed%20By-Avijit_Jana-blueviolet?style=for-the-badge)

</div>

