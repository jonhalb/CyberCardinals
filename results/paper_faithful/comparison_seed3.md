| Metric | Paper (KAIROS (IEEE S&P 2024), Table 4, row 'Manzoor et al.') | Paper-faithful (ours) | Difference |
|---|---|---|---|
| TP | 100 | 65 | -35 |
| TN | 375 | 374 | -1 |
| FP | 0 | 1 | +1 |
| FN | 0 | 35 | +35 |
| precision | 1.000 | 0.985 | -0.015 |
| recall | 1.000 | 0.650 | -0.350 |
| accuracy | 1.000 | 0.924 | -0.076 |
| auc | 1.000 | 0.824 | -0.176 |

AUC above is from the 0/1 predictions, so it depends on the threshold. AUC from the continuous graph scores (threshold-free): 0.986.
