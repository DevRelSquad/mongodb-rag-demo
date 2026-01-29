# Optimizing Vector Search Queries

Several techniques can improve query performance and result quality in production RAG systems.

## numCandidates Tuning

The numCandidates parameter is your primary tuning knob:
- **Too low**: Fast but misses relevant results
- **Too high**: Accurate but slow, diminishing returns
- **Sweet spot**: Usually k × 20, but test for your data

## Batch Queries

Process multiple queries together when possible:
- Reduces connection overhead
- Enables parallel processing
- More efficient for bulk operations

## Embedding Caching

Cache query embeddings for:
- Frequently asked questions
- Similar queries (semantic caching)
- User session queries

## Index Selection

Choose the right index type:
- HNSW: Fast queries, slower builds, higher memory
- IVF: Faster builds, lower memory, slightly slower queries
- Consider your query vs. update frequency

## Filter Optimization

Apply filters efficiently:
- Use indexed fields in $vectorSearch filter
- Combine multiple filters in single stage
- Avoid post-filtering when possible

## Result Limiting

Only retrieve what you need:
- Set limit appropriately (don't over-fetch)
- Use pagination for large result sets
- Consider top-k reranking instead of large k

## Monitoring

Track query performance:
- Latency percentiles (p50, p95, p99)
- Throughput (queries per second)
- Error rates
- Result quality metrics

## Scaling Strategies

As data grows:
- Shard collections by metadata (e.g., tenant, category)
- Use read replicas for query distribution
- Consider dedicated query nodes
- Implement query result caching


