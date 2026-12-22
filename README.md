# InterviewFlow AI

A modular backend application that combines document ingestion, retrieval-augmented generation (RAG), conversational memory, and AI-powered interview booking.

## 1. Project Overview

InterviewFlow AI provides two REST APIs:

- **Document Ingestion API:** Uploads PDF and TXT documents, extracts their text, splits the content using selectable chunking strategies, generates embeddings, stores vectors in Qdrant, and saves document metadata in SQLite.
- **Conversational RAG API:** Answers questions using retrieved document context, maintains multi-turn conversation history with Redis, and extracts interview booking information using an LLM.

The application uses a custom RAG pipeline rather than a prebuilt `RetrievalQAChain`.

## 2. Features

### Document Ingestion
- Upload PDF and TXT documents.
- Extract text from uploaded documents.
- Support fixed-size and recursive chunking strategies.
- Generate embeddings using `BAAI/bge-base-en-v1.5`.
- Store document embeddings in Qdrant.
- Store document metadata in SQLite.
- Validate file types and chunking parameters.

### Conversational RAG
- Retrieve relevant document chunks from Qdrant.
- Generate answers using Ollama.
- Use a custom retrieval and generation pipeline.
- Maintain conversation history using Redis.
- Support multi-turn conversations through conversation IDs.
- Use retrieved document context to ground generated answers.

### Interview Booking
- Extract candidate name, email, preferred date, and preferred time using an LLM.
- Support incomplete booking information across multiple messages.
- Save completed booking information in SQLite.
- Prevent sequential duplicate bookings within the same conversation.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Backend framework | FastAPI |
| Programming language | Python 3.11+ |
| Package management | uv |
| LLM runtime | Ollama |
| Language model | llama3.2:1b |
| Embedding model | BAAI/bge-base-en-v1.5 |
| Vector database | Qdrant |
| Relational database | SQLite |
| ORM | SQLAlchemy |
| Conversation memory | Redis |
| Data validation | Pydantic |
| Testing | Pytest |

## 4. Project Structure

```text
interviewflow-ai/
├── app/
│   ├── api/
│   ├── core/
│   ├── database/
│   ├── llm/
│   ├── memory/
│   ├── rag/
│   ├── schemas/
│   └── services/
├── data/
│   └── uploads/
├── scripts/
├── tests/
├── .env.example
├── .gitignore
├── .python-version
├── compose.yaml
├── folderStructure.py
├── main.py
├── pyproject.toml
├── requirements.txt
├── uv.lock
└── README.md
```

## 5. Prerequisites

Install the following:

- Python 3.11 or later
- uv
- Docker Desktop
- Ollama

The project uses the `llama3.2:1b` Ollama model.

Download the model if it is not already installed:

```bash
ollama pull llama3.2:1b
```

## 6. Installation and Setup

### Step 1: Clone the repository

```bash
git clone <repository-url>
cd interviewflow-ai
```

### Step 2: Install dependencies

```bash
uv sync
```

### Step 3: Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

The default local configuration uses:

| Service | Address |
|---|---|
| Ollama | `http://localhost:11434` |
| Redis | `localhost:6381` |
| Qdrant | `http://localhost:6333` |
| SQLite | `sqlite:///./data/interviewflow.db` |

Make sure the environment variables match the configuration in `.env.example`.

### Step 4: Start Redis and Qdrant

Start the infrastructure services:

```bash
docker compose up -d
```

This starts Redis and Qdrant using the configuration in `compose.yaml`.

### Step 5: Verify Ollama

Check that Ollama is running and the required model is installed:

```bash
ollama list
```

Make sure `llama3.2:1b` is available.

### Step 6: Run the application

```bash
uv run uvicorn main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## 7. API Endpoints

### 7.1 Document Ingestion API

**Endpoint**

```http
POST /api/v1/ingestion/upload
```

**Content type:** `multipart/form-data`

| Parameter | Type | Description |
|---|---|---|
| file | File | PDF or TXT document |
| chunking_strategy | String | `fixed` or `recursive` |
| chunk_size | Integer | Configured chunk size |
| chunk_overlap | Integer | Overlap between chunks |

Example using PowerShell:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/v1/ingestion/upload" `
  -F "file=@C:\path\to\your\document.txt" `
  -F "chunking_strategy=recursive" `
  -F "chunk_size=500" `
  -F "chunk_overlap=50"
```

Replace the example file path with the path to an actual PDF or TXT document.

A successful request returns document metadata, including its ID, filename, selected chunking strategy, chunk count, and processing status.

### 7.2 Conversational RAG API

**Endpoint**

```http
POST /api/v1/conversations/chat
```

**Content type:** `application/json`

Request example:

```json
{
  "conversation_id": "interview-conversation-001",
  "message": "What information is required to book an interview?"
}
```

Response format:

```json
{
  "conversation_id": "interview-conversation-001",
  "answer": "Generated response based on the retrieved document context."
}
```

The conversation ID allows the application to retrieve previous messages from Redis and maintain multi-turn context.

If a conversation ID is not provided, the application generates one.

### 7.3 Interview Booking

Interview booking is handled through the conversational endpoint.

Candidates can provide the following information through their messages:

- Candidate name
- Email address
- Preferred date
- Preferred time

The booking extractor uses the LLM to identify these fields. Once all required information is available, the booking service saves the booking in SQLite.

Incomplete booking information can be provided across multiple messages in the same conversation.

## 8. Running Tests

Run the complete test suite:

```bash
uv run pytest -v
```

The tests cover:

- Document processing and text extraction.
- Fixed-size and recursive chunking.
- Ingestion API validation.
- Ingestion service behaviour.
- Conversation handling and multi-turn history.
- Conversation API validation.
- Interview booking extraction and storage.

**Latest recorded test result:**

```text
28 passed
```

## 9. Infrastructure Management

The application uses Docker Compose for Redis and Qdrant.

Useful commands:

```bash
# Start services
docker compose up -d

# Check running services
docker compose ps

# Stop services
docker compose down
```

Qdrant dashboard:

```text
http://localhost:6333/dashboard
```

## 10. Design Notes

- API routes, business services, database access, LLM components, and RAG functionality are separated into modular packages.
- Retrieval and generation are implemented as separate components.
- Redis maintains conversation history.
- Qdrant stores document vectors and their associated payloads.
- SQLite stores document and booking metadata.
- Pydantic schemas provide request validation and response modelling.
- The application uses a custom RAG pipeline without `RetrievalQAChain`.

## 11. Scope and Limitations

This project implements the backend only and does not include a frontend interface.

Generated answers depend on the quality of retrieved context and the capabilities of the locally running language model. Although the prompts encourage grounded responses, unsupported details may occasionally be generated.

Duplicate-booking prevention currently covers sequential requests within the same conversation. Concurrent duplicate requests are not protected by a database-level uniqueness constraint.

---

**InterviewFlow AI — Document-Grounded Conversational RAG and Interview Booking Backend**