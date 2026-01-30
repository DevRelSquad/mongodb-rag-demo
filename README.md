# Atlas Vector Search RAG-lite Demo

A working demo that semantically searches documents using MongoDB Atlas Vector Search (`$vectorSearch`) with optional RAG (Retrieval-Augmented Generation) using an LLM.

## Quick Start

### 1. Prerequisites

- Python 3.11+
- MongoDB Atlas account with a cluster
- (Optional) OpenAI API key for RAG functionality

### 2. Setup

```bash
# Create virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file and fill in your credentials
cp .env.example .env
# Edit .env with your MONGODB_URI and optional OPENAI_API_KEY
```

**Sharing or recreating the exact environment**

```bash
# Capture current environment (run with venv activated)
pip freeze > requirements.txt

# Recreate environment elsewhere
pip install -r requirements.txt
```

The repo’s `requirements.txt` is a pinned `pip freeze` snapshot so others get the same versions.

### 3. Create Vector Search Index in Atlas

**IMPORTANT:** Before running the ingestion, you must create a vector search index in MongoDB Atlas.

1. Go to your Atlas cluster → **Search** tab
2. Click **Create Search Index**
3. Choose **JSON Editor**
4. Select your database: `ai_demo` and collection: `docs`
5. Paste the following index configuration:

```json
{
  "fields": [
    {
      "type": "vector",
      "path": "embedding",
      "numDimensions": 384,
      "similarity": "cosine"
    }
  ]
}
```

6. Name the index (e.g., `vector_index`) and click **Create**
7. **Wait for the index to finish building** (usually 1-2 minutes)

### 4. Run the Demo

#### Step 1: Ingest Documents

First, populate MongoDB with documents and embeddings:

```bash
# Activate virtual environment (if using one)
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Run ingestion script
python ingest.py
```

This will:
- Load markdown documents from `data/docs/`
- Chunk the documents
- Generate 384-dimensional embeddings using `all-MiniLM-L6-v2`
- Insert documents into MongoDB Atlas

#### Step 2: Start the Backend Server

In your first terminal:

```bash
# Activate virtual environment (if using one)
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Start FastAPI backend
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: `http://localhost:8000`
- API Docs: `http://localhost:8000/docs` (Swagger UI)
- Health Check: `http://localhost:8000/`

#### Step 3: Start the Frontend UI

In a second terminal:

```bash
# Activate virtual environment (if using one)
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Start Streamlit UI
streamlit run app.py --server.port 8501
```

The Streamlit app will automatically open at `http://localhost:8501`

#### Testing the App

Once both servers are running:

1. **Open the UI**: Navigate to `http://localhost:8501` in your browser
2. **Try a search**: Enter a query like "What is RAG?" and click "🔍 Search"
3. **Test RAG**: Click "💬 Ask (RAG)" to see AI-generated answers (requires OpenAI API key)
4. **Try demo queries**: Copy any of the suggested queries from the UI

#### Stopping the Servers

Press `Ctrl+C` in each terminal to stop the servers.

Or use:
```bash
# Stop FastAPI
pkill -f "uvicorn api:app"

# Stop Streamlit
pkill -f "streamlit run app.py"
```

#### Quick Start (All Commands)

If you've already ingested data and just want to start the servers:

```bash
# Terminal 1 - Backend
source .venv/bin/activate && uvicorn api:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 - Frontend  
source .venv/bin/activate && streamlit run app.py --server.port 8501
```

## Project Structure

```
.
├── README.md           # This file
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variables template
├── ingest.py           # Document ingestion script
├── api.py              # FastAPI backend with /search and /ask endpoints
├── app.py              # Streamlit UI
└── data/
    └── docs/           # Source markdown documents
```

## API Endpoints

### GET /search

Semantic search using Atlas Vector Search.

**Query Parameters:**
- `q` (required): Search query text
- `k` (default: 5): Number of results to return
- `num_candidates` (default: k * 20): Number of candidates for ANN search
- `exact` (default: false): Use exact nearest neighbor (ENN) instead of approximate (ANN)
- `tag_filter` (optional): Filter results by tag (e.g., `tag_filter=embeddings`)

**Example:**
```
GET /search?q=what is vector search&k=5&num_candidates=100
```

### POST /ask

RAG endpoint that retrieves relevant chunks and optionally generates an answer using OpenAI.

**Body:**
```json
{
  "query": "What is approximate nearest neighbor search?",
  "k": 5,
  "num_candidates": 100,
  "exact": false,
  "tag_filter": null
}
```

**Response:**
- If `OPENAI_API_KEY` is set: Returns generated answer + retrieved chunks
- If not set: Returns retrieved chunks only

## MongoDB Schema

Documents in the `ai_demo.docs` collection have the following schema:

```python
{
  "_id": ObjectId,
  "doc_id": str,           # Source document identifier
  "title": str,            # Document title
  "chunk_id": str,         # Unique chunk identifier
  "text": str,             # Chunk text content
  "tags": [str],           # Array of tags for filtering
  "embedding": [float],    # 384-dimensional vector
  "created_at": datetime   # Timestamp
}
```

## Troubleshooting

### "Index not found" error
- Ensure you've created the vector search index in Atlas (see step 3 above)
- Wait for the index to finish building (check the Search tab in Atlas UI)
- Verify the index is on database `ai_demo`, collection `docs`, field `embedding`

### "Dimension mismatch" error
- The embedding model (all-MiniLM-L6-v2) produces 384-dimensional vectors
- Ensure your Atlas index is configured with `numDimensions: 384`

### Connection errors
- Verify your `MONGODB_URI` in `.env` is correct
- Check that your IP address is whitelisted in Atlas Network Access
- Ensure your cluster is running

### Empty results
- Run `python ingest.py` to populate the collection
- Check that documents were inserted: `db.docs.countDocuments()` in MongoDB shell
- Verify the index is built and active

### OpenAI errors (if using RAG)
- Verify `OPENAI_API_KEY` is set correctly in `.env`
- Check your OpenAI account has available credits

## How It Works

1. **Ingestion (`ingest.py`):**
   - Loads markdown documents from `data/docs/`
   - Splits documents into chunks (by paragraphs)
   - Generates embeddings using sentence-transformers
   - Inserts documents with embeddings into MongoDB

2. **Search (`api.py` /search endpoint):**
   - Uses MongoDB `$vectorSearch` aggregation stage (must be first stage)
   - Supports both ANN (approximate) and ENN (exact) search
   - `numCandidates` controls ANN quality: higher = more accurate but slower
   - Returns results with similarity scores via `$meta: "vectorSearchScore"`

3. **RAG (`api.py` /ask endpoint):**
   - Retrieves top-k relevant chunks
   - If OpenAI key exists, generates answer using retrieved context
   - Otherwise, returns retrieved chunks only

## Demo Questions

Try these queries to see impressive results:

1. **"What is the difference between approximate and exact nearest neighbor search?"**
   - Should retrieve chunks about ANN vs ENN trade-offs

2. **"How does numCandidates affect search quality and performance?"**
   - Should find relevant chunks explaining the parameter

3. **"What are common pitfalls in RAG systems?"**
   - Should surface chunks about RAG challenges and solutions


