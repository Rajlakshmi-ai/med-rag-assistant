import io
import os
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from pypdf import PdfReader

from app.rag import ingest_documents, retrieve_context
from app.vision import analyze_scan

load_dotenv()

app = FastAPI(title="Med-RAG Assistant API")

# Allow frontend/index.html to communicate with this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "running", "message": "Med-RAG Assistant API is live"}


@app.post("/ingest")
def ingest():
    """Indexes all files currently inside backend/data/."""
    count = ingest_documents()
    return {"status": "ok", "chunks_indexed": count}


@app.post("/analyze")
async def analyze(
    file: UploadFile = File(...),
    question: str = Form("Summarize notable findings visible in this scan and relate them to the reference notes."),
):
    """Analyzes an uploaded scan image using local RAG context + Gemini 2.5 Flash."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload a valid image file (.png, .jpg, .webp).")

    image_bytes = await file.read()
    context_chunks = retrieve_context(question, top_k=3)
    result = analyze_scan(
        image_bytes=image_bytes,
        mime_type=file.content_type,
        question=question,
        context_chunks=context_chunks,
    )
    return result


@app.post("/analyze-pdf")
async def analyze_pdf(
    file: UploadFile = File(...),
    question: str = Form("Summarize the key medical findings in this PDF and relate them to the reference notes."),
):
    """Reads an uploaded PDF, pulls local RAG context, and answers using Gemini 2.5 Flash."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a valid PDF file (.pdf).")

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not set in backend/.env.")

    pdf_bytes = await file.read()
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        pages_text = [page.extract_text() or "" for page in reader.pages]
        pdf_text = "\n\n".join(pages_text).strip()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read PDF: {exc}")

    if not pdf_text:
        raise HTTPException(
            status_code=400,
            detail="No selectable text found in this PDF. Please upload a text-based PDF rather than a scanned image PDF.",
        )

    context_chunks = retrieve_context(question, top_k=3)
    rag_context = "\n\n".join(context_chunks) if context_chunks else "No local reference notes indexed yet."

    prompt = (
        "You are a helpful medical RAG assistant. Answer the user's question clearly "
        "based on the uploaded PDF content and any relevant local reference notes.\n\n"
        f"--- USER QUESTION ---\n{question}\n\n"
        f"--- LOCAL REFERENCE NOTES ---\n{rag_context}\n\n"
        f"--- UPLOADED PDF CONTENT ---\n{pdf_text[:30000]}\n"
    )

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    return {
        "filename": file.filename,
        "pages": len(reader.pages),
        "question": question,
        "answer": response.text,
    }