import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing. Please add it to backend/.env")

client = genai.Client(api_key=GEMINI_API_KEY)


def analyze_scan(image_bytes: bytes, mime_type: str, question: str, context_chunks: list[dict]) -> dict:
    """
    Sends the uploaded scan image, user question, and retrieved RAG context
    to Gemini 2.5 Flash and returns a structured report with cited sources.
    """
    context_text = ""
    sources = []

    for i, chunk in enumerate(context_chunks, start=1):
        source = chunk.get("source", "unknown")
        text = chunk.get("text", "")
        sources.append(source)
        context_text += f"\n--- Reference {i} (Source: {source}) ---\n{text}\n"

    if not context_text:
        context_text = "No local reference documents were matched for this query."

    prompt = f"""
You are a medical imaging research assistant. Analyze the provided scan image alongside the user's question and the retrieved local reference notes below.

User Question:
{question}

Retrieved Local Reference Notes:
{context_text}

Instructions:
1. Describe key visual observations clearly and objectively.
2. Connect your observations to the provided reference notes where relevant, explicitly citing source filenames (e.g., [flair_mri_notes.txt]).
3. Provide a concise summary at the end.
4. Include a brief disclaimer stating this analysis is for educational/research purposes only and is not a clinical diagnosis.
""".strip()

    image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt, image_part],
    )

    return {
        "report": response.text,
        "sources": list(set(sources)),
    }