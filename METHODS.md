# Evaluation protocol

## Two studies with different questions

The original 400-question retrieval evaluation measures passage selection plus answering. Its cutoff of 6 was chosen with 120 development questions. The 36 evidence-condition trials and two small challenge sets are diagnostic. They do not count toward the new test size.

Version 1.5 asks how often two readers should answer when handed the annotated paragraph. We verified the SQuAD 2.0 public development JSON against its SHA-256 digest in expand.py. The original 520 IDs are excluded. The original development article set supplies 150 positive and 150 negative questions. Other articles supply 1,000 per class. Random seed 150 and source order determine the selections. No article crosses the new development/test boundary. All 35 articles had appeared somewhere in the earlier study. This is a larger within-dataset comparison and not independent evidence of transfer to new domains. We cannot exclude prior checkpoint exposure to SQuAD.

## Scoring

Each frozen reader uses its own tokenizer and the same paragraph, a 384-token limit, stride 128 and maximum answer length of 30 tokens. The score is the strongest span minus the lowest null score over windows. Cross-window scores are heuristic. No token probabilities are presented as confidence. Each model independently maximizes correct decisions on development over integer cutoffs −25 through 25, breaking ties toward more answers then smaller absolute thresholds. Both selected 2. This is distinct from the retrieval setting. The live reader offers one shared adjustable cutoff and defaults to 6. The conflict, type and event options are outside this paired study.

A correct decision is a normalized reference match on positives or abstention on negatives. Exact matching can penalize acceptable paraphrases. The table separates unsupported answers on negatives from incorrect returned spans on positives. Refusal precision is the fraction of refusals on negatives. Refusal recall is the share of negative cases declined. Token F1 uses the best reference and assigns 1 to correct negative refusals. Under agreement, both tuned readers must return the same nonempty SQuAD-normalized answer. The first reader supplies the displayed span. Agreement is a consistency check, not proof of factual support.

## Statistical and operational limits

We resample test articles with replacement 5,000 times, computing paired differences on the same sampled articles. Percentile intervals hold the models and cutoffs fixed. Two-sided random sign tests flip each article's total paired difference in 10,000 simulations. Reported p-values are exploratory and unadjusted. The balanced sampling design differs from real usage. Point estimates and latency should not be treated as deployment guarantees.

CPU inference uses NumPy and SciPy with frozen safetensors. MiniLM matched 40 of 40 archived reference spans sampled every tenth question, with maximum absolute margin difference below 0.000022. RoBERTa was checked with live examples and multi-window source spans but lacks a separate framework parity run. These results apply to the included implementation. Time includes tokenization, inference and span extraction. It excludes model loading, retrieval and PDF parsing. The two processes partly overlapped on one Mac. Saved peak RSS includes other allocations in each process.

Data files contain predictions, IDs and timing. Recover the exact passages through expand.sample on the pinned dataset. Keep exported live query logs private.

## Observed results

On the 2,000 given-passage questions, tuned RoBERTa made 1,591 correct decisions versus 1,510 for tuned MiniLM. The paired improvement was 4.05 percentage points (95% article bootstrap interval 1.42 to 6.69). Among the 993 answers RoBERTa returned, 734 matched a reference. Of the other 259, 143 were on negative cases and 116 were mismatches on positive cases. Requiring agreement cut negative-case answers to 91 and increased refusals of positives from 150 to 345. This strategy is useful when avoiding unsupported answers is especially important. It was less accurate overall than RoBERTa alone.

Median per-question reader time was 40.98 ms for MiniLM and 94.97 ms for RoBERTa. The live system may process three chunks per model and the timing excludes search and PDF extraction. In particular, these findings do not imply 79.55% accuracy on arbitrary uploaded documents.
