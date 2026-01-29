"""
FastAPI backend for Atlas Vector Search RAG-lite demo.
Provides /search and /ask endpoints using MongoDB $vectorSearch.
"""

import os
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import openai
from datetime import datetime

# Load environment variables
load_dotenv()

# Configuration
MONGODB_URI = os.getenv("MONGODB_URI")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DB_NAME = "ai_demo"
COLLECTION_NAME = "docs"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

# Validate MongoDB URI
if not MONGODB_URI:
    raise ValueError("MONGODB_URI environment variable is required. Set it in .env file.")

# Initialize MongoDB client
try:
    client = MongoClient(MONGODB_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]
    # Test connection
    client.admin.command('ping')
except Exception as e:
    raise ConnectionError(f"Failed to connect to MongoDB: {e}")

# Initialize embedding model (cached globally)
print("Loading embedding model...")
embedding_model = SentenceTransformer(EMBEDDING_MODEL)
print("Embedding model loaded")

# Initialize OpenAI client if API key exists
openai_client = None
if OPENAI_API_KEY:
    try:
        openai_client = openai.OpenAI(api_key=OPENAI_API_KEY)
        print("OpenAI client initialized (RAG enabled)")
    except Exception as e:
        print(f"Warning: Failed to initialize OpenAI client: {e}")
        openai_client = None
else:
    print("OpenAI API key not found (RAG disabled, will return chunks only)")

# Initialize FastAPI app
app = FastAPI(title="Atlas Vector Search API", version="1.0.0")

# Add CORS middleware for Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    """Request model for /ask endpoint."""
    query: str
    k: int = 5
    num_candidates: Optional[int] = None
    exact: bool = False
    tag_filter: Optional[str] = None


def generate_embedding(text: str) -> List[float]:
    """Generate embedding for query text."""
    embedding = embedding_model.encode(text, convert_to_numpy=True)
    return embedding.tolist()


def vector_search(
    query_embedding: List[float],
    k: int = 5,
    num_candidates: Optional[int] = None,
    exact: bool = False,
    tag_filter: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Perform vector search using MongoDB $vectorSearch aggregation stage.
    
    Args:
        query_embedding: Query vector (384 dimensions)
        k: Number of results to return
        num_candidates: Number of candidates for ANN (default: k * 20)
        exact: Use exact nearest neighbor (ENN) instead of approximate (ANN)
        tag_filter: Optional tag to filter results
    
    Returns:
        List of documents with scores
    """
    # Default numCandidates based on MongoDB guidance
    if num_candidates is None:
        num_candidates = k * 20
    
    # For exact search: MongoDB Atlas Vector Search doesn't have a direct "exact" parameter.
    # To approximate exact nearest neighbor search, we set numCandidates to the collection size
    # (or a very high value) so the ANN algorithm considers all vectors.
    if exact:
        collection_count = collection.count_documents({})
        num_candidates = max(num_candidates, collection_count)
    
    # Build filter for tag if provided
    filter_stage = {}
    if tag_filter:
        filter_stage = {"tags": tag_filter}
    
    # Build aggregation pipeline
    # $vectorSearch MUST be the first stage
    pipeline = [
        {
            "$vectorSearch": {
                "index": "vector_index",  # Index name (user must create in Atlas)
                "path": "embedding",
                "queryVector": query_embedding,
                "numCandidates": num_candidates,
                "limit": k,
                **({"filter": filter_stage} if filter_stage else {})
            }
        },
        {
            "$addFields": {
                "score": {"$meta": "vectorSearchScore"}  # Extract similarity score
            }
        },
        {
            "$project": {
                "_id": 1,
                "doc_id": 1,
                "title": 1,
                "chunk_id": 1,
                "text": 1,
                "tags": 1,
                "score": 1,
                "created_at": 1
            }
        }
    ]
    
    try:
        results = list(collection.aggregate(pipeline))
        # Convert ObjectId to string for JSON serialization
        for result in results:
            if "_id" in result:
                result["_id"] = str(result["_id"])
            if "created_at" in result and result["created_at"]:
                result["created_at"] = result["created_at"].isoformat()
        return results
    except Exception as e:
        error_msg = str(e)
        if "index" in error_msg.lower() or "vector" in error_msg.lower():
            raise HTTPException(
                status_code=500,
                detail=f"Vector search index error. Ensure you've created a vector search index named 'vector_index' in Atlas. Error: {error_msg}"
            )
        raise HTTPException(status_code=500, detail=f"Search failed: {error_msg}")


@app.get("/")
def root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "Atlas Vector Search API",
        "rag_enabled": openai_client is not None
    }


@app.get("/search")
def search(
    q: str = Query(..., description="Search query text"),
    k: int = Query(5, ge=1, le=100, description="Number of results"),
    num_candidates: Optional[int] = Query(None, ge=1, description="Number of candidates for ANN (default: k * 20)"),
    exact: bool = Query(False, description="Use exact nearest neighbor (high numCandidates)"),
    tag_filter: Optional[str] = Query(None, description="Filter by tag")
):
    """
    Semantic search using Atlas Vector Search.
    
    Uses $vectorSearch aggregation stage (must be first stage).
    Returns top-k results with similarity scores.
    """
    if not q.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    # Generate query embedding
    try:
        query_embedding = generate_embedding(q)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate embedding: {e}")
    
    # Verify embedding dimension
    if len(query_embedding) != EMBEDDING_DIM:
        raise HTTPException(
            status_code=500,
            detail=f"Embedding dimension mismatch: expected {EMBEDDING_DIM}, got {len(query_embedding)}"
        )
    
    # Perform vector search
    try:
        results = vector_search(
            query_embedding=query_embedding,
            k=k,
            num_candidates=num_candidates,
            exact=exact,
            tag_filter=tag_filter
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {e}")
    
    return {
        "query": q,
        "k": k,
        "num_candidates": num_candidates or (k * 20),
        "exact": exact,
        "results_count": len(results),
        "results": results
    }


@app.post("/ask")
def ask(request: AskRequest):
    """
    RAG endpoint: retrieves relevant chunks and optionally generates answer using OpenAI.
    
    If OPENAI_API_KEY is not set, returns retrieved chunks only.
    """
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    # Generate query embedding
    try:
        query_embedding = generate_embedding(request.query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate embedding: {e}")
    
    # Perform vector search
    try:
        chunks = vector_search(
            query_embedding=query_embedding,
            k=request.k,
            num_candidates=request.num_candidates,
            exact=request.exact,
            tag_filter=request.tag_filter
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {e}")
    
    if not chunks:
        return {
            "query": request.query,
            "answer": "No relevant documents found.",
            "chunks": [],
            "rag_enabled": openai_client is not None
        }
    
    # If OpenAI is available, generate answer
    answer = None
    if openai_client:
        try:
            # Build context from retrieved chunks
            context = "\n\n".join([
                f"[Document: {chunk['title']}]\n{chunk['text']}"
                for chunk in chunks
            ])
            
            # Generate answer using OpenAI
            response = openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that answers questions based on the provided context. If the context doesn't contain enough information, say so."
                    },
                    {
                        "role": "user",
                        "content": f"Context:\n{context}\n\nQuestion: {request.query}\n\nAnswer:"
                    }
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            answer = response.choices[0].message.content.strip()
        except Exception as e:
            # If OpenAI fails, return chunks only
            answer = f"[OpenAI error: {e}. Returning retrieved chunks only.]"
    
    return {
        "query": request.query,
        "answer": answer,
        "chunks": chunks,
        "rag_enabled": openai_client is not None
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

