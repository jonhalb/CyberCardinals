"""Story M3-08: score figure with the threshold line, one panel per run.

    python -m kairos_repro.eval.figure --seed 0 --out results/figures/scores_seed0.png

For each run, every test graph is one dot at its score (x axis), on a row for its group: benign graphs from
GMail (the benign scenario that looks most like an attack), all other benign graphs, and attack graphs.
The dashed line is the threshold (maximum validation score). Dots right of the line are flagged as attacks.
Reads <run>/graph_scores_seed{N}.csv and <run>/eval_meta_seed{N}.json.
"""
import argparse
import json
import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from kairos_repro.eval.compare import metrics_from_rows  # noqa: E402
from kairos_repro.eval.scores_io import read_scores  # noqa: E402

RUNS = [
    (Path("results/paper_faithful"), "Version A: method in the paper (headline)"),
    (Path("results/authors_variant"), "Version B: method in the authors' code (ablation)"),
]
GROUPS = [  # (row label, colour, test for a score row)
    ("attack (300-399)", "#c0392b", lambda r: r["label"] == 1),
    ("benign GMail (100-199)", "#e69f00", lambda r: r["label"] == 0 and 100 <= r["graph_id"] <= 199),
    ("benign, other scenarios", "#4c72b0", lambda r: r["label"] == 0 and not 100 <= r["graph_id"] <= 199),
]


def panel(ax, run: Path, title: str, seed: int) -> None:
    rows = [r for r in read_scores(run / ("graph_scores_seed%d.csv" % seed)) if r["split"].startswith("test")]
    thr = json.loads((run / ("eval_meta_seed%d.json" % seed)).read_text())["threshold"]
    m = metrics_from_rows(rows)
    jitter = random.Random(seed)
    for i, (label, colour, keep) in enumerate(GROUPS):
        xs = [r["score"] for r in rows if keep(r)]
        ys = [i + jitter.uniform(-0.28, 0.28) for _ in xs]
        ax.scatter(xs, ys, s=10, alpha=0.55, color=colour, edgecolors="none")
    ax.axvline(thr, color="black", linestyle="--", linewidth=1.2)
    ax.text(thr, len(GROUPS) - 0.45, " threshold %.3f" % thr, fontsize=8, va="bottom")
    ax.set_yticks(range(len(GROUPS)))
    ax.set_yticklabels([g[0] for g in GROUPS], fontsize=9)
    ax.set_ylim(-0.6, len(GROUPS) - 0.1)
    ax.set_xlabel("graph anomaly score (higher = more unusual)", fontsize=9)
    ax.set_title("%s\nTP %d  TN %d  FP %d  FN %d   (paper: 100 / 375 / 0 / 0)"
                 % (title, m["TP"], m["TN"], m["FP"], m["FN"]), fontsize=10, loc="left")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(axis="x", alpha=0.25)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path, default=Path("results/figures/scores_seed0.png"))
    a = ap.parse_args()
    fig, axes = plt.subplots(len(RUNS), 1, figsize=(9, 3.2 * len(RUNS)))
    for ax, (run, title) in zip(axes, RUNS):
        panel(ax, run, title, a.seed)
    fig.suptitle("StreamSpot test graphs (375 benign, 100 attack), seed %d: each dot is one graph" % a.seed,
                 fontsize=11, x=0.01, ha="left")
    fig.tight_layout()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=150)
    print("saved", a.out)


if __name__ == "__main__":
    main()
