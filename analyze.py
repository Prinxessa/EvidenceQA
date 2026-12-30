"""Rebuild the dashboard, illustrations and paper from saved runs."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root = Path("research")
data = {r["id"]: r for r in json.loads((root / "evaluation.json").read_text())}
runs = [json.loads(l) for l in (root / "runs.jsonl").read_text().splitlines()]
assert len(runs) == len(data) == len({r["id"] for r in runs}) == 520
dev, test = ([r for r in runs if r["split"] == s] for s in ["development", "test"])
assert len(dev) == 120 and len(test) == 400 and sum(r["missing"] for r in test) == 200
assert not {r["title"] for r in dev} & {r["title"] for r in test}


def best(r, k=3):
    return max(
        r["hits"][:k],
        key=lambda h: h["margin"],
        default={"margin": -np.inf, "correct": False, "answer": ""},
    )


def arrays(rows, k=3):
    hits = [best(r, k) for r in rows]
    return (
        np.array([h["margin"] for h in hits]),
        np.array([h["correct"] for h in hits]),
        np.array([r["missing"] for r in rows]),
    )


def metric(a, c, y):
    return np.where(a, c, y)


def tune(rows):
    m, c, y = arrays(rows)
    return max(
        range(-25, 26),
        key=lambda t: (metric(m > t, c, y).sum(), (m > t).sum(), -abs(t)),
    )


t = tune(dev)
m, c, y = arrays(test)
m1, c1, _ = arrays(test, 1)
assert np.isfinite(m).all()
dashboard = [
    dict(
        question=data[r["id"]]["question"],
        reference=" / ".join(dict.fromkeys(data[r["id"]]["answers"])),
        missing=r["missing"],
        **best(r),
    )
    for r in test
]
(root / "dashboard.json").write_text(json.dumps(dashboard))


def summarize(a, correct=c):
    return (
        np.array(
            [
                metric(a, correct, y).mean(),
                a.mean(),
                correct[a].mean() if a.any() else np.nan,
                a[y].mean(),
                (~a[~y]).mean(),
            ]
        )
        * 100
    )


rng = np.random.default_rng(31)
random = np.mean([summarize(rng.permutation(m > t)) for _ in range(1000)], axis=0)
provided = json.loads((root / "provided.json").read_text())
assert set(provided) == {r["id"] for r in test}
oracle = [provided[r["id"]] for r in test]
direct = summarize(
    np.array([p["margin"] > 0 for p in oracle]),
    np.array([p["correct"] for p in oracle]),
)
scores = {
    "Given paragraph, zero": direct,
    "Always decline": summarize(m > np.inf),
    "Always answer": summarize(m > -np.inf),
    "Random matched": random,
    "First passage, zero": summarize(m1 > 0, c1),
    "Best of three, zero": summarize(m > 0),
    "Best of three, tuned": summarize(m > t),
}
table = "\n".join(
    "| "
    + name
    + " | "
    + " | ".join(f"{x:.2f}" if np.isfinite(x) else "-" for x in row)
    + " |"
    for name, row in scores.items()
)
diff = metric(m > t, c, y).astype(int) - c
titles = np.array([r["title"] for r in test])
groups = [diff[titles == s] for s in sorted(set(titles))]
boots = [
    np.concatenate(
        [groups[i] for i in rng.integers(len(groups), size=len(groups))]
    ).mean()
    * 100
    for _ in range(2000)
]
lo, hi = np.percentile(boots, [2.5, 97.5])
recall = [
    sum(
        any(h["doc"] == r["gold"] for h in r["hits"][:k])
        for r in test
        if not r["missing"]
    )
    for k in (1, 3)
]
plt.rcParams.update(
    {"axes.spines.top": False, "axes.spines.right": False, "font.size": 10}
)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
for label, mask, color in [("Positive", ~y, "#12635a"), ("Negative", y, "#c15330")]:
    ax[0].hist(
        m[mask],
        bins=np.linspace(m.min(), m.max(), 26),
        label=label,
        color=color,
        alpha=0.67,
    )
ax[0].axvline(t, color="#222", linestyle="--")
ax[0].set(xlabel="Best span margin", ylabel="Questions", title="A    Evidence scores")
ax[0].legend()
order = np.argsort(-m)
ax[1].plot(
    np.arange(1, 401) / 4,
    100 * (1 - c[order].cumsum() / np.arange(1, 401)),
    color="#12635a",
)
ax[1].scatter(
    (m > t).mean() * 100,
    100 * (1 - c[m > t].mean()),
    color="#c15330",
    label="Development choice",
)
ax[1].set(
    xlabel="Coverage (%)",
    ylabel="Error among answered (%)",
    title="B    Risk versus coverage",
)
ax[1].legend()
fig.savefig(root / "tradeoff.png", dpi=170)
fig, ax = plt.subplots(figsize=(8, 3.4), layout="constrained")
for j, (name, row) in enumerate(scores.items()):
    ax.barh(j, row[0], color="#12635a" if j >= 5 else "#778491")
    ax.text(row[0] + 1, j, f"{row[0]:.1f}% ", va="center")
ax.set(
    yticks=range(len(scores)),
    yticklabels=list(scores),
    xlim=(0, 100),
    xlabel="Correct decisions (%)",
)
fig.savefig(root / "policies.png", dpi=170)
print(table, t, recall, lo, hi)


def examples():
    out = []
    for label, mask in [
        ("Unsupported answer", (m > t) & y),
        ("Missed answer", (m <= t) & ~y),
        ("Correct answer", (m > t) & c),
    ]:
        if not mask.any():
            continue
        i = np.flatnonzero(mask)[0]
        d = dashboard[i]
        out.append(
            f"**{label}.** {d['question']} The strongest candidate was “{d['answer']}” (margin {m[i]:.2f}). Reference: {d['reference'] or 'no answer in the annotated passage'}."
        )
    return "\n\n".join(out)


n = int((m > t).sum())
false = int(((m > t) & y).sum())
right = int(((m > t) & c).sum())
docs = len(set(data[r["id"]]["context"] for r in test))
report = f"""# When Should AI Say “I Don’t Know”?

