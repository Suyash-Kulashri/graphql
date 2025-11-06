# RAG PDF Assistant — Project Guide

A Retrieval-Augmented Generation (RAG) app built with Streamlit, LangChain, Milvus (vector DB), and Neo4j (graph DB). Upload PDFs or URLs, ask questions, and get grounded answers with citations.

## Contents
- Overview and Workflow
- Project Structure
- Setup and Configuration
- Milvus (Vector DB) Setup via Docker
- Neo4j (Graph DB) Setup via Docker
- Running the App
- How It Works (RAG flow)
- LangChain usage in this app
- Troubleshooting

---

## Overview and Workflow
High-level flow:
1) Ingest documents (PDF upload or URL list)
2) Extract text → split into chunks → create embeddings → store in Milvus
3) User asks a question
4) Embed the query → vector search in Milvus → retrieve top chunks
5) Build a prompt with retrieved context → call LLM → return answer with sources

## Project Structure
```
graphql-v1.1/
  app.py                 # Streamlit UI + app orchestration
  rag_processor.py       # PDF text extraction, chunking, embeddings, Milvus I/O
  rag_qa_chain.py        # RAG QA chain: retrieval + LLM generation
  rag_database.py        # Milvus and Neo4j data access (init, analytics, tracking)
  rag_config.py          # Env-driven config (OpenAI, Milvus, Neo4j, chunking)
  rag_process_urls.py    # Batch process PDFs from URLs in urls.txt
  urls.txt               # Optional list of PDF URLs (one per line)
  requirements.txt       # Python dependencies
  rag_readme.md          # Legacy/older readme (kept for reference)
```

## Setup and Configuration
1) Python environment
```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2) Environment variables (create a .env file or export vars)
```
OPENAI_API_KEY=your_openai_api_key

# Milvus
MILVUS_HOST=localhost
MILVUS_PORT=19530

# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
```

## Milvus (Vector DB) Setup via Docker
Use your exact commands to run Milvus standalone via Docker Compose:

1) Download the compose file:
```
https://github.com/milvus-io/milvus/releases/download/v2.4.3/milvus-standalone-docker-compose.yml
```

2) Start Milvus:
```
docker compose -f milvus-standalone-docker-compose.yml up -d
```

3) Check Milvus status:
```
docker compose -f milvus-standalone-docker-compose.yml ps
```

4) (Optional) Re-run to ensure connections are up:
```
docker compose -f milvus-standalone-docker-compose.yml up -d
```

Notes:
- The app expects Milvus at host/port from `rag_config.py` (defaults: localhost:19530).
- Index used in code: IVF_FLAT (metric L2, nlist 1024).

## Neo4j (Graph DB) Setup via Docker
Run Neo4j in Docker (adjust password to match your .env):
```
docker run -d --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/your_password \
  neo4j:5.15.0
```

Open Neo4j Browser at http://localhost:7474 (user: neo4j, password you set). The app will automatically create a uniqueness constraint on `(:User {username})` and tracks:
- Uploads: `(:User)-[:UPLOADED]->(:Document)` with metadata (filename, size, processing time, source_type)
- Queries: `(:User)-[:ASKED]->(:Query)` with query text, response time, sources count

## Running the App
```
streamlit run app.py
```
Open `http://localhost:8501`.

Quick flow:
- Register → Login
- Upload PDFs or provide a text file with URLs
- Ask questions in chat → see answers with cited sources
- View Analytics (Recent Activity, Document Library, metrics)

## How It Works (RAG Flow)
1) Ingestion
- PDF text extraction (pypdf)
- Chunking via LangChain `RecursiveCharacterTextSplitter` (size from `rag_config.py`)
- Embeddings via LangChain `OpenAIEmbeddings` → stored in Milvus with metadata (source, page)

2) Retrieval
- Embed user query → Milvus similarity search (top-k)

3) Generation
- Build a prompt with retrieved context + short chat history → LangChain `ChatOpenAI` → response
- Sources are surfaced back in the UI

## LangChain usage in current application
- PDF ingestion: LangChain splits text and creates embeddings for chunks (stored in Milvus).
- Retrieval: LangChain embeds queries for vector search in Milvus.
- Generation: LangChain’s ChatOpenAI generates answers using retrieved context (RAG).
- Why it matters
  - The split/embedding steps enable fast semantic search over your PDFs.
  - The LLM receives grounded context to produce accurate, source-backed answers.

## Troubleshooting
- Milvus not reachable
  - Ensure compose is up and `MILVUS_HOST`/`MILVUS_PORT` match
  - `docker compose -f milvus-standalone-docker-compose.yml ps`

- Neo4j errors (e.g., constraint creation)
  - Ensure instance is up and credentials match .env
  - If you had duplicate users before constraints existed, clear or dedupe data in Neo4j

- SSL errors when downloading PDFs from some sites
  - Some hosts have certificate issues; try different sources or download locally

- Empty analytics (Recent Activity/Document Library)
  - Upload at least one document and ask a question; analytics populate from these actions

---

## Tech Notes
- Embedding model: `text-embedding-3-small` (1536-d)
- LLM: configurable via `rag_config.py` (default `gpt-4-turbo-preview`)
- Milvus index: IVF_FLAT (L2)
- Data persisted across restarts (Milvus and Neo4j volumes/containers)


