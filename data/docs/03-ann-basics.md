# Approximate Nearest Neighbor (ANN) Search

Approximate Nearest Neighbor search is a technique for finding similar vectors in large-scale datasets efficiently. Unlike exact search, ANN trades some accuracy for significant speed improvements.

## Why ANN?

Exact nearest neighbor search requires comparing the query vector against every vector in the collection, which becomes prohibitively slow as datasets grow. ANN algorithms use indexing structures to narrow the search space.

## Common ANN Algorithms

Popular ANN algorithms include:
- **HNSW (Hierarchical Navigable Small World)**: Graph-based approach used by many vector databases
- **IVF (Inverted File Index)**: Clustering-based partitioning
- **LSH (Locality-Sensitive Hashing)**: Hash-based approximation

## Trade-offs

ANN search balances three factors:
1. **Speed**: How quickly results are returned
2. **Accuracy**: How close results are to the true nearest neighbors
3. **Memory**: Storage requirements for index structures

The numCandidates parameter in MongoDB Atlas Vector Search controls this trade-off.


