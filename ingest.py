"""
Document ingestion script: loads markdown docs, chunks them, generates embeddings,
and inserts into MongoDB Atlas with vector embeddings.
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from dotenv import load_dotenv
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import hashlib

# Load environment variables
load_dotenv()

# Configuration
MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = "ai_demo"
COLLECTION_NAME = "docs"
DOCS_DIR = Path("data/docs")
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

# Validate environment
if not MONGODB_URI:
    raise ValueError("MONGODB_URI environment variable is required. Set it in .env file.")


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    Split text into chunks by paragraphs, with optional overlap.
    Falls back to character-based chunking if no paragraphs found.
    """
    # Split by double newlines (paragraphs)
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    
    if not paragraphs:
        # Fallback: split by single newlines
        paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    
    if not paragraphs:
        # Last resort: character-based chunking
        return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size-overlap)]
    
    chunks = []
    current_chunk = []
    current_length = 0
    
    for para in paragraphs:
        para_length = len(para)
        
        if current_length + para_length > chunk_size and current_chunk:
            # Save current chunk
            chunks.append("\n\n".join(current_chunk))
            # Start new chunk with overlap
            if overlap > 0 and len(current_chunk) > 0:
                current_chunk = [current_chunk[-1]]  # Keep last para for overlap
                current_length = len(current_chunk[0])
            else:
                current_chunk = []
                current_length = 0
        
        current_chunk.append(para)
        current_length += para_length
    
    # Add final chunk
    if current_chunk:
        chunks.append("\n\n".join(current_chunk))
    
    return chunks


def extract_metadata_from_filename(filename: str) -> Dict:
    """Extract title and tags from filename (e.g., '01-embeddings-basics.md')."""
    name = filename.replace(".md", "")
    parts = name.split("-", 1)
    if len(parts) > 1:
        return {"title": parts[1].replace("-", " ").title(), "tags": [parts[1].split("-")[0]]}
    return {"title": name.replace("-", " ").title(), "tags": []}


def load_documents() -> List[Dict]:
    """Load all markdown documents from data/docs directory."""
    if not DOCS_DIR.exists():
        raise FileNotFoundError(f"Documents directory not found: {DOCS_DIR}")
    
    documents = []
    for md_file in sorted(DOCS_DIR.glob("*.md")):
        with open(md_file, "r", encoding="utf-8") as f:
            content = f.read()
        
        metadata = extract_metadata_from_filename(md_file.name)
        documents.append({
            "filename": md_file.name,
            "content": content,
            **metadata
        })
    
    return documents


def main():
    """Main ingestion pipeline."""
    print("🚀 Starting document ingestion...")
    
    # Initialize MongoDB client
    print("📡 Connecting to MongoDB...")
    try:
        client = MongoClient(MONGODB_URI)
        db = client[DB_NAME]
        collection = db[COLLECTION_NAME]
        # Test connection
        client.admin.command('ping')
        print("✅ Connected to MongoDB")
    except Exception as e:
        raise ConnectionError(f"Failed to connect to MongoDB: {e}")
    
    # Load embedding model
    print(f"🤖 Loading embedding model: {EMBEDDING_MODEL}...")
    model = SentenceTransformer(EMBEDDING_MODEL)
    print("✅ Model loaded")
    
    # Load documents
    print(f"📚 Loading documents from {DOCS_DIR}...")
    docs = load_documents()
    print(f"✅ Loaded {len(docs)} documents")
    
    # Process documents
    all_chunks = []
    for doc in docs:
        chunks = chunk_text(doc["content"])
        for idx, chunk_text_content in enumerate(chunks):
            chunk_id = hashlib.md5(f"{doc['filename']}-{idx}".encode()).hexdigest()[:12]
            all_chunks.append({
                "doc_id": doc["filename"],
                "title": doc["title"],
                "chunk_id": chunk_id,
                "text": chunk_text_content,
                "tags": doc.get("tags", []),
                "filename": doc["filename"],
                "chunk_index": idx
            })
    
    print(f"📝 Created {len(all_chunks)} chunks from {len(docs)} documents")
    
    # Generate embeddings
    print("🔢 Generating embeddings...")
    texts = [chunk["text"] for chunk in all_chunks]
    embeddings = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
    print(f"✅ Generated {len(embeddings)} embeddings (dim={len(embeddings[0])})")
    
    # Verify dimension
    if len(embeddings[0]) != EMBEDDING_DIM:
        raise ValueError(f"Embedding dimension mismatch: expected {EMBEDDING_DIM}, got {len(embeddings[0])}")
    
    # Prepare documents for insertion
    print("💾 Preparing documents for MongoDB...")
    documents_to_insert = []
    for chunk, embedding in zip(all_chunks, embeddings):
        documents_to_insert.append({
            "doc_id": chunk["doc_id"],
            "title": chunk["title"],
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "tags": chunk["tags"],
            "embedding": embedding.tolist(),  # Convert numpy array to list
            "created_at": datetime.utcnow()
        })
    
    # Clear existing collection (optional - comment out to append)
    print("🗑️  Clearing existing collection...")
    collection.delete_many({})
    
    # Insert documents
    print(f"📤 Inserting {len(documents_to_insert)} documents into MongoDB...")
    result = collection.insert_many(documents_to_insert)
    print(f"✅ Inserted {len(result.inserted_ids)} documents")
    
    # Verify insertion
    count = collection.count_documents({})
    print(f"✅ Collection now contains {count} documents")
    
    # Check for vector search index (informational)
    print("\n⚠️  REMINDER: Ensure you've created a vector search index in Atlas:")
    print("   - Database: ai_demo")
    print("   - Collection: docs")
    print("   - Field: embedding")
    print("   - Dimensions: 384")
    print("   - Similarity: cosine")
    
    print("\n✨ Ingestion complete!")


if __name__ == "__main__":
    main()


