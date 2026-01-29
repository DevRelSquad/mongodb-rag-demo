# Hybrid Search: Combining Vector and Keyword Search

Hybrid search combines the strengths of semantic (vector) and lexical (keyword) search for superior results.

## Why Hybrid Search?

Each search type has limitations:
- **Vector search**: Great for semantic similarity but may miss exact matches
- **Keyword search**: Finds exact terms but misses synonyms and related concepts

Hybrid search leverages both approaches.

## Implementation Strategies

### Parallel Search

Run both searches independently and merge results:
1. Execute vector search
2. Execute keyword/text search
3. Combine and deduplicate results
4. Rerank using combined scores

### Reciprocal Rank Fusion (RRF)

Merge results using rank-based scoring:
- Assign scores based on position in each result set
- Combine scores: `1 / (k + rank)` for each result
- Sort by combined score

### Weighted Combination

Combine similarity scores with weights:
```
final_score = α × vector_score + (1-α) × keyword_score
```

Tune α based on your use case (typically 0.7-0.8 for vector).

## MongoDB Implementation

MongoDB supports hybrid search:
1. Use $vectorSearch for semantic search
2. Use $search (Atlas Search) for keyword search
3. Combine results using $unionWith or manual merging
4. Rerank with custom scoring

## When to Use Hybrid

Hybrid search is beneficial when:
- Users mix semantic and exact queries
- Domain has specific terminology
- You need to find both concepts and entities
- Results require high precision

## Performance Considerations

- Hybrid search is slower (two queries + merging)
- Consider caching for common queries
- Use async parallel execution
- Optimize both search paths independently

## Best Practices

1. **Start with vector-only**: Add keyword search if needed
2. **Tune weights**: Test different α values
3. **Monitor both paths**: Track performance of each search type
4. **User feedback**: Let users choose search type preference
5. **A/B testing**: Compare hybrid vs. vector-only results


