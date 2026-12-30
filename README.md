# EvidenceQA

[![Linux and macOS tests](https://github.com/Prinxessa/EvidenceQA/actions/workflows/test.yml/badge.svg)](https://github.com/Prinxessa/EvidenceQA/actions/workflows/test.yml)

**When Should AI Say “I Don’t Know”? Evaluating Abstention in Document Question Answering**

Search English PDFs and text files, compare two local readers, and inspect the source of an answer or a refusal. Results report how many useful answers a stricter policy gives up.

**[Open the live demo](https://prinxessa.github.io/EvidenceQA/)** · [Inspect individual decisions](https://prinxessa.github.io/EvidenceQA/comparison.html#explore)

Switch between sufficient, incomplete and missing evidence on the homepage. On the comparison chart, hover to preview a cutoff or tap to apply it. Keyboard users can adjust the margin slider with the arrow keys. The theme follows your device until you choose light or dark mode.

**Offline replay** · [Download the project ZIP](https://github.com/Prinxessa/EvidenceQA/archive/refs/heads/main.zip), extract it and open `docs/index.html`. Switch between complete, incomplete and missing evidence, then adjust the threshold on saved predictions. No Python installation required.

<details>
<summary>Preview an answer with a highlighted source (earlier MiniLM interface)</summary>

![The housing deposit answer with its supporting passage](research/demo.png)

</details>

## What happens when both models have to agree?

On 2,000 held-out SQuAD 2.0 questions with the annotated passage supplied, requiring agreement prevented 52 answers on unanswerable questions compared with tuned RoBERTa. It also refused 195 additional answerable questions.

| Policy | Correct decisions | Questions answered | Correct among answers |
| --- | ---: | ---: | ---: |
| MiniLM, tuned | 75.50% | 56.45% | 66.70% |
| RoBERTa, tuned | 79.55% | 49.65% | 73.92% |
| Both tuned, matching answers | 75.80% | 37.30% | 81.37% |

Correct decisions include exact answers and appropriate refusals. The readers used 300 separate development questions for threshold selection. The [full results](research/expanded/metrics.csv) measure reading with a supplied passage. Searching uploaded files adds retrieval errors.

## Start here

Open [Comparison.html](Comparison.html) locally for the new 2,000-question study, including paired statistics, threshold curves and CSV export. No installation is needed for the saved comparison. The [retrieval overview](EvidenceQA_Overview.html) and [evidence replay](EvidenceLab.html) cover the earlier work.

For live questions, use a new environment with Python 3.12 or 3.13. From this directory run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open [EvidenceQA](http://127.0.0.1:8767). Use Control+C to stop. On the development Mac, ./Start.command also supports the previous virtual environment and local models stored outside Git. The first request for each model on a new machine needs access to Hugging Face. For offline use set QA_MODEL and QA_ROBERTA to directories containing the corresponding pinned checkpoint and tokenizer files. Supply only trusted files. The local Flask server is for personal use.

## Does hybrid retrieval help?

On 1,000 answerable SQuAD questions, hybrid search ranked the annotated paragraph first 79.9% of the time versus 77.6% for TF-IDF. Within three results it recovered 25 sources and lost eight, raising recall from 89.1% to 90.8%. This measures passage selection only. Keyword search remains the default pending end-to-end evaluation.

[Inspect recovered and lost questions](https://prinxessa.github.io/EvidenceQA/comparison.html#retrieval) · [Paired intervals and limitations](research/Retrieval.md)

Run `python search_report.py --check` offline to validate the saved results. To rerun both retrieval methods with MiniLM installed, use `python evaluate_search.py /path/to/dev-v2.0.json` with the [official SQuAD validation file](https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json), then `python search_report.py`, `python build15.py` and `python build_demo.py`. Review any changed ranks before updating the published numbers.

## Experimental search and verification

Keyword search remains the default. Turn on **Experimental hybrid search** to combine TF-IDF (65%) with cosine similarity between averages of centered MiniLM token vectors (35%). Passages without shared keywords need a vector score of at least 0.32. This heuristic uses static token embeddings and can retrieve unrelated passages. It loads MiniLM even in RoBERTa mode.

Try a text file containing “The doctor is in Boston.” Ask “Where is the physician?” and compare the retrieved passages. Run `python test_search.py` for two paraphrases, an unrelated query and verification checks. These are development cases. The archived numbers above do not measure the new retrieval mode.

With agreement enabled, both candidates must independently pass the selected checks. The optional event rule recognizes publication of scores as a possible match for a results question. Different events can still share the same wording.

## Try three checks

1. Ask “What is the housing deposit?” with the bundled examples and both readers. Inspect the returned phrase and page.
2. Upload two text files stating different housing deposits. With conflict checking enabled, two competing high-scoring values in separate files should trigger review. This is a heuristic on the top three matching chunks. It cannot establish a contradiction or identify which file is authoritative.
3. Ask when acceptance letters will arrive. Compare results with the event option off and on. An event cue is only a lexical check. It can reject synonyms. The app does not perform natural-language entailment.

## Reproduce and audit

- Run `python stats15.py` and `python build15.py` to regenerate the paired results from stored predictions. The latter rebuilds Comparison.html.
- Run `python reproduce15.py` to fetch SQuAD 2.0 and the two models. It resumes saved rows. For a full new inference run, use a fresh copy and move the two research/expanded/*.jsonl files aside before starting. Checkpoint identity is pinned for automatic downloads. Never mix runs from different local weights.
- Run `python test_study.py`, `python verify_benchmark.py`, `python check.py` and `python test_reliability.py`. The last two need model access. Run `python browser_test.py` after installing Playwright and Chromium. The old reader.py requires optional PyTorch and Transformers for reference only.
- See [methods and limitations](METHODS.md) for the evaluation protocol. [Attribution](THIRD_PARTY.md) includes the dataset terms. AI assistance was used for development, evaluation and writing.

## Earlier retrieval benchmark

On 400 balanced SQuAD 2.0 questions, raising the threshold from 0 to 6 reduced answers on negative examples from 71 to 32. It also increased refusals on positives from 12 to 44. Correct decisions rose from 273 to 296. The extra event rule lost one correct decision, so it remains optional. These negative labels refer to the annotated passage.

![Score distributions and error versus coverage](research/tradeoff.png)

## Verify results

Run these from the project root. Use a second terminal for the live checks.

| Command | What it checks |
|---|---|
| `python3 test_study.py` | Stored trials and decision rules, offline |
| `python3 verify_benchmark.py` | Type and event checks on 400 archived predictions, offline |
| `python3 check.py` | Local model and upload tests with installed dependencies |
| `python3 challenge.py` then `python3 verify_live.py` | Refresh live diagnostic CSV files with the server running |
| `python3 study.py` then `python3 compare.py` | Rebuild 36 trials and the four-policy replay |
| `python3 analyze.py` | Regenerate baseline report source, dashboard data and plots |

The overview is a fixed snapshot. For a fresh benchmark run, move research/runs.jsonl aside and run `python3 benchmark.py` before analysis. The original model weights are excluded. AI assisted with implementation, testing, analysis and writing.

## Data provenance

The original 520-example English sample is in research/evaluation.json. The 400 entries in research/provided.json are archived given-passage predictions for the same test IDs. The new multi-passage output is research/runs.jsonl. Do not pool the pilot with this study. For each split the benchmark builds a separate paragraph index. The scorer requires an exact answer and correct source on positives. Negative labels refer to the annotated paragraph only.

## Static demo

The question explorer pairs saved candidates with the original SQuAD references. Rebuild its labels with `python extract_questions.py /path/to/dev-v2.0.json`, then run `python build15.py`. Run `python build_demo.py` after changing the replay pages. Serve only `docs/` for a static demo, for example with `python -m http.server 8080 --bind 127.0.0.1 --directory docs`. Open http://127.0.0.1:8080/. Keep the live Flask app local.

## GitHub setup

This project includes a GitHub Actions workflow for macOS and Linux. A successful local test does not indicate that remote jobs have run. GitHub Pages can display static files but cannot run this local Python model server. Run the app locally and use GitHub for source control and reproducible checks.

## Five-question live comparison

With the server on port 8767, run `python3 compare_live.py` in another tab. It refreshes research/live_modes.csv with 20 requests on the bundled examples. The fourth mode uses both readers and both language checks. All modes use margin 6 and competing-file checks. These familiar prompts demonstrate behavior and are excluded from benchmark scores.
