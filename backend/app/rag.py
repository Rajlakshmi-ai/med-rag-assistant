import os
from pathlib import Path
import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = BASE_DIR / "chroma_db"
COLLECTION_NAME = "med_rag_docs"

# Load local embedding model once at startup
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Persistent ChromaDB client
chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
collection = chroma_client.get_or_create_collection(name=COLLECTION_NAME)


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> list[str]:
    text = text.strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


def read_file(file_path: Path) -> str:
    suffix = file_path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return file_path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".pdf":
        reader = PdfReader(str(file_path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return ""


def ingest_documents() -> int:
    """Indexes all .txt, .md, and .pdf files inside backend/data/ into ChromaDB."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    files = [f for f in DATA_DIR.iterdir() if f.is_file() and f.suffix.lower() in {".txt", ".md", ".pdf"}]

    all_ids, all_docs, all_metas = [], [], []

    for file_path in files:
        content = read_file(file_path)
        chunks = chunk_text(content)
        for idx, chunk in enumerate(chunks):
            all_ids.append(f"{file_path.name}_chunk_{idx}")
            all_docs.append(chunk)
            all_metas.append({"source": file_path.name})

    if not all_docs:
        return 0

    embeddings = embedding_model.encode(all_docs).tolist()
    collection.upsert(
        ids=all_ids,
        documents=all_docs,
        embeddings=embeddings,
        metadatas=all_metas,
    )
    return len(all_docs)


def retrieve_context(query: str, top_k: int = 3) -> list[dict]:
    """Retrieves the top-K most relevant text chunks from ChromaDB."""
    if collection.count() == 0:
        return []

    query_embedding = embedding_model.encode([query]).tolist()
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, collection.count()),
    )

    chunks = []
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]

    for doc, meta in zip(docs, metas):
        chunks.append({
            "text": doc,
            "source": meta.get("source", "unknown"),
        })
    return chunks