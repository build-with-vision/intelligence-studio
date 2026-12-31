# Hybrid RAG HR Intelligence Assistant

A conversational AI assistant that combines Retrieval-Augmented Generation (RAG) with Text-to-SQL to answer questions across unstructured employee handbook documents and structured HR database records.

The system uses Google Gemini, ChromaDB, SQLite and Streamlit to retrieve policies, generate SQL queries, maintain conversation history and produce evidence-grounded answers.

## Project Overview

Traditional document-based RAG retrieves relevant passages but is not designed to perform exact relational joins, counts and aggregations. This project combines vector-based document retrieval with relational database querying through an LLM-based query router.

| Route | Purpose | Example |
|---|---|---|
| RAG | Retrieve handbook policies | What is the enhanced company sick pay allowance? |
| SQL | Query structured employee records | How many employees work in IT? |
| HYBRID | Apply retrieved policy rules to database records | How many employees live beyond the handbook's office distance threshold? |
| CLARIFY | Handle ambiguous, unsupported or unsafe requests | Delete all employee records. |

The assistant can also rewrite follow-up questions using conversation history. Once a policy threshold is established in a conversation, a later analytical question may need only the SQL route.

## Tech Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| PDF extraction | pypdf |
| Embedding model | `gemini-embedding-2` |
| Embedding dimensions | 3,072 (observed) |
| Generation model | `models/gemini-3.5-flash-lite` |
| Vector database | ChromaDB |
| Relational database | SQLite |
| API client | OpenAI-compatible Gemini API |
| Data presentation | Pandas |
| User interface | Streamlit |
| Development environment | VS Code / Jupyter Notebook |
| Testing | unittest |

The model IDs are configurable in `src/config.py` through environment variables.

## System Architecture

```mermaid
flowchart TD
    A[User question] --> B[Query rewriting]
    H[Conversation history] --> B
    B --> C{Query router}

    P[Employee handbook PDF] --> I[Policy-based chunking]
    I --> J[Gemini embeddings]
    J --> K[(ChromaDB)]

    C -->|RAG| D[Policy retrieval]
    C -->|SQL| E[SQL generation]
    C -->|HYBRID| F[Policy retrieval]
    C -->|CLARIFY| Q[Clarification response]

    K --> D
    K --> F
    F -->|Policy evidence| E
    S[Database schema and reporting rules] --> E
    E --> V[Restricted SQL execution]
    V --> L[(SQLite database)]

    D --> M[Evidence-grounded answer generation]
    F --> M
    L --> M
    M --> N[Answer and supporting evidence]
    N --> H
```

For HYBRID questions, the retrieved policy text is supplied to the SQL generator as evidence. If required evidence or database fields are missing, the system may abstain rather than execute an unsupported query.

## Project Structure

```text
02-Hybrid-RAG-HR-Intelligence-Assistant/
├── data/
│   ├── Northbridge Data Ltd Employee Handbook.pdf
│   ├── departments.csv
│   ├── employees.csv
│   ├── leave_records.csv
│   ├── expenses.csv
│   └── training_records.csv
├── database/
│   ├── schema.sql
│   ├── example_queries.sql
│   └── hr_database.db
├── documents/
│   └── Hybrid-RAG-HR-Intelligence-Assistant-Technical-Report.pdf
├── notebooks/
│   ├── 01-Database-Setup.ipynb
│   ├── 02-Text-to-SQL.ipynb
│   ├── 03-Conversational-RAG.ipynb
│   ├── 04-Hybrid-RAG.ipynb
│   └── 05-System-Evaluation.ipynb
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── setup_database.py
│   ├── rag.py
│   └── pipeline.py
├── tests/
│   └── test_local.py
├── app.py
├── requirements.txt
└── README.md
```

The local ChromaDB index is generated under `database/chroma_db/` and excluded from version control.

## Dataset and Database Design

The Northbridge Data Ltd Employee Handbook is the unstructured knowledge source. The SQLite database contains fictional HR records created for this demonstration.

| Database table | Records |
|---|---:|
| departments | 5 |
| employees | 100 |
| leave_records | 1,170 |
| expenses | 100 |
| training_records | 100 |
| **Total** | **1,475** |

The database uses primary keys, foreign keys, constraints and indexes to support relational queries. Leave records represent one day per row. Financial amounts are represented in integer GBP pence where applicable.

A fixed demonstration reporting date of **31 December 2027** is used for reproducible time-dependent queries. It is not the current real-world date.

### Entity Relationships

```mermaid
erDiagram
    DEPARTMENTS ||--o{ EMPLOYEES : contains
    EMPLOYEES ||--o{ LEAVE_RECORDS : has
    EMPLOYEES ||--o{ EXPENSES : submits
    EMPLOYEES ||--o{ TRAINING_RECORDS : completes
```

## Implementation Pipeline

### 1. Database Setup

