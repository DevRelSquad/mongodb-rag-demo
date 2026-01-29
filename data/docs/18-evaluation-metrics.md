# Evaluating RAG System Performance

Measuring RAG system quality requires both retrieval and generation metrics.

## Retrieval Metrics

### Precision@K

Fraction of retrieved documents that are relevant:
- Precision@5: Are all 5 results relevant?
- Higher is better (1.0 = all relevant)

### Recall@K

Fraction of relevant documents that were retrieved:
- If 10 relevant docs exist and you retrieve 5, recall = 0.5
- Higher is better, but conflicts with precision

### Mean Reciprocal Rank (MRR)

Average of reciprocal ranks of first relevant result:
- If first relevant result is at position 3, MRR = 1/3
- Higher is better (1.0 = always first)

### Normalized Discounted Cumulative Gain (NDCG)

Measures ranking quality considering position:
- Top positions weighted more heavily
- Accounts for graded relevance (not just binary)

## Generation Metrics

### Answer Relevance

Does the answer address the question?
- Human evaluation (gold standard)
- LLM-as-judge (automated, cheaper)

### Answer Faithfulness

Is the answer grounded in retrieved context?
- Check for hallucinations
- Verify claims against sources

### Answer Completeness

Does the answer fully address the question?
- Partial vs. complete answers
- Missing information detection

## End-to-End Metrics

### User Satisfaction

- Click-through rates
- Time to answer
- User ratings/feedback
- Task completion rates

### System Metrics

- Query latency (p50, p95, p99)
- Throughput (queries/second)
- Error rates
- Cost per query

## Evaluation Datasets

Use standard benchmarks:
- **BEIR**: Information retrieval benchmark
- **MTEB**: Massive Text Embedding Benchmark
- **RAG-specific**: Custom datasets for your domain

## Continuous Evaluation

- Set up automated evaluation pipelines
- Track metrics over time
- A/B test improvements
- Monitor for degradation

## Best Practices

1. **Define success criteria**: What metrics matter for your use case?
2. **Baseline first**: Measure current performance
3. **Iterate**: Test improvements systematically
4. **Human evaluation**: Supplement automated metrics
5. **Domain-specific**: Create evaluation sets for your domain


