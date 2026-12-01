"""M2-08: metrics and compare checked against confusion matrices worked out by hand, and the multi-seed aggregation.

Every expected number below was computed on paper first; the comments show the working."""
import json
import math

import pytest

from kairos_repro import common as c
from kairos_repro.eval import compare, metrics, seeds


def labels_from_counts(tp, tn, fp, fn):
    """Build y_true / y_pred lists that have exactly this confusion matrix."""
    y_true = [1] * tp + [1] * fn + [0] * fp + [0] * tn
    y_pred = [1] * tp + [0] * fn + [1] * fp + [0] * tn
    return y_true, y_pred


def test_small_matrix_by_hand():
    # truth   1 1 1 0 0 0 0 0
    # pred    1 1 0 1 0 0 0 0   ->  TP 2, FN 1, FP 1, TN 4
    m = metrics.summarize([1, 1, 1, 0, 0, 0, 0, 0], [1, 1, 0, 1, 0, 0, 0, 0])
    assert (m["TP"], m["TN"], m["FP"], m["FN"]) == (2, 4, 1, 1)
    assert m["precision"] == pytest.approx(2 / 3)       # 2 / (2 + 1)
    assert m["recall"] == pytest.approx(2 / 3)          # 2 / (2 + 1)
    assert m["accuracy"] == pytest.approx(6 / 8)        # (2 + 4) / 8
    assert m["f1"] == pytest.approx(2 / 3)              # 2pr / (p + r) with p = r
    # AUC from 0/1 predictions = (TPR + TNR) / 2 = (2/3 + 4/5) / 2 = 11/15.
    # Pair count check: 3 attacks x 5 benign = 15 pairs; ties count 1/2 -> 11 of 15.
    assert m["auc"] == pytest.approx(11 / 15)


@pytest.mark.parametrize("tp,tn,fp,fn,precision,recall,accuracy", [
    (100, 375, 0, 0, 1.0, 1.0, 1.0),                    # the paper's Table 4 row
    (60, 372, 3, 40, 60 / 63, 0.6, 432 / 475),          # our track P, seed 0
    (97, 375, 0, 3, 1.0, 0.97, 472 / 475),              # baseline B1
    (0, 375, 0, 100, 0.0, 0.0, 375 / 475),              # baseline B0: precision 0/0 is reported as 0
])
def test_real_rows_by_hand(tp, tn, fp, fn, precision, recall, accuracy):
    m = metrics.summarize(*labels_from_counts(tp, tn, fp, fn))
    assert (m["TP"], m["TN"], m["FP"], m["FN"]) == (tp, tn, fp, fn)
    assert m["precision"] == pytest.approx(precision)
    assert m["recall"] == pytest.approx(recall)
    assert m["accuracy"] == pytest.approx(accuracy)
    # 0/1 AUC = (TP/(TP+FN) + TN/(TN+FP)) / 2
    assert m["auc"] == pytest.approx((tp / (tp + fn) + tn / (tn + fp)) / 2)


def test_seed0_auc_matches_committed_number():
    # (0.6 + 372/375) / 2 = (0.6 + 0.992) / 2 = 0.796, the value in results/paper_faithful/metrics_seed0.json
    m = metrics.summarize(*labels_from_counts(60, 372, 3, 40))
    assert m["auc"] == pytest.approx(0.796)


def test_score_auc_by_hand():
    # attacks score 0.4 and 0.8, benign 0.5 and 0.1. Pairs (attack > benign?):
    # 0.4>0.5 no, 0.4>0.1 yes, 0.8>0.5 yes, 0.8>0.1 yes -> 3 of 4
    assert metrics.auc_from_scores([0, 1, 0, 1], [0.5, 0.4, 0.1, 0.8]) == pytest.approx(0.75)
    # one tie (0.5 vs 0.5) counts 1/2: 0.5=0.5 half, 0.5>0.1 yes, 0.8>0.5 yes, 0.8>0.1 yes -> 3.5 of 4
    assert metrics.auc_from_scores([0, 1, 0, 1], [0.5, 0.5, 0.1, 0.8]) == pytest.approx(0.875)
    assert math.isnan(metrics.auc_from_scores([0, 0], [0.1, 0.2]))   # no attacks: undefined


