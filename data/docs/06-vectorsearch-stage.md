# MongoDB $vectorSearch Aggregation Stage

The $vectorSearch stage is MongoDB Atlas's native vector search operator, designed for efficient semantic search within aggregation pipelines.

## Stage Requirements

**Critical:** $vectorSearch MUST be the first stage in your aggregation pipeline. It cannot be used after other stages like $match or $project.

## Basic Syntax

```javascript
{
  $vectorSearch: {
    index: "vector_index",
    path: "embedding",
    queryVector: [0.1, 0.2, ...],
    numCandidates: 100,
    limit: 5
  }
}
```

## Parameters

- **index**: Name of your vector search index in Atlas
- **path**: Field path containing the embedding vector
- **queryVector**: The query embedding (must match index dimensions)
- **numCandidates**: Number of candidates for ANN search
- **limit**: Maximum number of results to return
- **filter**: Optional metadata filter (e.g., by tags, dates)

## Retrieving Scores

Use $addFields with $meta to extract similarity scores:

```javascript
{
  $addFields: {
    score: { $meta: "vectorSearchScore" }
  }
}
```

The score represents similarity (higher = more similar), typically normalized between 0 and 1 for cosine similarity.

## Common Patterns

Combine with other stages after $vectorSearch:
- $project to shape output
- $lookup to join with other collections
- $group for aggregations
- $sort for additional ranking


