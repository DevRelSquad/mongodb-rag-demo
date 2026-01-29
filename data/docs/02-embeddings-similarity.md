# Similarity Metrics in Embeddings

Similarity metrics determine how "close" two embeddings are in vector space. The choice of metric affects search quality and system behavior.

## Cosine Similarity

Cosine similarity measures the angle between two vectors, ignoring magnitude. It's ideal for text embeddings where document length shouldn't affect similarity. Values range from -1 (opposite) to 1 (identical).

## Euclidean Distance

Euclidean distance measures straight-line distance between vectors. It's sensitive to vector magnitude, making it less suitable for text embeddings where document length varies.

## Dot Product

Dot product considers both direction and magnitude. It's computationally efficient but requires normalized vectors for meaningful comparisons.

## Choosing a Metric

For text embeddings, cosine similarity is typically preferred because it focuses on semantic direction rather than document size. MongoDB Atlas Vector Search supports cosine, euclidean, and dotProduct similarity metrics.


