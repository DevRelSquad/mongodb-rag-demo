# Metadata Filtering in Vector Search

Metadata filtering allows you to combine semantic search with traditional database queries, enabling powerful hybrid search capabilities.

## Why Filter?

Pure vector search finds semantically similar content, but you often need to constrain results by:
- Document categories or tags
- Date ranges
- User permissions
- Business rules
- Quality thresholds

## Filtering in $vectorSearch

MongoDB Atlas Vector Search supports filtering directly in the $vectorSearch stage:

```javascript
{
  $vectorSearch: {
    index: "vector_index",
    path: "embedding",
    queryVector: [...],
    numCandidates: 100,
    limit: 5,
    filter: {
      tags: "embeddings",
      created_at: { $gte: ISODate("2024-01-01") }
    }
  }
}
```

## Filter Best Practices

1. **Index metadata fields**: Create regular indexes on frequently filtered fields
2. **Filter early**: Apply filters in $vectorSearch, not after
3. **Balance selectivity**: Too restrictive filters may return few results
4. **Combine with post-filtering**: Use $match after $vectorSearch for complex logic

## Common Use Cases

- **Multi-tenant systems**: Filter by tenant_id
- **Content moderation**: Exclude flagged content
- **Temporal filtering**: Recent documents only
- **Category search**: "Find similar items in Electronics category"
- **Access control**: User-specific document visibility

## Performance Considerations

Filters reduce the search space, which can improve query speed. However, very selective filters combined with high numCandidates may require scanning more candidates to find enough matches.


