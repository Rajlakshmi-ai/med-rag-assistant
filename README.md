# Med-RAG Assistant — Multi-Modal Medical Scan Analysis

A full-stack **Retrieval-Augmented Generation (RAG)** web application that combines **computer vision** with **local semantic vector search** to analyze medical scan images grounded in user-provided clinical reference documents.

## Architecture & Tech Stack
- **Backend:** FastAPI, Uvicorn, Python
- **RAG & Vector DB:** ChromaDB, Sentence-Transformers (`all-MiniLM-L6-v2`), PyPDF
- **Multimodal AI:** Google GenAI SDK (`gemini-2.5-flash`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (Fetch API, FormData, CORS)

## Key Features
- **Document Ingestion Pipeline (`POST /ingest`):** Chunks local PDF/TXT/MD reference files, generates dense embeddings locally via `all-MiniLM-L6-v2`, and stores them in ChromaDB.
- **Multimodal Analysis (`POST /analyze`):** Combines uploaded scan images with top-K retrieved reference snippets and sends them to Gemini for grounded, source-cited reporting.
- **Interactive Frontend UI:** Live image preview, one-click document indexing, and formatted report output with cited source badges.

## Local Setup

### 1. Backend
```bash
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt