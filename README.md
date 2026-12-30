# Med-RAG Assistant

An educational, full-stack demo that combines medical-image analysis with retrieval-augmented generation (RAG). Ask a question about an uploaded scan or text-based PDF and get a Gemini-generated response grounded in locally indexed reference documents.

> **Research and education only.** This project is not a medical device and does not provide a diagnosis. Always consult a qualified healthcare professional.

| Project detail | Technology |
| --- | --- |
| Backend API | FastAPI and Uvicorn |
| Image and PDF analysis | Google Gemini 2.5 Flash |
| Local document search | ChromaDB and `all-MiniLM-L6-v2` |
| Web interface | HTML, CSS, and JavaScript |
| Local API address | `http://127.0.0.1:8000` |

## What it does

- **Indexes reference documents:** reads `.txt`, `.md`, and text-based `.pdf` files from `backend/data/`, splits them into overlapping chunks, and stores their embeddings in ChromaDB.
- **Analyzes images:** sends an uploaded image, your question, and the three most relevant retrieved reference chunks to Gemini.
- **Analyzes PDFs:** extracts selectable text from an uploaded PDF and asks Gemini to answer your question using the PDF and retrieved references.
- **Shows sources:** displays the filenames of reference documents used for image analysis.

## Requirements

- Python 3.10 or newer
- A Google Gemini API key
- An internet connection the first time the embedding model is downloaded and when calling Gemini

## Run locally

### 1. Install the backend

From the repository root, create and activate a virtual environment, then install the dependencies:

```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux, activate the environment with `source venv/bin/activate` instead.

### 2. Add your Gemini API key

Create `backend/.env` and add your key:

```env
GEMINI_API_KEY=your_api_key_here
```

Keep this file private. It is excluded from Git by `.gitignore`.

### 3. Start the API

In the activated environment, from the `backend/` directory:

```powershell
uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

### 4. Start the web interface

In a second terminal, serve the frontend:

```powershell
cd frontend
python -m http.server 5500
```

Open `http://127.0.0.1:5500` in your browser. Leave both the frontend and backend terminals running while you use the app.

## Use the app

1. Add your `.txt`, `.md`, or `.pdf` reference documents to `backend/data/`.
2. In the web interface, select **Index Local Docs** to build or update the local search index.
3. Upload a scan image (`.png`, `.jpg`, or `.webp`) or a text-based PDF.
4. Enter a question and select **Analyze File**.
5. Review the response and any source filenames shown by the interface.

The first backend startup may take a while while `all-MiniLM-L6-v2` is downloaded. ChromaDB stores its index in `backend/chroma_db/`.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | Check that the API is running. |
| `POST` | `/ingest` | Index supported documents in `backend/data/`; returns `chunks_indexed`. |
| `POST` | `/analyze` | Analyze an image. Send multipart form fields `file` and optional `question`; returns `report` and `sources`. |
| `POST` | `/analyze-pdf` | Analyze a text-based PDF. Send multipart form fields `file` and optional `question`; returns `answer`, `filename`, and `pages`. |

The interactive request and response schemas are at `/docs` while the backend is running.

## Project structure

```text
med-rag-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py       # FastAPI routes
│   │   ├── rag.py        # Document indexing and retrieval
│   │   └── vision.py     # Gemini image analysis
│   ├── data/             # Local reference documents
│   ├── requirements.txt
│   └── .env              # Your Gemini API key; do not commit
├── LICENSE
└── frontend/
    └── index.html        # Browser interface
```

## License

This project is licensed under the [MIT License](LICENSE).

## Privacy and limitations

Reference-document embeddings and the ChromaDB index are stored locally. Uploaded images and PDF text are sent to the Google Gemini API for analysis, so do not upload sensitive or identifiable medical information unless you have confirmed that your use complies with applicable privacy requirements. Scanned PDFs without selectable text are not supported by the PDF endpoint.
