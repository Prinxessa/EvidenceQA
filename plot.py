import json

import matplotlib.pyplot as plt

m = json.load(open("pilot.json"))["metrics"]
fig, ax = plt.subplots(figsize=(8, 4.5))
for i, (key, label) in enumerate(
    zip(
        ["retrieved", "provided", "abstain", "random_mean", "forced"],
        [
            "Search + MiniLM",
            "Given passage",
            "Always decline",
            "Random (mean)",
            "Always answer",
        ],
    )
):
    n, c, f = m[key]
    ax.barh(i, c, color="#12635a", height=0.59)
    ax.text(c + 0.18, i, f"{c:.2f}".rstrip("0").rstrip("."), va="center")
    ax.text(-0.3, i, label, ha="right", va="center")
ax.set(
    xlim=(-5, 14),
    ylim=(4.6, -0.7),
    yticks=[],
    xticks=[0, 7, 14],
    xlabel="Correct decisions out of 14, including correct refusals",
)
ax.set_title("Fictional university guides  /  Strict match pilot", loc="left", pad=14)
for s in ax.spines.values():
    s.set_visible(False)
plt.tight_layout()
plt.savefig("pilot.png", dpi=180)
