# Vector Search Index Configuration

Properly configuring vector search indexes in MongoDB Atlas is essential for optimal performance and accuracy.

## Index Structure

A vector search index defines:
- **Field path**: Where embeddings are stored (e.g., "embedding")
- **Dimensions**: Vector size (must match your embedding model)
- **Similarity metric**: How similarity is calculated (cosine, euclidean, dotProduct)

## Index Creation

Create indexes via Atlas UI or API:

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

## Dimension Matching

**Critical**: Index dimensions must exactly match embedding dimensions:
- all-MiniLM-L6-v2 → 384 dimensions
- text-embedding-ada-002 → 1536 dimensions
- Mismatched dimensions cause search failures

## Similarity Metrics

- **cosine**: Best for text embeddings, ignores magnitude
- **euclidean**: Measures straight-line distance
- **dotProduct**: Requires normalized vectors

For text, cosine similarity is almost always the right choice.

## Index Building

- Indexes build asynchronously after creation
- Building time depends on collection size
- Monitor build progress in Atlas UI
- Queries fail if index isn't ready

## Multiple Indexes

You can create multiple indexes on different fields:
- Different embedding models
- Different similarity metrics
- A/B testing scenarios

## Best Practices

1. **Create index before ingestion**: Or at least before querying
2. **Verify dimensions**: Double-check embedding and index dimensions match
3. **Monitor build status**: Wait for index to finish before testing
4. **Test queries**: Verify $vectorSearch works after index creation
5. **Document index names**: Use consistent, descriptive names


