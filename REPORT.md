# When Should AI Say “I Don’t Know”?

## Evaluating Abstention in Document Question Answering

Aya Mamchouqi · EvidenceQA · Experimental report

### Abstract

A document assistant can quote a real phrase and still answer the wrong question. This study tests whether an extractive reader should withhold uncertain spans after document retrieval. On 400 balanced evaluation questions, the development-selected rule returned 188 answers. Of these, 128 were exact matches from the annotated passage. The system also declined 168 of 200 negative cases. Compared with always returning the strongest candidate, the change in correct decisions was +37.25 percentage points. These results describe a controlled passage benchmark. They do not estimate performance on arbitrary PDF collections.

**Keywords** — selective prediction, abstention, document retrieval, question answering

## 1. Motivation and research question

When asked where interviews will take place, an assistant that quotes “April” has located relevant text but supplied a time instead of a place. This occurred in our fictional admissions pilot. A highlighted source helps a person audit the response. A decision rule can also prevent some errors before display.

**Research question.** After retrieving passages, how does a threshold on the best answer margin change unsupported responses, correct decisions and coverage compared with always returning a candidate?

A useful rule should outperform random refusal at the same coverage. Always declining is an important control because the sample has equal numbers of positive and negative cases. The evaluation treats a correct answer and a correct refusal as equally valuable. Other applications may assign different costs.

## 2. System and decision rule

The local application accepts selectable-text PDFs and UTF-8 text. It normalizes whitespace and divides each page into 180-word windows with a 140-word step. TF-IDF vectors use English stop-word removal, sublinear term frequency and L2 normalization. The dot product gives cosine similarity. Up to three passages with positive similarity enter the reader. With no lexical match the application declines immediately.

For each passage, frozen MiniLM scores start and end tokens. The reader searches valid spans up to 30 tokens, using a 384-token input and 128-token stride for long passages. It subtracts the minimum null score at the classification token from the best span score across windows. The highest passage margin wins. The application answers only when this margin strictly exceeds the threshold. Margins are uncalibrated scores. Searching more passages can introduce a confident distractor.

## 3. Experimental design

We used the public SQuAD 2.0 development release [1]. A seeded shuffle (42) assigned 12 articles to the development pool and the remainder to the evaluation pool. Independent shuffles within each label supplied 60 examples per class for tuning and 200 per class for evaluation. There is no article overlap. These are local partitions of public data, and prior reader experiments used these questions. The evaluation is exploratory.

Each split has a separate index of unique annotated paragraphs. The evaluation index contains 315 paragraphs. Here paragraphs remain intact to preserve source IDs, so this experiment isolates retrieval and reader decisions from PDF parsing and page segmentation. Each positive answer must match an accepted normalized string under the official evaluator and originate in the annotated paragraph. A negative case earns credit only for refusal. A different paragraph might contain an acceptable answer. Without corpus-wide relabeling, negative-case responses measure disagreement with the original annotation.

The main rule maximizes development decision accuracy over integer thresholds from -25 to 25, preferring greater coverage and then smaller absolute thresholds. The selected value was **6**. The fixed-zero top-one and top-three policies isolate the effect of candidate count. The matched control randomly permits 188 answers over the same candidate set, averaged over 1,000 permutations (seed 31). We also compare unconditional answers and refusals.

## 4. Results

All table entries are percentages. Accuracy counts correct spans plus correct refusals over all questions. Coverage is the fraction answered. Precision here means correct spans among returned answers. Negative is the fraction of negative cases answered. Miss is the fraction of positives declined.

| Policy | Accuracy | Coverage | Precision | Negative | Miss |
|:---|---:|---:|---:|---:|---:|
| Given paragraph, zero | 75.25 | 60.00 | 63.75 | 26.00 | 6.00 |
| Always decline | 50.00 | 0.00 | - | 0.00 | 100.00 |
| Always answer | 36.75 | 100.00 | 36.75 | 100.00 | 0.00 |
| Random matched | 43.73 | 47.00 | 36.70 | 47.04 | 53.04 |
| First passage, zero | 72.00 | 55.50 | 60.81 | 23.50 | 12.50 |
| Best of three, zero | 68.25 | 64.75 | 55.60 | 35.50 | 6.00 |
| Best of three, tuned | 74.00 | 47.00 | 68.09 | 16.00 | 22.00 |

![Figure 1. Correct decisions across seven settings.](research/policies.png)

The given-paragraph row reuses the earlier MiniLM predictions on the same IDs (PyTorch 2.15.0, Transformers 5.22.1). The new run used PyTorch 2.16.0 and Transformers 5.27.1 on CPU. With no search required, accuracy was 75.25%. The difference from top-three retrieval at zero is +7.00 points. This comparison includes the effect of competing passages and possible library-version differences.

Figure 1 shows a +30.27 point difference between the selected policy and random refusal at identical coverage. The paired difference against always answering has a 95% percentile interval of [31.53, 43.10] percentage points. We resampled the 23 evaluation article groups with replacement 2,000 times and kept the threshold fixed. This interval reflects article sampling variation only.

The annotated paragraph appeared first for 171/200 positives and within three candidates for 188/200. The remaining 12 positives could not satisfy the source requirement even with a perfect reader. Increasing the candidate count from one to three at threshold zero changed decision accuracy by -3.75 points.

![Figure 2. Score distributions and cumulative risk as candidates are accepted in descending margin order.](research/tradeoff.png)

Figure 2A shows where positive and negative scores overlap. The dashed line marks the selected threshold. In Figure 2B the highlighted operating point has 47.00% coverage and 31.91% error among returned answers. The left edge represents very few questions and is sensitive to single errors.

## 5. Error analysis

**Unsupported answer.** In what other way can disobedience be applied to international organizations and governments? The strongest candidate was “breaches of law” (margin 12.88). Reference: no answer in the annotated passage.

**Missed answer.** What magnetic character do triplet O2 have? The strongest candidate was “oxygen” (margin 5.55). Reference: paramagnetic.

**Correct answer.** When did Setanta Sports say it would launch as a subscription service? The strongest candidate was “March” (margin 14.16). Reference: March / in March.

The earlier 14-question pilot produced 11 strict matches, including five correct refusals. It counted “by email” against “email” as a mismatch. This illustrates why string-based evaluation needs qualitative review. These pilot questions are excluded from the main study.

## 6. Limitations and conclusion

The selected rule returned 60 incorrect answers, including 32 responses to negative cases, and refused 44 positives. The threshold changes which errors the user sees. It cannot recover text absent from the retrieved set. A practical follow-up should independently label all relevant passages, include scanned and multi-page documents, and compare retrieval methods on fresh articles. The browser slider is exploratory. Choosing a new threshold on those same examples would require a fresh evaluation.

AI assistance was used for implementation, analysis and writing. The repository includes predictions and reproduction scripts.

## References

1. Rajpurkar, Jia and Liang (2018). [Know What You Don't Know: Unanswerable Questions for SQuAD](https://aclanthology.org/P18-2124/).
2. Wang et al. (2020). [MiniLM: Deep Self-Attention Distillation for Task-Agnostic Compression of Pre-Trained Transformers](https://arxiv.org/abs/2002.10957).
3. deepset. [MiniLM uncased SQuAD 2 checkpoint](https://huggingface.co/deepset/minilm-uncased-squad2). Revision 934656cdda79824eabf503ed56e15c01ddbdbe3f.
4. Kamath, Jia and Liang (2020). [Selective Question Answering under Domain Shift](https://aclanthology.org/2020.acl-main.503/).
