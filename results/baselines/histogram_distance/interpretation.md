# B1 histogram distance: interpretation (M2-07)

Same split and same threshold rule as the model (threshold = largest of the 120 validation scores, attack if strictly above).

- Test result: TP 97, TN 375, FP 0, FN 3; precision 1.000, recall 0.970, accuracy 0.994, AUC from scores 1.000.
- It ranks every attack above every benign test graph. The 3 misses (graphs 333, 366, 388) sit just under the threshold
  0.97191 (set by validation graph 420, a download graph); graph 333 misses it by less than 0.0001.
- Our model (track P, seed 0: 60 / 372 / 3 / 40, AUC from scores 0.961) does worse than B1 on every metric. On StreamSpot,
  the edge-type mix alone nearly separates attack from benign, so a perfect score does not by itself show the
  temporal graph model is needed.

Rerunning `make baselines` on 2026-11-30 gave files identical to the committed ones. Full write-up: `docs/wiki/Baselines.md`.
