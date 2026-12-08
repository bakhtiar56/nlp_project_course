# Team Beta - study notes: evaluation metrics

- Precision@k: fraction of the top-k results that are relevant.
- Recall@k: fraction of all relevant documents found in the top k.
- MRR: mean of 1/rank of the first relevant result over all queries.
- nDCG discounts gains logarithmically by rank and normalizes by the ideal ranking.
Remember: report metrics on a held-out query set.
