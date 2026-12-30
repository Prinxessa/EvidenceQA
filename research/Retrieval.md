# Passage retrieval audit

1,000 answerable questions · 743 unique paragraphs · 23 articles

| Metric | Keyword | Hybrid | Change (points) | 95% interval | Gained | Lost |
|---|---:|---:|---:|---:|---:|---:|
| Recall@1 | 77.6% | 79.9% | +2.3 | +0.44 to +4.23 | 49 | 26 |
| Recall@3 | 89.1% | 90.8% | +1.7 | +0.46 to +2.91 | 25 | 8 |

A hit means the annotated paragraph appears within the first k results. Gained and lost count questions that changed from miss to hit or hit to miss. Intervals resample whole articles in pairs 5,000 times with seed 18.

The corpus includes paragraphs from all 2,000 SQuAD 2.0 test items. Only answerable questions have a target source. Paragraphs are supplied directly, without PDF parsing, chunking or reader inference. This exploratory comparison reuses the reader evaluation split. It cannot establish improved answer accuracy or safety.

## Inspect changed cases

- Recovered · Jacksonville,_Florida · How many buildings were razed by the Jacksonville fire? (`5728170d3acd2414000df444`)
- Lost · Immune_system · What are three kinds of phagocytes? (`572908c13f37b31900477fc0`)

Rank zero means absent from the top three. See [per-question ranks](retrieval_ranks.json) and [SQuAD attribution](../THIRD_PARTY.md).