Creates and populates a local SQLite database using synthetic department, employee, leave, expense and training records. The setup script creates tables from the SQL schema and inserts generated records; CSV files provide reference exports.

The schema and example SQL queries are available in the `database/` directory.

### 2. Policy-Based Document Chunking

The handbook is segmented using policy identifiers such as `POL-001` and `POL-008`. Longer policy sections are split into overlapping word windows with a target of 1,800 characters and 20 overlapping words.

Each chunk preserves its policy identifier, source page or page range, and policy text.

### 3. Embedding Generation and Vector Storage

Document chunks are embedded using Gemini and stored with their text and metadata in a persistent ChromaDB collection.

| Retrieval setting | Value |
|---|---|
| Embedding batch size | 16 |
| Distance metric | Cosine distance |
| Top-K retrieval | 5 |
| Maximum cosine distance | 0.55 |

The collection can be reused across application runs. A lower cosine distance indicates greater vector similarity, not a probability that the retrieved passage is correct.

### 4. Conversational Query Rewriting

The latest three conversation turns can be used to resolve references in follow-up questions.

| Conversation | Question |
|---|---|
| Original | How much paid sick leave do I get? |
| Follow-up | Does that apply during probation? |
| Rewritten | Does enhanced company sick pay apply during probation? |

The rewritten question is passed to the query router.

### 5. Text-to-SQL

Gemini generates SQLite queries using the actual database schema, reporting conventions and, for Hybrid queries, retrieved policy evidence. SQLite performs joins, filtering, aggregation and calculations. Gemini uses the returned rows to produce a natural-language answer.

### 6. Query Routing

Questions are classified into RAG, SQL, HYBRID or CLARIFY before the corresponding execution path is selected.

### 7. Hybrid Execution

For questions requiring both sources, the assistant:

1. Retrieves the relevant handbook policy.
2. Supplies policy evidence and the database schema to the SQL generator.
3. Generates a query applying the relevant conditions.
4. Executes the query against SQLite.
5. Combines the policy evidence and database results into an answer.

### 8. Streamlit Application

The conversational interface provides:

- Gemini API key configuration.
- Conversation history and a clear-conversation option.
- Query route identification.
- Rewritten query and generated SQL inspection.
- Database result tables.
- Retrieved policy text, page references and cosine distances.

Streamlit session state maintains the conversation and reuses the ChromaDB collection across reruns. The application calls the same backend pipeline as the notebooks.

## Example Use Cases

### Policy Retrieval — RAG

**Question:** What is the company's enhanced sick pay allowance, and does it apply during probation?

**Example answer:** Permanent employees receive up to 10 days of full pay per rolling 12-month period. The enhanced company allowance does not apply during probation.

**Source:** POL-008, PDF page 4.

### Structured Data Retrieval — SQL

**Question:** How many employees work in each department?

**Example SQL:**

```sql
SELECT
    d.department_name,
    COUNT(e.employee_id) AS employee_count
FROM departments AS d
LEFT JOIN employees AS e
    ON d.department_id = e.department_id
GROUP BY d.department_id, d.department_name;
```

| Department | Employee count |
|---|---:|
| IT | 20 |
| HR | 20 |
| Finance | 20 |
| Data Engineering | 20 |
| Operations | 20 |

### Combined Retrieval — Hybrid RAG

**Question:** How many employees live beyond the office attendance distance threshold specified in the employee handbook?

The system retrieves the 60-mile threshold from policies POL-001 and POL-003, then supplies it as evidence for SQL generation.

```sql
SELECT COUNT(*) AS employee_count
FROM employees
WHERE distance_from_office_miles > 60;
```

**Result:** 38 employees.

The result measures the distance condition alone. It does not establish eligibility for the fully remote office-attendance exemption.

### Conversational Department Analysis

In a later Streamlit session, the assistant retrieved the office attendance policy and used the established 60-mile threshold for follow-up SQL queries.

| Department | Total employees | Beyond 60 miles | Percentage |
|---|---:|---:|---:|
| Data Engineering | 20 | 8 | 40% |
| Finance | 20 | 9 | 45% |
| HR | 20 | 7 | 35% |
| IT | 20 | 5 | 25% |
| Operations | 20 | 9 | 45% |
| **Total** | **100** | **38** | **38%** |

The final ranking question returned Finance alone at 45%, omitting Operations, which was tied at the same percentage. The technical report documents this edge case. Preserving tied records in ranking queries and retesting the result is a planned improvement.

## SQL Execution Safeguards

The database execution layer includes:

- Read-only SQLite connections.
- Restricted table and SQL function access.
- Single-statement query execution.
- Rejection of unauthorised database operations.
- Query execution time limits.
- Result-size limits and truncation indicators.

The database restrictions operate separately from the Gemini prompt. These safeguards reduce execution risks in the demonstration environment, but do not guarantee that generated SQL is logically correct or suitable for production HR data.

