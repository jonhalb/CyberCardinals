# KAIROS reproduction: Team Cyber Cardinals

CIS 3370 Intrusion Detection Systems, Dr. Gonzalo D. Parra. Team: Jonas Halbrook, Emiliano Fears, Aaliyah Moorefield.
Repository: https://github.com/jonhalb/CyberCardinals

## What we tried to do

KAIROS (Cheng et al., IEEE S&P 2024) is an anomaly-based intrusion detector. It learns what normal system activity
looks like from provenance graphs (which process touched which file, socket or process) and flags graphs that do not
fit. On the StreamSpot dataset (600 graphs, 100 of them attacks) the paper reports a perfect result:
TP 100, TN 375, FP 0, FN 0 (Table 4, row "Manzoor et al."). We wrote our own implementation and tried to get that
result again, on recorded data, with the paper's split and the paper's metrics.

## What we got (seed 0)

| | Paper | Our model as the paper describes it (headline) | Our model as the authors' code does it (ablation) | Simple baseline B1 |
|---|---|---|---|---|
| TP | 100 | 60 | 100 | 97 |
| TN | 375 | 372 | 375 | 375 |
| FP | 0 | 3 | 0 | 0 |
| FN | 0 | 40 | 0 | 3 |
| Accuracy | 1.000 | 0.909 | 1.000 | 0.994 |

**Headline: a documented divergence.** Built the way the paper describes it (predict the type of each edge), our
model misses 40 of the 100 attacks. Built the way the authors' published code does it (tell real edges from random
fake ones), the same pipeline gets the paper's 100 / 375 / 0 / 0. So the paper's number is reproduced by the method in
the authors' code, not by the method in the paper's text. A simple edge-type histogram baseline beats our
paper-faithful model.

Over 6 seeds (0 to 4 and 12345) the paper-faithful model gets TP 5 to 88 (mean 55.3), never the 100 reported in the paper. Details: `results/seeds_summary.md`.

## Read in this order

1. [Claim and Result](Claim-and-Result): the paper's exact claim and our numbers next to it.
2. [Data](Data): the StreamSpot dataset, its split and its class balance.
3. [Evaluation Protocol](Evaluation-Protocol): the rules we fixed before any model result existed.
4. [Baselines](Baselines): what a model has to beat (do nothing, edge-type histogram).
5. [Method and Deviations](Method-and-Deviations): how we built it, and every place we differ from the paper or had to guess.
6. [Gap Explanation](Gap-Explanation): each gap from the paper and its ranked reasons.
7. [Runbook](Runbook): how to run everything yourself, from an empty computer.

## Run it

```
git clone https://github.com/jonhalb/CyberCardinals.git ~/CyberCardinals
cd ~/CyberCardinals && bash scripts/setup_env.sh && conda activate kairos
make reproduce
```

Full steps, times and troubleshooting are on the [Runbook](Runbook) page.

(Wiki sources live in `docs/wiki/` in the repository; changes are copied into the GitHub Wiki, which is a separate repository.)
