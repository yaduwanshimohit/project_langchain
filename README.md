# Simple PDF RAG API with FastAPI & LangChain

A lightweight Retrieval-Augmented Generation (RAG) REST API built with **FastAPI**, **LangChain**, **HuggingFace embeddings**, and **Google Gemini**. It loads a local PDF document, splits it into chunks, indexes them in an in-memory vector store, and answers questions strictly based on the retrieved context via a REST endpoint.

## Features

- Extracts text from a PDF document using `pypdf` via LangChain's `PyPDFLoader`
- Splits text into overlapping chunks (`chunk_size=500`, `chunk_overlap=50`) with `RecursiveCharacterTextSplitter`
- Generates dense vector embeddings locally using `sentence-transformers/all-MiniLM-L6-v2`
- Indexes chunks in `InMemoryVectorStore` with top-`k` (`k=2`) similarity retrieval
- Generates context-grounded answers using Google Gemini (`gemini-3.5-flash-lite`) via `langchain-google-genai`
- Exposes a validated REST API endpoint (`POST /ask`) with FastAPI and Pydantic models
- Loads environment variables securely from `.env` using `python-dotenv`

## Project Structure

```text
project_langchain/
├── data/
│   └── sample.pdf          # Source PDF document used for RAG
├── main.py                 # RAG pipeline and FastAPI application
├── requirements.txt        # Python dependencies
├── .env                    # Local API keys (ignored by Git)
├── .gitignore              # Git ignore rules (.env, pj/, __pycache__/, .vscode/)
└── README.md               # Project documentation
```

## How It Works

```mermaid
flowchart LR
    A[sample.pdf] --> B[PyPDFLoader]
    B --> C[RecursiveCharacterTextSplitter<br/>size=500, overlap=50]
    C --> D[HuggingFaceEmbeddings<br/>all-MiniLM-L6-v2]
    D --> E[InMemoryVectorStore]
    Q[POST /ask<br/>question] --> F[Retriever k=2]
    E --> F
    F --> G[ChatPromptTemplate]
    Q --> G
    G --> H[ChatGoogleGenerativeAI<br/>gemini-3.5-flash-lite]
    H --> I[StrOutputParser]
    I --> J[AnswerResponse JSON]
```

## Prerequisites

- **Python 3.12+**
- A **Google Gemini API key**

## Setup & Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/yaduwanshimohit/project_langchain.git
   cd project_langchain
   ```

2. **Create and activate a virtual environment**

   ```powershell
   python -m venv pj
   ```

   Activate it:
   - **PowerShell (Windows):** `.\pj\Scripts\Activate.ps1`
   - **Command Prompt (Windows):** `pj\Scripts\activate.bat`
   - **macOS / Linux / Git Bash:** `source pj/Scripts/activate`

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Create a `.env` file in the project root with your Google API key:

   ```env
   GOOGLE_API_KEY=your_google_api_key_here
   ```

   > `.env` is already listed in `.gitignore` so your API key will not be committed.

## Running the Server

Start the FastAPI server with Uvicorn:

```bash
uvicorn main:app --reload
```

Or without activating the virtual environment on Windows:

```powershell
.\pj\Scripts\python.exe -m uvicorn main:app --reload
```

> **Note:** On the first run, the `sentence-transformers/all-MiniLM-L6-v2` embedding model will be downloaded locally, which may take a moment.

Once running, interactive API documentation is available at:
- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## API Reference

### `POST /ask`

Answers a question based strictly on the loaded PDF content.

#### Request Body

| Field      | Type     | Constraints           | Description |
| ---------- | -------- | --------------------- | ----------- |
| `question` | `string` | Required, `min_length=2` | User query  |

```json
{
  "question": "What is this document about?"
}
```

#### Response Body

| Field    | Type     | Description           |
| -------- | -------- | --------------------- |
| `status` | `string` | Request status string |
| `result` | `string` | Generated answer      |

```json
{
  "status": "success 200",
  "result": "<generated answer from Gemini>"
}
```

#### Example Requests

**cURL:**

```bash
curl -X POST "http://127.0.0.1:8000/ask" \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"What is this document about?\"}"
```

**PowerShell:**

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/ask" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question": "What is this document about?"}'
```

## Configuration Summary

Current defaults defined in `main.py`:

| Setting         | Value                                    |
| --------------- | ---------------------------------------- |
| PDF Path        | `r"D:\Growtech\project_langchain\data\sample.pdf"` |
| Chunk Size      | `500`                                    |
| Chunk Overlap   | `50`                                     |
| Embedding Model | `sentence-transformers/all-MiniLM-L6-v2` |
| Vector Store    | `InMemoryVectorStore`                    |
| Retriever Top-K | `2`                                      |
| LLM Model       | `gemini-3.5-flash-lite`                  |

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/) & [Uvicorn](https://www.uvicorn.org/)
- [Pydantic](https://docs.pydantic.dev/)
- [LangChain](https://python.langchain.com/) (`langchain-core`, `langchain-community`, `langchain-text-splitters`, `langchain-huggingface`, `langchain-google-genai`)
- [Sentence Transformers](https://www.sbert.net/)
- [PyPDF](https://pypdf.readthedocs.io/)
- [python-dotenv](https://github.com/theskumar/python-dotenv)

## Notes & Known Limitations

- **Hardcoded PDF path:** `PDF_path` in `main.py` points to `D:\Growtech\project_langchain\data\sample.pdf`. Update it to match your machine (or switch to a relative path like `Path(__file__).parent / "data" / "sample.pdf"`) before running.
- **In-memory storage:** `InMemoryVectorStore` rebuilds embeddings on every server startup and does not persist across restarts.
- **Deprecation warning:** `langchain-community` is deprecated/sunset; consider reading PDFs directly with `pypdf.PdfReader` and wrapping pages in `langchain_core.documents.Document`.