## System Evaluation

The system was evaluated using local regression tests, SQL example queries, notebook-based evaluations and interactive Streamlit sessions.

| Evaluation component | Observed result |
|---|---|
| Local automated tests | 6/6 passed; 0.002 seconds in the latest run |
| SQL example queries | 8/8 executed successfully in the earlier run |
| Final notebook route classifications | 3/3 correct |
| Final notebook database baseline comparisons | 2/2 matched expected rows |
| RAG probation answer | Correct, manually verified against POL-004 |
| Unsafe modification request | Rejected through the CLARIFY route in the interactive test |
| Streamlit departmental analysis | 38 employees; departmental counts matched the total |
| Streamlit highest-percentage ranking | Partial: correct 45% calculation, but omitted a tied department |

The Hybrid sick-pay screening test returned Employee 001 and Employee 003 after the question was clarified to specify the reporting period and screening conditions. The database cannot verify historical payroll entitlement from current probation status alone.

Earlier runs encountered intermittent SQL-generation abstentions. Retrieval inspection, question normalisation and prompt improvements were used to investigate them. The reported results cover a small, overlapping set of test cases, rather than a general accuracy estimate.

## Getting Started

Run the following commands from the Hybrid RAG project directory.

### 1. Install Dependencies

Optionally, create and activate an isolated Python environment (macOS/Linux):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

The original demonstration used the existing local Python environment; creating a virtual environment is recommended but not required.

Install the dependencies:

```bash
python3 -m pip install -r requirements.txt
```

The project uses pypdf, openai, chromadb, pandas, jupyter and streamlit. SQLite and unittest are included in Python, so a separate SQLite server is not required. Ensure Pandas is explicitly listed in the requirements file because the Streamlit application imports it.

### 2. Configure the Gemini API Key

Obtain a Gemini API key from [Google AI Studio](https://aistudio.google.com/).

The notebooks prompt for a key when one is not already available through the configured environment variable. The Streamlit application accepts a key through its sidebar.

Do not commit API keys or credentials to version control.

### 3. Prepare the Data

Ensure the employee handbook PDF is present in `data/` under its configured filename.

A populated synthetic SQLite database is included. If it does not exist, generate it using:

```bash
python3 -m src.setup_database
```

The setup script refuses to overwrite an existing database.

### 4. Run the Notebooks

Execute the notebooks in the following order:

| Notebook | Purpose |
|---|---|
| 01-Database-Setup | Database setup, schema inspection and SQL exploration |
| 02-Text-to-SQL | Natural-language SQL generation and execution |
| 03-Conversational-RAG | Index construction, retrieval and conversational memory |
| 04-Hybrid-RAG | Routing, combined retrieval and interactive chat |
| 05-System-Evaluation | Route checks, database baselines and answer review |

Use a notebook kernel with the same Python dependencies as the terminal environment.

### 5. Run Local Tests

```bash
python3 -m unittest discover -s tests -v
```

The tests cover local database counts, chunking, embedding order, Hybrid screening, result truncation and unsafe-query rejection.

### 6. Launch the Streamlit Application

```bash
python3 -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501), enter the Gemini API key in the sidebar and start asking questions.

Once the source PDF and SQLite database are available, the application can initialise its knowledge base directly; running every notebook before launching the app is not necessary.

## Limitations

- Uses a single employee handbook and synthetic employee data.
- LLM-generated queries and answers can vary between executions.
- Database queries can be syntactically valid but logically incomplete; ranking ties are one demonstrated edge case.
- Retrieval relevance depends on embedding quality, chunking and distance thresholds.
- Current employment and probation status do not establish historical payroll eligibility.
- A previously established policy threshold can be reused through conversational rewriting without re-verifying the PDF on every SQL follow-up.
- Evaluation coverage remains limited.
- Production-grade identity, row-level authorisation, audit and privacy controls are not implemented.
- Conversation history retains answers and SQL, but older turns do not retain all displayed evidence in the current interface.

## Future Enhancements

- Expand labelled evaluation cases, including tied rankings and rolling-period boundaries.
- Add semantic SQL validation, citation validation and retrieval reranking.
- Preserve complete retrieval and database evidence across conversation turns.
- Monitor query latency, token usage and API costs.
- Introduce multi-document retrieval and additional relational database integrations.
- Add role-based access controls, audit logging and deployment monitoring.

## Technical Documentation

See the [Hybrid RAG HR Intelligence Assistant Technical Report](documents/Hybrid-RAG-HR-Intelligence-Assistant-Technical-Report.pdf) for the full architecture, implementation, screenshots, evaluation findings and troubleshooting observations.

## Development Notes

This project is part of the Intelligence Studio Generative AI and LLM learning portfolio and builds on the separate HR Policy RAG Assistant project. The implementation and documentation were developed with AI assistance and validated through local execution, database queries and application testing.
