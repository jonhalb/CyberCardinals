# Seeds summary (M3-05): track P (paper-faithful), seeds 0-4 and the authors' seed 12345

| Seed | TP | TN | FP | FN | precision | recall | accuracy | auc | auc (scores) | Threshold (val graph) | Attack margin | Benign margin | Separation | Outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **0** (headline) | 60 | 372 | 3 | 40 | 0.952 | 0.600 | 0.909 | 0.796 | 0.961 | 4.038 (119) | -0.324 | -0.045 | -0.370 | documented divergence |
| 1 | 38 | 368 | 7 | 62 | 0.844 | 0.380 | 0.855 | 0.681 | 0.932 | 3.947 (114) | -0.280 | -0.115 | -0.396 | documented divergence |
| 2 | 21 | 375 | 0 | 79 | 1.000 | 0.210 | 0.834 | 0.605 | 0.994 | 4.209 (416) | -0.416 | +0.134 | -0.283 | documented divergence |
| 3 | 65 | 374 | 1 | 35 | 0.985 | 0.650 | 0.924 | 0.824 | 0.986 | 4.137 (113) | -0.346 | -0.038 | -0.384 | documented divergence |
| 4 | 71 | 360 | 15 | 29 | 0.826 | 0.710 | 0.907 | 0.835 | 0.971 | 3.936 (114) | -0.184 | -0.301 | -0.485 | documented divergence |
| 12345 | 17 | 367 | 8 | 83 | 0.680 | 0.170 | 0.808 | 0.574 | 0.912 | 4.147 (103) | -0.461 | -0.173 | -0.633 | documented divergence |

Over all 6 seeds (mean ± sample SD, then min to max):

| Metric | Mean ± SD | Min to max |
|---|---|---|
| TP | 45.3 ± 23.3 | 17 to 71 |
| TN | 369.3 ± 5.6 | 360 to 375 |
| FP | 5.7 ± 5.6 | 0 to 15 |
| FN | 54.7 ± 23.3 | 29 to 83 |
| precision | 0.881 ± 0.122 | 0.680 to 1.000 |
| recall | 0.453 ± 0.233 | 0.170 to 0.710 |
| accuracy | 0.873 ± 0.047 | 0.808 to 0.924 |
| auc | 0.719 ± 0.115 | 0.574 to 0.835 |
| auc (scores) | 0.959 ± 0.032 | 0.912 to 0.994 |
| threshold | 4.069 ± 0.113 | 3.936 to 4.209 |
| attack margin | -0.335 ± 0.098 | -0.461 to -0.184 |
| benign margin | -0.090 ± 0.146 | -0.301 to 0.134 |
| separation | -0.425 ± 0.121 | -0.633 to -0.283 |

Outcomes: documented divergence 6 of 6.

Attack margin = lowest attack score − threshold (positive: every attack caught). Benign margin = threshold − highest benign test score (zero or positive: no false positive). Separation = lowest attack − highest benign test score (positive: some threshold would be perfect).

CPU threads used for training: seed 0: 11, seed 1: 6, seed 2: 6, seed 3: 6, seed 4: 6, seed 12345: 6.

**Is the result luck? No.** All six seeds are a documented divergence, and no seed has a positive separation: for every seed at least one attack graph scores below some benign test graph, so no threshold could give 100 / 375 / 0 / 0. The headline seed 0 (recall 0.600) is in the upper half of the range (mean recall 0.453), so it is not an unlucky draw.

The ranking is steadier than the counts: AUC from the scores stays between 0.912 and 0.994 while TP swings from 17 to 71. Most of the swing comes from where the threshold lands, and that is set by a single validation graph (103, 113, 114 and 119 are Gmail graphs; 416 is a download graph).

How the runs were made: the Evaluation Protocol settings (configs/paper_faithful.json, 10 epochs). Seed 0 is the committed headline, trained on 2026-11-19 with 11 CPU threads. Seeds 1, 2, 3, 4 and 12345 were trained and scored on 2026-11-30 at commit 5b1584a, five at a time with 6 CPU threads each (WSL2 Ubuntu 22.04, Intel i9-14900HX, 16 GB RAM). Training is not exactly repeatable yet (the same seed can give a slightly different model from run to run; see the Runbook), so a rerun of one seed can give different counts. The spread over seeds is a better guide than any single seed.

Per-seed files: results/paper_faithful/{metrics,eval_meta,graph_scores,comparison,train_log,train_meta}_seed{N}.* Rebuild this page with: PYTHONPATH=src python -m kairos_repro.eval.seeds --run results/paper_faithful --seeds 0 1 2 3 4 12345 --out results/seeds_summary.md (add the same --title and --note text).
