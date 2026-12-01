"""Story M2-08: metrics, compare and the seed summary checked against small cases worked out by hand.

Each case is small enough to check with pencil and paper; the comment above it shows the working.
"""
import json
import math

import pytest

from kairos_repro.eval import compare, metrics, seeds


def test_hand_case_mixed():
    # 5 graphs. Truth: 3 attacks (1) and 2 benign (0). Predictions: catch 2 attacks, miss 1, 1 false alarm.
    #   graph:  a  b  c  d  e
    #   truth:  1  1  1  0  0
    #   pred:   1  1  0  1  0
    # TP = a, b = 2; FN = c = 1; FP = d = 1; TN = e = 1
    # precision = TP/(TP+FP) = 2/3; recall = TP/(TP+FN) = 2/3; accuracy = (TP+TN)/5 = 3/5
    # f1 = 2*p*r/(p+r) = 2/3
    m = metrics.summarize([1, 1, 1, 0, 0], [1, 1, 0, 1, 0])
    assert (m["TP"], m["FN"], m["FP"], m["TN"]) == (2, 1, 1, 1)
    assert m["precision"] == pytest.approx(2 / 3)
    assert m["recall"] == pytest.approx(2 / 3)
    assert m["accuracy"] == pytest.approx(3 / 5)
    assert m["f1"] == pytest.approx(2 / 3)


def test_hand_case_do_nothing_like_our_test_set():
    # Our test set: 375 benign, 100 attack. Predicting benign for all of them:
    # TP 0, FN 100, TN 375, FP 0. accuracy = 375/475 = 0.78947; precision has 0/0, defined as 0.
    # AUC from constant predictions: every attack/benign pair is a tie, counted as 1/2, so AUC = 0.5.
    y = [0] * 375 + [1] * 100
    m = metrics.summarize(y, [0] * 475)
    assert (m["TP"], m["FN"], m["TN"], m["FP"]) == (0, 100, 375, 0)
    assert m["accuracy"] == pytest.approx(375 / 475)
    assert m["precision"] == 0.0 and m["recall"] == 0.0
    assert m["auc"] == pytest.approx(0.5)


def test_hand_case_headline_counts():
    # Our seed-0 headline: TP 60, TN 372, FP 3, FN 40.
    # precision = 60/63 = 0.95238; recall = 60/100 = 0.6; accuracy = 432/475 = 0.90947
    # AUC from 0/1 predictions = (TPR + TNR)/2 = (0.6 + 372/375)/2 = 0.796 (matches metrics_seed0.json)
    y = [1] * 100 + [0] * 375
    p = [1] * 60 + [0] * 40 + [1] * 3 + [0] * 372
    m = metrics.summarize(y, p)
    assert (m["TP"], m["TN"], m["FP"], m["FN"]) == (60, 372, 3, 40)
    assert m["precision"] == pytest.approx(60 / 63)
    assert m["recall"] == pytest.approx(0.6)
    assert m["accuracy"] == pytest.approx(432 / 475)
    assert m["auc"] == pytest.approx(0.796)


def test_hand_case_auc_from_scores():
    # 2 attacks with scores 0.9 and 0.4; 3 benign with scores 0.8, 0.4, 0.1.
    # Count, over all 2 x 3 = 6 attack/benign pairs, how often the attack scores higher (a tie counts 1/2):
    #   0.9 vs 0.8 yes, 0.9 vs 0.4 yes, 0.9 vs 0.1 yes        -> 3
    #   0.4 vs 0.8 no,  0.4 vs 0.4 tie (1/2), 0.4 vs 0.1 yes  -> 1.5
    # AUC = 4.5 / 6 = 0.75
    assert metrics.auc_from_scores([1, 1, 0, 0, 0], [0.9, 0.4, 0.8, 0.4, 0.1]) == pytest.approx(0.75)


def test_compare_ignores_validation_rows():
    # Validation graphs set the threshold and must never be counted in the test metrics.
    # Here a validation row is predicted attack (pred 1, label 0); if it were counted, FP would be 1.
    rows = [
        {"graph_id": 1, "split": "val", "label": 0, "score": 9.0, "pred": 1},
        {"graph_id": 2, "split": "test_benign", "label": 0, "score": 0.1, "pred": 0},
        {"graph_id": 3, "split": "test_attack", "label": 1, "score": 0.9, "pred": 1},
    ]
    m = compare.metrics_from_rows(rows)
    assert (m["TP"], m["TN"], m["FP"], m["FN"]) == (1, 1, 0, 0)


def test_mean_sd_by_hand():
    # TP over three seeds: 58, 60, 62. mean = 180/3 = 60.
    # sample sd = sqrt(((-2)^2 + 0^2 + 2^2) / (3 - 1)) = sqrt(8/2) = 2
    s = seeds.mean_sd([58, 60, 62])
    assert s["mean"] == 60 and s["sd"] == pytest.approx(2.0)
    assert (s["min"], s["max"], s["n"]) == (58, 62, 3)
    assert seeds.mean_sd([5])["sd"] == 0.0


def _write_seed(run, seed, tp, threshold, lowest_attack, highest_benign):
    fn = 100 - tp
    m = {"TP": tp, "TN": 375, "FP": 0, "FN": fn, "precision": 1.0, "recall": tp / 100,
         "accuracy": (tp + 375) / 475, "auc": (tp / 100 + 1) / 2, "auc_scores": 0.97}
    (run / ("metrics_seed%d.json" % seed)).write_text(json.dumps(m))
    meta = {"threshold": threshold, "lowest_attack_score": lowest_attack,
            "highest_benign_test_score": highest_benign}
    (run / ("eval_meta_seed%d.json" % seed)).write_text(json.dumps(meta))


def test_seed_summary_by_hand(tmp_path):
    # Two seeds.
    #   seed 0: TP 60, threshold 4.0, lowest attack 3.7, highest benign 3.9
    #           attack margin = 3.7 - 4.0 = -0.3 (some attacks missed); benign margin = 4.0 - 3.9 = +0.1
    #   seed 1: TP 80, threshold 2.0, lowest attack 1.5, highest benign 1.8
    #           attack margin = -0.5; benign margin = +0.2
    # TP mean = 70, sd = sqrt((10^2 + 10^2)/1) = 14.142; min 60, max 80
    _write_seed(tmp_path, 0, 60, 4.0, 3.7, 3.9)
    _write_seed(tmp_path, 1, 80, 2.0, 1.5, 1.8)
    assert seeds.find_seeds(tmp_path) == [0, 1]
    rows = [seeds.load_seed(tmp_path, s) for s in (0, 1)]
    assert rows[0]["attack_margin"] == pytest.approx(-0.3)
    assert rows[1]["benign_margin"] == pytest.approx(0.2)
    agg = seeds.aggregate(rows)
    assert agg["TP"]["mean"] == 70
    assert agg["TP"]["sd"] == pytest.approx(math.sqrt(200))
    assert (agg["TP"]["min"], agg["TP"]["max"]) == (60, 80)
    md = seeds.to_markdown(rows, agg, "test")
    assert "TP ranges from 60 to 80" in md
    assert "match the paper's TP/TN/FP/FN exactly: 0 of 2" in md
