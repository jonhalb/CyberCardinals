| Metric | Paper (KAIROS (IEEE S&P 2024), Table 4, row 'Manzoor et al.') | Paper-faithful (ours) | Difference |
|---|---|---|---|
| TP | 100 | 5 | -95 |
| TN | 375 | 373 | -2 |
| FP | 0 | 2 | +2 |
| FN | 0 | 95 | +95 |
| precision | 1.000 | 0.714 | -0.286 |
| recall | 1.000 | 0.050 | -0.950 |
| accuracy | 1.000 | 0.796 | -0.204 |
| auc | 1.000 | 0.522 | -0.478 |

AUC above is from the 0/1 predictions, so it depends on the threshold. AUC from the continuous graph scores (threshold-free): 0.896.
