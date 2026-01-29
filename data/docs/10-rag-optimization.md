# Optimizing RAG Performance

Several techniques can significantly improve RAG system quality and efficiency.

## Query Expansion

Generate multiple query variations to retrieve more comprehensive context:
- Paraphrase the original question
- Extract key entities and search for each
- Use LLM to generate related questions

## Reranking

Improve result quality by reranking retrieved chunks:
- Use cross-encoder models for more accurate scoring
- Apply domain-specific relevance signals
- Combine multiple ranking signals

## Hybrid Search

Combine vector search with keyword search:
- Vector search for semantic similarity
- Keyword search for exact matches and entities
- Fuse results using reciprocal rank fusion or learned weights

## Chunk Diversity

Ensure retrieved chunks cover different aspects:
- Deduplicate very similar chunks
- Enforce diversity constraints
- Cluster results and select from each cluster

## Prompt Engineering

Structure prompts effectively:
- Place context before the question
- Use clear delimiters between chunks
- Include instructions for handling uncertainty
- Specify answer format and length

## Caching Strategies

Cache frequently asked questions:
- Cache embeddings for common queries
- Cache LLM responses for identical questions
- Use semantic caching (similar queries → cached answers)

## Monitoring and Evaluation

Track key metrics:
- Retrieval precision/recall
- Answer quality (human evaluation or LLM-as-judge)
- Latency (retrieval + generation)
- User feedback and corrections


