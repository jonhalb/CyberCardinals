# Baselines

Two simple detectors, scored on the same split (5 train, 120 validation, 375 benign + 100 attack test graphs) and with
the same threshold rule as the model: threshold = the largest score among the 120 validation graphs, and a graph is
called an attack when its score is strictly above it. Both are deterministic: rerunning `make baselines` on
2026-11-30 gave files identical to the committed ones.

- **B0, do nothing** (`src/kairos_repro/baselines/do_nothing.py`): calls every graph benign. It is the floor any
  detector has to beat.
- **B1, edge-type histogram distance** (`src/kairos_repro/baselines/histogram_distance.py`): a graph's score is the L1
  distance between its edge-type histogram (26 types, normalised to sum to 1) and the mean histogram of the 5 training
  graphs. The only thing it learns is that mean. It knows nothing about time or graph structure.

## Results (test graphs)

| | TP | TN | FP | FN | Precision | Recall | Accuracy | AUC (0/1) | AUC (scores) |
|---|---|---|---|---|---|---|---|---|---|
| Paper (Table 4, Manzoor et al.) | 100 | 375 | 0 | 0 | 1.000 | 1.000 | 1.000 | 1.000 | |
| B0 do nothing | 0 | 375 | 0 | 100 | 0.000 | 0.000 | 0.789 | 0.500 | 0.500 |
| B1 histogram distance | 97 | 375 | 0 | 3 | 1.000 | 0.970 | 0.994 | 0.985 | 1.000 |
| Our model, track P, seed 0 | 60 | 372 | 3 | 40 | 0.952 | 0.600 | 0.909 | 0.796 | 0.961 |

Sources: `results/baselines/do_nothing/comparison_seed0.md`, `results/baselines/histogram_distance/comparison_seed0.md`,
`results/paper_faithful/comparison_seed0.md`.

## What this tells us

- **B0** gets 0.789 accuracy only because 375 of the 475 test graphs are benign. Accuracy alone is a weak measure
  on this split, so we always read it together with recall.
- **B1 almost reproduces the paper's row on its own.** It ranks every attack graph above every benign test graph
  (AUC from scores 1.000). Its 3 misses (graphs 333, 366 and 388) fall just under the threshold, which is
  0.97191, set by validation graph 420 (a download graph). They score 0.97095, 0.97110 and 0.97188; the closest,
  graph 333, is below the threshold by less than 0.0001. The highest benign test score is 0.9160, well below every
  attack, so B1's misses come from where the threshold sits, not from a bad ranking.
- **What the model adds:** on StreamSpot, nothing we can measure yet over B1. With the paper's settings (track P,
  seed 0) our model does worse than B1 on every metric. The authors'-code variant (track V, an ablation) reaches
  100 / 375 / 0 / 0. So a perfect StreamSpot score does not by itself show that the temporal graph model is needed:
  the attack graphs already differ clearly in which edge types they contain. This is part of the gap explanation
  ([Claim and Result](Claim-and-Result), [Gap Explanation](Gap-Explanation)).
