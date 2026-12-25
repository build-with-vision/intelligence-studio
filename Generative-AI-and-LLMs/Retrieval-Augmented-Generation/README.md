# Retrieval-Augmented Generation (RAG) Fundamentals

An end-to-end Retrieval-Augmented Generation (RAG) pipeline built in Python. This project ingests a multi-page PDF employee handbook, splits it into sentence-aware overlapping chunks, generates vector embeddings with Google Gemini, stores them in a local ChromaDB vector database, and answers user questions grounded strictly in the retrieved context with page citations.

## Project Structure

```text
Retrieval-Augmented-Generation/
├── data/
│   └── northbridge-employee-handbook.pdf   # Source document (9 pages)
├── documents/
│   └── rag-fundamentals-guide.pdf          # Technical pipeline reference PDF
├── notebooks/
│   └── 01-RAG-Fundamentals.ipynb           # End-to-end RAG implementation
├── requirements.txt                        # Python dependencies
└── README.md
```

> **Note:** The local `chroma_db/` directory is generated automatically when running the notebook and is excluded from version control via `.gitignore`.

## Tech Stack

- **PDF Extraction:** `pypdf`
- **Embeddings:** Google Gemini (`gemini-embedding-2`, 3,072 dimensions) via the OpenAI-compatible SDK
- **Vector Database:** `chromadb` (persistent local storage, cosine similarity)
- **LLM Generation:** Google Gemini (`models/gemini-3.5-flash-lite`)

## Pipeline Overview

1. **Document Ingestion:** Extracts text page-by-page from the 9-page PDF handbook (22,614 characters).
2. **Chunking:** Splits text on sentence boundaries and newlines (`chunk_size=500`, `overlap=50`) into 58 word-safe chunks with page metadata.
3. **Embeddings:** Batches chunks (`batch_size=32`) and generates 3,072-dimensional vectors using `gemini-embedding-2`.
4. **Vector Storage:** Upserts all 58 chunks and metadata into a persistent ChromaDB collection (`employee_handbook`).
5. **Retrieval & Grounded Generation:** Embeds the user's question, retrieves the top 3 closest chunks by cosine distance, and prompts `models/gemini-3.5-flash-lite` to answer strictly from the retrieved context with page citations.

## Getting Started

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Or install directly:

```bash
pip install pypdf openai chromadb
```

### 2. Get a Gemini API Key

Create a free API key in [Google AI Studio](https://aistudio.google.com/). When you run the notebook, you will be prompted to enter your key securely via `getpass`.

### 3. Run the Notebook

Open `notebooks/01-RAG-Fundamentals.ipynb` in VS Code or Jupyter and run all cells from top to bottom.

## Sample Output

**Question:**
> *How many days of annual leave are employees entitled to per year?*

**Generated Answer:**
> Based on the provided context, full-time UK employees receive 25 days of paid annual leave per calendar year (1 January to 31 December), plus 8 standard England and Wales bank holidays (Page 3).
>
> Part-time employees receive a pro-rata entitlement calculated based on their contracted weekly hours (Page 3).

**Metrics:** `516 total tokens` • `9.37s response time`

## Documentation

For a full step-by-step walkthrough, code breakdown, and execution outputs, see [RAG Fundamentals — Technical Pipeline Guide](documents/rag-fundamentals-guide.pdf).