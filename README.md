# Med-RAG Assistant

An educational, full-stack demo that combines medical-image analysis with retrieval-augmented generation (RAG). Ask a question about an uploaded scan or text-based PDF and get a Gemini-generated response grounded in locally indexed reference documents.

> **Research and education only.** This project is not a medical device and does not provide a diagnosis. Always consult a qualified healthcare professional.

## Table of contents

- [How it works](#how-it-works)
- [Architecture](#architecture)
- [Features](#features)
- [Technology stack](#technology-stack)
- [Project structure](#project-structure)
- [Requirements](#requirements)
- [Local setup](#local-setup)
- [Environment variables](#environment-variables)
- [Run the application](#run-the-application)
- [Use the app](#use-the-app)
- [API endpoints](#api-endpoints)
- [Privacy and security](#privacy-and-security)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## How it works

1. Add `.txt`, `.md`, or text-based `.pdf` reference documents to `backend/data/`.
2. Select **Index Local Docs** in the web interface. The API splits the files into chunks, creates embeddings locally, and stores them in ChromaDB.
3. Upload a scan image or a text-based PDF and enter a question.
4. The API retrieves up to three relevant reference chunks and sends them with the uploaded content to Gemini 2.5 Flash.
5. The web interface displays the generated report and, for image analysis, the reference filenames.

## Architecture

```mermaid
flowchart LR
    A[Reference files] --> B[POST /ingest]
    B --> C[Chunk and embed locally]
    C --> D[(ChromaDB)]
    E[Image and question] --> F[FastAPI]
    G[PDF and question] --> H[Extract selectable text]
    H --> F
    F --> I[Retrieve relevant chunks]
    D --> I
    I --> J[Gemini 2.5 Flash]
    J --> K[Report and source filenames]
```

## Features

- Index local `.txt`, `.md`, and `.pdf` reference documents.
- Analyze uploaded medical scan images with a question and retrieved context.
- Analyze text-based PDF reports with a question and retrieved context.
- View source filenames used for image analysis.
- Browse and test the API through FastAPI's interactive docs.

## Technology stack

| Area | Technology |
| --- | --- |
| Backend API | Python, FastAPI, Uvicorn |
| Image and PDF analysis | Google Gemini 2.5 Flash |
| Local embeddings | Sentence Transformers, `all-MiniLM-L6-v2` |
| Vector store | ChromaDB |
| PDF text extraction | pypdf |
| Web interface | HTML, CSS, and JavaScript |

## Project structure

```text
med-rag-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI routes
│   │   ├── rag.py           # Document indexing and retrieval
│   │   └── vision.py        # Gemini image analysis
│   ├── data/                # Local reference documents
│   ├── .env.example         # Environment variable template
│   └── requirements.txt
├── frontend/
│   └── index.html           # Browser interface
├── LICENSE
└── README.md
```

## Requirements

- Python 3.10 or newer
- A Google Gemini API key
- Internet access to download the embedding model on first use and to call Gemini

## Local setup

Clone the repository and create a virtual environment:

```powershell
git clone https://github.com/Rajlakshmi-ai/med-rag-assistant.git
cd med-rag-assistant/backend
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On macOS or Linux, activate the environment with `source venv/bin/activate` instead.

## Environment variables

If you do not already have a local `backend/.env`, copy the example file:

```powershell
# Run from the repository root
Copy-Item backend/.env.example backend/.env
```

On macOS or Linux, use `cp backend/.env.example backend/.env`.

Set your Gemini API key in `backend/.env`:

```dotenv
GEMINI_API_KEY=your-gemini-api-key
```

| Variable | Required | Purpose |
| --- | --- | --- |
| `GEMINI_API_KEY` | Yes | Authenticates requests to the Google Gemini API. |

Keep the real key private. `backend/.env` is ignored by Git; `.env.example` contains only a placeholder.

## Run the application

Start the backend from the `backend/` directory with the virtual environment active:

```powershell
python -m uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

In a second terminal, from the repository root, serve the frontend:

```powershell
cd frontend
python -m http.server 5500
```

Open `http://127.0.0.1:5500` in your browser. Keep both terminals running while using the app.

## Use the app

1. Place your `.txt`, `.md`, or `.pdf` reference documents in `backend/data/`.
2. Select **Index Local Docs** to build or update the local search index.
3. Upload a `.png`, `.jpg`, or `.webp` scan, or a text-based PDF.
4. Enter a question and select **Analyze File**.
5. Review the response and any source filenames shown by the interface.

The first backend startup may take a while while `all-MiniLM-L6-v2` is downloaded. ChromaDB stores its index in `backend/chroma_db/`.

## API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Health check; returns service status. |
| `POST` | `/ingest` | Index supported files in `backend/data/`; returns `chunks_indexed`. |
| `POST` | `/analyze` | Analyze an image. Multipart fields: required `file`, optional `question`. Returns `report` and `sources`. |
| `POST` | `/analyze-pdf` | Analyze a text-based PDF. Multipart fields: required `file`, optional `question`. Returns `answer`, `filename`, and `pages`. |

The interactive request and response schemas are available at `/docs` while the backend is running.

## Privacy and security

- Never commit `backend/.env` or a real API key. Rotate a key if it is exposed.
- Reference-document embeddings and the ChromaDB index are stored locally.
- Uploaded images and extracted PDF text are sent to Google Gemini for analysis. Do not upload sensitive or identifiable medical information unless your use complies with applicable privacy requirements.
- The PDF endpoint requires selectable text; scanned PDFs are not OCR-processed.
- This project is for research and education, not clinical diagnosis.

## Troubleshooting

### The backend reports that `GEMINI_API_KEY` is missing

Confirm that `backend/.env` contains the key and start Uvicorn from the `backend/` directory.

### The frontend cannot reach the API

Make sure the backend is running on port `8000` and open the frontend at `http://127.0.0.1:5500`.

### No reference sources are returned

Add supported files to `backend/data/` and select **Index Local Docs** before analyzing a scan.

### A PDF is rejected or returns no text

The PDF endpoint extracts selectable text only. Scanned image PDFs are not supported.

### The first startup is slow

Sentence Transformers downloads `all-MiniLM-L6-v2` the first time the backend starts. Later starts reuse the local model.

## License

This project is licensed under the [MIT License](LICENSE).