def test_compare_uses_test_rows_only_and_differences_by_hand():
    rows = [{"graph_id": 1, "split": "val", "label": 0, "score": 9.0, "pred": 1}]   # must be ignored
    y_true, y_pred = labels_from_counts(60, 372, 3, 40)
    rows += [{"graph_id": i, "split": "test_attack" if t else "test_benign", "label": t, "score": float(p), "pred": p}
             for i, (t, p) in enumerate(zip(y_true, y_pred), start=10)]
    m = compare.metrics_from_rows(rows)
    assert (m["TP"], m["TN"], m["FP"], m["FN"]) == (60, 372, 3, 40)
    diff = {k: d for k, _, _, d in compare.comparison_rows(c.PAPER_TABLE4, m)}
    assert (diff["TP"], diff["TN"], diff["FP"], diff["FN"]) == (-40, -3, 3, 40)
    assert diff["recall"] == pytest.approx(-0.4)
    md = compare.to_markdown(compare.comparison_rows(c.PAPER_TABLE4, m), "x")
    assert "| TP | 100 | 60 | -40 |" in md and "| FP | 0 | 3 | +3 |" in md
    with pytest.raises(ValueError):
        compare.metrics_from_rows(rows[:1])


def test_aggregate_by_hand():
    a = seeds.aggregate([0.6, 0.8, 1.0])
    assert a["mean"] == pytest.approx(0.8)
    assert a["sd"] == pytest.approx(0.2)        # sqrt(((-0.2)^2 + 0 + 0.2^2) / (3 - 1)) = sqrt(0.04)
    assert (a["min"], a["max"], a["n"]) == (0.6, 1.0, 3)
    assert seeds.aggregate([5.0])["sd"] == 0.0
    with pytest.raises(ValueError):
        seeds.aggregate([])


def test_margins_and_outcome_by_hand():
    # our committed seed 0: threshold 4.0379, lowest attack 3.7135, highest benign test 4.0834
    m = seeds.margins({"threshold": 4.0379, "lowest_attack_score": 3.7135, "highest_benign_test_score": 4.0834})
    assert m["attack_margin"] == pytest.approx(-0.3244)    # an attack scores below the threshold: some missed
    assert m["benign_margin"] == pytest.approx(-0.0455)    # a benign graph scores above it: some false positives
    assert m["separation"] == pytest.approx(-0.3699)       # no single threshold could be perfect
    assert seeds.outcome(metrics.summarize(*labels_from_counts(100, 375, 0, 0))) == "reproduced exactly"
    assert seeds.outcome(metrics.summarize(*labels_from_counts(97, 375, 0, 3))) == "within tolerance"
    assert seeds.outcome(metrics.summarize(*labels_from_counts(60, 372, 3, 40))) == "documented divergence"


def test_seed_summary_end_to_end(tmp_path):
    runs = {0: (60, 372, 3, 40, 3.0), 1: (80, 375, 0, 20, 3.5)}
    for s, (tp, tn, fp, fn, thr) in runs.items():
        m = metrics.summarize(*labels_from_counts(tp, tn, fp, fn))
        (tmp_path / ("metrics_seed%d.json" % s)).write_text(json.dumps(m))
        (tmp_path / ("eval_meta_seed%d.json" % s)).write_text(json.dumps({
            "threshold": thr, "threshold_set_by_validation_graph": 119,
            "lowest_attack_score": thr - 0.5, "highest_benign_test_score": thr - 0.1}))
    rows = [seeds.load_seed(tmp_path, s) for s in runs]
    agg = seeds.aggregate_runs(rows)
    assert agg["TP"]["mean"] == 70 and agg["TP"]["min"] == 60 and agg["TP"]["max"] == 80
    assert agg["recall"]["mean"] == pytest.approx(0.7)
    assert agg["recall"]["sd"] == pytest.approx(math.sqrt(0.02))   # values 0.6, 0.8
    md = seeds.to_markdown(rows, headline_seed=0)
    assert "**0** (headline)" in md and "documented divergence 2 of 2" in md
    assert "| TP | 70.0 ± 14.1 | 60 to 80 |" in md
