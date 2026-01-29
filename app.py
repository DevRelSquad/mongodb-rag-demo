"""
Streamlit UI for Atlas Vector Search RAG-lite demo.
Provides interactive interface for semantic search and RAG.
"""

import streamlit as st
import requests
import json
from typing import Optional

# Configuration
API_URL = "http://localhost:8000"

# Page config
st.set_page_config(
    page_title="Atlas Vector Search RAG-lite",
    page_icon="🔍",
    layout="wide"
)

# Title
st.title("🔍 Atlas Vector Search RAG-lite Demo")
st.markdown("Semantic search using MongoDB Atlas Vector Search with optional RAG")

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Search Settings")
    
    k = st.slider(
        "Number of results (k)",
        min_value=1,
        max_value=20,
        value=5,
        help="Number of top results to return"
    )
    
    num_candidates_multiplier = st.slider(
        "numCandidates multiplier",
        min_value=1,
        max_value=100,
        value=20,
        help="numCandidates = k × multiplier. Higher values improve ANN accuracy but are slower."
    )
    
    num_candidates = k * num_candidates_multiplier
    
    exact_mode = st.toggle(
        "Exact Nearest Neighbor (ENN)",
        value=False,
        help="Use exact search (sets numCandidates to collection size). Slower but more accurate."
    )
    
    tag_filter = st.text_input(
        "Tag filter (optional)",
        value="",
        help="Filter results by tag (e.g., 'embeddings', 'ann', 'rag')"
    )
    
    st.divider()
    st.markdown("### 📊 About")
    st.markdown("""
    **ANN vs ENN:**
    - **ANN (Approximate)**: Fast, uses numCandidates to balance speed/accuracy
    - **ENN (Exact)**: Slower, searches entire collection
    
    **numCandidates:**
    - Controls ANN search quality
    - Higher = more accurate but slower
    - MongoDB recommends: k × 20 (default)
    """)

# Main content area
# Initialize session state for query if not exists
if "search_query" not in st.session_state:
    st.session_state.search_query = ""

query = st.text_input(
    "🔎 Enter your search query",
    value=st.session_state.search_query,
    placeholder="e.g., What is approximate nearest neighbor search?",
    key="search_query"
)

col1, col2 = st.columns([1, 1])

with col1:
    search_button = st.button("🔍 Search", type="primary", use_container_width=True)

with col2:
    ask_button = st.button("💬 Ask (RAG)", use_container_width=True)

# Check API connection
try:
    response = requests.get(f"{API_URL}/", timeout=2)
    api_status = response.json()
    rag_enabled = api_status.get("rag_enabled", False)
except:
    st.error("❌ Cannot connect to API. Make sure FastAPI is running: `uvicorn api:app --reload`")
    st.stop()

if not rag_enabled:
    st.info("ℹ️ OpenAI API key not set. RAG functionality disabled. The 'Ask' button will return retrieved chunks only.")

# Handle search
if search_button and query:
    with st.spinner("Searching..."):
        try:
            params = {
                "q": query,
                "k": k,
                "num_candidates": num_candidates,
                "exact": exact_mode
            }
            if tag_filter:
                params["tag_filter"] = tag_filter
            
            response = requests.get(f"{API_URL}/search", params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            st.success(f"✅ Found {data['results_count']} results")
            
            # Display results
            for idx, result in enumerate(data["results"], 1):
                with st.expander(f"📄 Result {idx}: {result['title']} (score: {result['score']:.4f})"):
                    st.markdown(f"**Document:** `{result['doc_id']}`")
                    st.markdown(f"**Chunk ID:** `{result['chunk_id']}`")
                    if result.get('tags'):
                        st.markdown(f"**Tags:** {', '.join(result['tags'])}")
                    st.markdown("**Text:**")
                    st.markdown(result['text'])
                    st.caption(f"Score: {result['score']:.6f}")
        
        except requests.exceptions.RequestException as e:
            st.error(f"❌ Search failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    st.json(error_detail)
                except:
                    st.text(e.response.text)

# Handle RAG ask
if ask_button and query:
    with st.spinner("Retrieving context and generating answer..."):
        try:
            payload = {
                "query": query,
                "k": k,
                "num_candidates": num_candidates,
                "exact": exact_mode
            }
            if tag_filter:
                payload["tag_filter"] = tag_filter
            
            response = requests.post(f"{API_URL}/ask", json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            # Display answer
            st.header("💬 Answer")
            if data.get("answer"):
                st.markdown(data["answer"])
            else:
                st.info("No answer generated. See retrieved chunks below.")
            
            # Display retrieved chunks
            st.header("📚 Retrieved Chunks")
            st.info(f"Retrieved {len(data['chunks'])} chunks for context")
            
            for idx, chunk in enumerate(data["chunks"], 1):
                with st.expander(f"📄 Chunk {idx}: {chunk['title']} (score: {chunk['score']:.4f})"):
                    st.markdown(f"**Document:** `{chunk['doc_id']}`")
                    st.markdown(f"**Chunk ID:** `{chunk['chunk_id']}`")
                    if chunk.get('tags'):
                        st.markdown(f"**Tags:** {', '.join(chunk['tags'])}")
                    st.markdown("**Text:**")
                    st.markdown(chunk['text'])
                    st.caption(f"Score: {chunk['score']:.6f}")
        
        except requests.exceptions.RequestException as e:
            st.error(f"❌ RAG request failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    st.json(error_detail)
                except:
                    st.text(e.response.text)

# Example queries - show as copyable suggestions
if not query:
    st.markdown("---")
    st.subheader("💡 Demo Queries")
    st.markdown("**Try these queries to see semantic search in action:**")
    
    demo_queries = [
        "What is the difference between approximate and exact nearest neighbor search?",
        "How does numCandidates affect search quality and performance?",
        "What are common pitfalls in RAG systems?",
        "What is RAG and how does it work?",
        "What are the best practices for chunking documents?",
        "How do you evaluate RAG system quality?",
        "What is hybrid search and when should you use it?",
        "How do you handle errors in vector search systems?",
        "Explain how vector embeddings work",
        "What is metadata filtering in vector search?"
    ]
    
    # Display queries in a clean format
    for i, demo_query in enumerate(demo_queries, 1):
        st.markdown(f"{i}. `{demo_query}`")