## Evaluating Abstention in Document Question Answering

Aya Mamchouqi · EvidenceQA · Experimental report

### Abstract

A document assistant can quote a real phrase and still answer the wrong question. This study tests whether an extractive reader should withhold uncertain spans after document retrieval. On 400 balanced evaluation questions, the development-selected rule returned {n} answers. Of these, {right} were exact matches from the annotated passage. The system also declined {200 - false} of 200 negative cases. Compared with always returning the strongest candidate, the change in correct decisions was {diff.mean() * 100:+.2f} percentage points. These results describe a controlled passage benchmark. They do not estimate performance on arbitrary PDF collections.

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

Each split has a separate index of unique annotated paragraphs. The evaluation index contains {docs} paragraphs. Here paragraphs remain intact to preserve source IDs, so this experiment isolates retrieval and reader decisions from PDF parsing and page segmentation. Each positive answer must match an accepted normalized string under the official evaluator and originate in the annotated paragraph. A negative case earns credit only for refusal. A different paragraph might contain an acceptable answer. Without corpus-wide relabeling, negative-case responses measure disagreement with the original annotation.

The main rule maximizes development decision accuracy over integer thresholds from -25 to 25, preferring greater coverage and then smaller absolute thresholds. The selected value was **{t}**. The fixed-zero top-one and top-three policies isolate the effect of candidate count. The matched control randomly permits {n} answers over the same candidate set, averaged over 1,000 permutations (seed 31). We also compare unconditional answers and refusals.

## 4. Results

All table entries are percentages. Accuracy counts correct spans plus correct refusals over all questions. Coverage is the fraction answered. Precision here means correct spans among returned answers. Negative is the fraction of negative cases answered. Miss is the fraction of positives declined.

| Policy | Accuracy | Coverage | Precision | Negative | Miss |
|:---|---:|---:|---:|---:|---:|
{table}

![Figure 1. Correct decisions across seven settings.](research/policies.png)

The given-paragraph row reuses the earlier MiniLM predictions on the same IDs (PyTorch 2.15.0, Transformers 5.22.1). The new run used PyTorch 2.16.0 and Transformers 5.27.1 on CPU. With no search required, accuracy was {direct[0]:.2f}%. The difference from top-three retrieval at zero is {direct[0] - scores["Best of three, zero"][0]:+.2f} points. This comparison includes the effect of competing passages and possible library-version differences.

Figure 1 shows a {scores["Best of three, tuned"][0] - random[0]:+.2f} point difference between the selected policy and random refusal at identical coverage. The paired difference against always answering has a 95% percentile interval of [{lo:.2f}, {hi:.2f}] percentage points. We resampled the {len(groups)} evaluation article groups with replacement 2,000 times and kept the threshold fixed. This interval reflects article sampling variation only.

The annotated paragraph appeared first for {recall[0]}/200 positives and within three candidates for {recall[1]}/200. The remaining {200 - recall[1]} positives could not satisfy the source requirement even with a perfect reader. Increasing the candidate count from one to three at threshold zero changed decision accuracy by {scores["Best of three, zero"][0] - scores["First passage, zero"][0]:+.2f} points.

![Figure 2. Score distributions and cumulative risk as candidates are accepted in descending margin order.](research/tradeoff.png)

Figure 2A shows where positive and negative scores overlap. The dashed line marks the selected threshold. In Figure 2B the highlighted operating point has {100 * n / 400:.2f}% coverage and {100 * (1 - right / n):.2f}% error among returned answers. The left edge represents very few questions and is sensitive to single errors.

## 5. Error analysis

{examples()}

The earlier 14-question pilot produced 11 strict matches, including five correct refusals. It counted “by email” against “email” as a mismatch. This illustrates why string-based evaluation needs qualitative review. These pilot questions are excluded from the main study.

## 6. Limitations and conclusion

The selected rule returned {n - right} incorrect answers, including {false} responses to negative cases, and refused {int(((m <= t) & ~y).sum())} positives. The threshold changes which errors the user sees. It cannot recover text absent from the retrieved set. A practical follow-up should independently label all relevant passages, include scanned and multi-page documents, and compare retrieval methods on fresh articles. The browser slider is exploratory. Choosing a new threshold on those same examples would require a fresh evaluation.

AI assistance was used for implementation, analysis and writing. The repository includes predictions and reproduction scripts.

## References

1. Rajpurkar, Jia and Liang (2018). [Know What You Don't Know: Unanswerable Questions for SQuAD](https://aclanthology.org/P18-2124/).
2. Wang et al. (2020). [MiniLM: Deep Self-Attention Distillation for Task-Agnostic Compression of Pre-Trained Transformers](https://arxiv.org/abs/2002.10957).
3. deepset. [MiniLM uncased SQuAD 2 checkpoint](https://huggingface.co/deepset/minilm-uncased-squad2). Revision 934656cdda79824eabf503ed56e15c01ddbdbe3f.
4. Kamath, Jia and Liang (2020). [Selective Question Answering under Domain Shift](https://aclanthology.org/2020.acl-main.503/).
"""
Path("REPORT.md").write_text(report)
