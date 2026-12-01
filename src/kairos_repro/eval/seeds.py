"""Mean and spread over seeds, and each seed's margin to the threshold (M2-08, used for M3-05).

    python -m kairos_repro.eval.seeds --run results/paper_faithful --seeds 0 1 2 3 4 12345 \
        --out results/seeds_summary.md

Reads, for every seed N:  <run>/metrics_seed{N}.json     (written by `make compare`)
                          <run>/eval_meta_seed{N}.json   (written by `make evaluate`: threshold, lowest attack,
                                                          highest benign test score)
                          <run>/train_meta_seed{N}.json  (optional: CPU threads used for training)
Writes one Markdown file. Spread is the sample standard deviation (n - 1); with one seed it is 0.
"""
import argparse
import json
import statistics
from pathlib import Path
from typing import Dict, List, Optional, Sequence

METRICS = ["TP", "TN", "FP", "FN", "precision", "recall", "accuracy", "f1", "auc", "auc_scores"]
COUNTS = ("TP", "TN", "FP", "FN")


def outcome(m: Dict[str, float]) -> str:
    """The Evaluation Protocol's wording for one run."""
    if (m["TP"], m["TN"], m["FP"], m["FN"]) == (100, 375, 0, 0):
        return "reproduced exactly"
    if min(m["precision"], m["recall"], m["accuracy"]) >= 0.95:
        return "within tolerance"
    return "documented divergence"


def margins(meta: Dict[str, float]) -> Dict[str, float]:
    """attack_margin  = lowest attack score - threshold         (> 0: every attack is caught)
    benign_margin  = threshold - highest benign test score    (>= 0: no benign test graph is flagged)
    separation     = lowest attack - highest benign test score (> 0: some threshold would be perfect)"""
    thr = meta["threshold"]
    lo_att = meta["lowest_attack_score"]
    hi_ben = meta["highest_benign_test_score"]
    return {"threshold": thr, "attack_margin": lo_att - thr, "benign_margin": thr - hi_ben,
            "separation": lo_att - hi_ben}


def aggregate(values: Sequence[float]) -> Dict[str, float]:
    vals = [float(v) for v in values]
    if not vals:
        raise ValueError("no values to aggregate")
    sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
    return {"mean": statistics.mean(vals), "sd": sd, "min": min(vals), "max": max(vals), "n": len(vals)}


def aggregate_runs(per_seed: List[Dict[str, float]], keys: Sequence[str] = METRICS) -> Dict[str, Dict[str, float]]:
    return {k: aggregate([m[k] for m in per_seed]) for k in keys if all(k in m for m in per_seed)}


def load_seed(run: Path, seed: int) -> Dict:
    m = json.loads((run / ("metrics_seed%d.json" % seed)).read_text())
    meta = json.loads((run / ("eval_meta_seed%d.json" % seed)).read_text())
    tm_path = run / ("train_meta_seed%d.json" % seed)
    tm = json.loads(tm_path.read_text()) if tm_path.exists() else {}
    row = dict(m)
    row.update(margins(meta))
    row["seed"] = seed
    row["val_graph"] = meta.get("threshold_set_by_validation_graph")
    row["threads"] = tm.get("torch_threads")
    row["outcome"] = outcome(m)
    return row


def _f(k: str, v: Optional[float]) -> str:
    if v is None:
        return "n/a"
    if k in COUNTS:
        return "%d" % v
    return "%.3f" % v


def to_markdown(rows: List[Dict], headline_seed: int = 0, notes: Optional[List[str]] = None) -> str:
    cols = ["TP", "TN", "FP", "FN", "precision", "recall", "accuracy", "auc", "auc_scores"]
    out = ["| Seed | " + " | ".join(c if c != "auc_scores" else "auc (scores)" for c in cols)
           + " | Threshold (val graph) | Attack margin | Benign margin | Separation | Outcome |",
           "|" + "---|" * (len(cols) + 6)]
    for r in rows:
        seed = ("**%d** (headline)" % r["seed"]) if r["seed"] == headline_seed else "%d" % r["seed"]
        out.append("| %s | %s | %.3f (%s) | %+.3f | %+.3f | %+.3f | %s |" % (
            seed, " | ".join(_f(c, r.get(c)) for c in cols), r["threshold"], r["val_graph"],
            r["attack_margin"], r["benign_margin"], r["separation"], r["outcome"]))
    agg = aggregate_runs(rows, cols + ["threshold", "attack_margin", "benign_margin", "separation"])
    n = len(rows)
    out += ["", "Over all %d seeds (mean ± sample SD, then min to max):" % n, "",
            "| Metric | Mean ± SD | Min to max |", "|---|---|---|"]
    for k, a in agg.items():
        if k in COUNTS:
            out.append("| %s | %.1f ± %.1f | %d to %d |" % (k, a["mean"], a["sd"], a["min"], a["max"]))
        else:
            name = "auc (scores)" if k == "auc_scores" else k.replace("_", " ")
            out.append("| %s | %.3f ± %.3f | %.3f to %.3f |" % (name, a["mean"], a["sd"], a["min"], a["max"]))
    counts = {}
    for r in rows:
        counts[r["outcome"]] = counts.get(r["outcome"], 0) + 1
    out += ["", "Outcomes: " + ", ".join("%s %d of %d" % (k, v, n) for k, v in sorted(counts.items())) + "."]
    out += ["", "Attack margin = lowest attack score − threshold (positive: every attack caught). "
            "Benign margin = threshold − highest benign test score (zero or positive: no false positive). "
            "Separation = lowest attack − highest benign test score (positive: some threshold would be perfect)."]
    if any(r.get("threads") is not None for r in rows):
        out += ["", "CPU threads used for training: " + ", ".join(
            "seed %d: %s" % (r["seed"], r.get("threads") or "unknown") for r in rows) + "."]
    for note in notes or []:
        out += ["", note]
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, type=Path)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4, 12345])
    ap.add_argument("--headline-seed", type=int, default=0)
    ap.add_argument("--title", default=None)
    ap.add_argument("--note", action="append", default=[])
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    rows = [load_seed(a.run, s) for s in a.seeds]
    title = a.title or "# Seeds summary: %s" % a.run
    md = title + "\n\n" + to_markdown(rows, a.headline_seed, a.note)
    a.out.write_text(md)
    print(md)


if __name__ == "__main__":
    main()
