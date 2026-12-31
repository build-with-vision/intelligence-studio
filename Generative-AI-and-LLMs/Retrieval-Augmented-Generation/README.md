# Retrieval-Augmented Generation (RAG)

A collection of projects exploring Retrieval-Augmented Generation,
document retrieval, Text-to-SQL, conversational AI and hybrid
retrieval architectures using Large Language Models.

This section progresses from foundational document-based RAG
to a conversational intelligence system combining unstructured
documents and structured relational databases.

## Projects

### 01. HR Policy RAG Assistant

An end-to-end document-based RAG pipeline that answers employee
policy questions using an HR handbook.

**Key Features**

- PDF extraction and document ingestion
- Sentence-aware overlapping text chunking
- Google Gemini embeddings
- Persistent ChromaDB vector storage
- Cosine similarity search
- Evidence-grounded answer generation
- Source page citations

**Technologies:** Python, Gemini, ChromaDB, pypdf

[View Project](./01-HR-Policy-RAG-Assistant/)

---

### 02. Hybrid RAG HR Intelligence Assistant

A conversational AI assistant that combines document-based RAG
with Text-to-SQL to answer questions across employee handbook
policies and structured HR database records.

**Key Features**

- Policy-aware document chunking
- Semantic retrieval using ChromaDB
- Natural language to SQL generation
- Conversational memory and query rewriting
- Intelligent query routing
- Hybrid document and database retrieval
- Restricted SQL execution
- Automated testing and system evaluation
- Interactive Streamlit application

**Technologies:** Python, Gemini, ChromaDB, SQLite, Pandas,
Streamlit, unittest

[View Project](./02-Hybrid-RAG-HR-Intelligence-Assistant/)

---

## Project Comparison

| Capability | HR Policy RAG | Hybrid RAG |
|---|---|---|
| PDF document retrieval | Yes | Yes |
| Vector embeddings | Yes | Yes |
| ChromaDB | Yes | Yes |
| Page-level citations | Yes | Yes |
| Policy-aware chunking | No | Yes |
| Relational database | No | Yes |
| Text-to-SQL | No | Yes |
| Conversational memory | No | Yes |
| Intelligent query routing | No | Yes |
| Hybrid retrieval | No | Yes |
| Automated local tests | No | Yes |
| Streamlit interface | No | Yes |

## Learning Progression

```mermaid
flowchart TD
    A[RAG Fundamentals] --> B[Document Ingestion]
    B --> C[Chunking and Embeddings]
    C --> D[Vector Storage and Semantic Search]
    D --> E[Grounded Answer Generation]
    E --> F[Conversational RAG]
    F --> G[Text-to-SQL]
    G --> H[Intelligent Query Routing]
    H --> I[Hybrid RAG]
    I --> J[System Evaluation and Application Development]
```

## Directory Structure

```text
Retrieval-Augmented-Generation/
├── 01-HR-Policy-RAG-Assistant/
├── 02-Hybrid-RAG-HR-Intelligence-Assistant/
└── README.md
```

## Learning Objectives

- Understand the complete RAG architecture.
- Explore document chunking and embedding strategies.
- Implement semantic retrieval using vector databases.
- Generate evidence-grounded responses with citations.
- Convert natural language questions into SQL queries.
- Integrate structured and unstructured data sources.
- Implement conversational memory and intelligent routing.
- Evaluate retrieval, SQL generation and answer quality.
- Build interactive Generative AI applications.

## Getting Started

Each project is independently organised with its own source data,
notebooks, documentation and Python dependencies.

Refer to the individual project README files for installation
instructions, implementation details, evaluation results and
technical documentation.

## Portfolio

These projects form part of the Intelligence Studio
Generative AI and LLM learning portfolio.