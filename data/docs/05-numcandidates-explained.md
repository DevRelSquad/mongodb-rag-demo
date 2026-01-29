# Understanding numCandidates

The numCandidates parameter is one of the most important settings for tuning ANN search quality and performance in MongoDB Atlas Vector Search.

## What is numCandidates?

numCandidates specifies how many candidate vectors the ANN algorithm should consider before returning the top-k results. It's a key parameter that controls the accuracy vs. speed trade-off.

## How It Works

1. The ANN index identifies numCandidates potential matches
2. These candidates are re-ranked using exact distance calculations
3. The top-k results are returned

Higher numCandidates means more candidates are considered, leading to better accuracy but slower queries.

## MongoDB Guidance

MongoDB recommends setting numCandidates to at least k × 20, where k is the number of results you want. For example:
- k=5 → numCandidates ≥ 100
- k=10 → numCandidates ≥ 200
- k=20 → numCandidates ≥ 400

## Performance Impact

- **Low numCandidates** (e.g., k × 5): Fast but may miss relevant results
- **Medium numCandidates** (e.g., k × 20): Balanced (recommended default)
- **High numCandidates** (e.g., k × 100): Slower but more accurate, approaching ENN quality

## Tuning Tips

Start with k × 20 and adjust based on:
- Query latency requirements
- Accuracy needs
- Collection size
- Index type

Monitor both search quality and query times to find the optimal value for your use case.


