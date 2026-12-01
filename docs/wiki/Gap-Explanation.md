# Where we differ from the paper, and why

Story M4-01. Owner: Aaliyah Moorefield.

For each difference between our result and the paper's we rank the explanations, using the course's three kinds:
**stated** (a difference we know about), **unstated** (a choice the paper left open, pointing to its D-row on
[Method and Deviations](Method-and-Deviations)), and **error** (theirs or ours, claimed only with evidence, ours checked
first). Everything here is analysis of committed result files. The protocol result is never changed by it
(see [Evaluation Protocol](Evaluation-Protocol)).

## The gaps

| | Paper | Ours, Version A: method in the paper (headline, seed 0) | Gap |
|---|---|---|---|
| TP | 100 | 60 | 40 attacks missed |
| FP | 0 | 3 | 3 false alarms |
| Recall | 1.000 | 0.600 | -0.400 |
| Accuracy | 1.000 | 0.909 | -0.091 |
| AUC (0/1 predictions) | 1.000 | 0.796 | -0.204 |
| AUC (scores, threshold-free) | not reported | 0.961 | |

Version B, our rebuild of the method in the authors' published code, gets **100 / 375 / 0 / 0**, exactly the paper's
row. So the gap is between the method the paper *describes* and the method the authors' code *runs*.

![Scores of every test graph against the threshold, Version A and Version B, seed 0](https://raw.githubusercontent.com/jonhalb/CyberCardinals/main/results/figures/scores_seed0.png)

Figure (story M3-08): `results/figures/scores_seed0.png`, made by `python -m kairos_repro.eval.figure --seed 0`.
Each dot is one test graph; the dashed line is the threshold. A dot plot shows the overlap more clearly than the
histogram named in the story, so we used one.

## Which graphs are wrong (Version A, seed 0)

- **Threshold:** 4.0379, set by validation graph 119 (GMail). It is an ordinary GMail graph at the top of the GMail
  range, not an outlier.
- **The 3 false alarms are all GMail:** graphs 142 (score 4.083), 164 (4.052) and 133 (4.038, only 0.0003 above the
  threshold).
- **The 40 missed attacks** score 3.713 to 4.022; 12 of them are within 0.1 of the threshold. They are not smaller or
  larger than the 60 caught attacks (median 28,410 vs 28,495 edges). They are the lower half of an attack band that sits
  on top of the GMail band.
- **All of the overlap is with GMail.** AUC of attacks against each benign scenario: YouTube, VGame, Download and CNN
  1.000; GMail 0.807. Every benign test graph that scores above the lowest attack is a GMail graph.

## Ranked explanations

### 1. Unstated (and inconsistent): the training objective in the paper is not the one in the authors' code

**Evidence: strong, measured.** The paper describes a decoder that predicts each edge's *type* (D-20). The authors'
StreamSpot code has no such decoder: it trains *link prediction*, telling each real edge apart from a random fake one
(D-22, D-23, D-26). We built both. With everything else the same (data, split, threshold rule, metrics, seed):

| | TP | TN | FP | FN | AUC (scores) |
|---|---|---|---|---|---|
| Version A: method in the paper | 60 | 372 | 3 | 40 | 0.961 |
| Version B: method in the authors' code | 100 | 375 | 0 | 0 | 1.000 |

This one change closes the whole gap, so it is ranked first. Because the paper's text and the authors' code disagree,
this is also a documentation error on the paper's side: the reported number comes from the method in the code.

### 2. Unstated: the threshold rule, which lands on top of GMail

**Evidence: strong for Version A.** The paper only says the threshold is set "from benign validation data" (D-05). We
use the largest validation score, as the authors' code does. GMail graphs score highest among benign graphs in both
versions, so the threshold always lands at the top of the GMail range. In Version A the attacks overlap that range, so
this rule decides which ones are caught. The ranking itself is good (AUC from scores 0.961): a large part of the gap is
where the line is drawn, not whether the model can rank attacks above benign graphs. We did **not** tune the threshold:
the protocol forbids choosing it after seeing test results.

### 3. Unstated: no node features, so a node's first edge is predicted from nothing

**Evidence: a correlation, not yet a proof.** The paper's node features are hashed file paths and IP addresses (D-03);
StreamSpot has neither, so (like the authors' StreamSpot code) the model only sees node *types* inside the edge message,
and only for edges that already happened. A node seen for the first time has an empty memory. Graphs where many edges
introduce a new node should therefore score higher. They do: across all 595 scored graphs, the rank correlation between
a graph's nodes-per-edge ratio and its Version A score is 0.70. Attack graphs have the highest ratio (median 0.314),
GMail the next highest (0.193), the other scenarios 0.03 to 0.08. This explains why GMail, specifically, looks like an
attack.

**A caution about Version B (post-hoc analysis).** Version B's score follows nodes-per-edge almost exactly (rank
correlation 0.993), and a rule that uses only that ratio, with the same threshold rule, also gets 100 / 375 / 0 / 0.
On StreamSpot, attacks can be told apart by one structural number. So a perfect score on this dataset does not by
itself show that a model learned attack behaviour. This analysis was thought of after seeing the results, so it is
reported next to the protocol result and is not a baseline.

### 4. Unstated: random seed, and training that is not exactly repeatable

**Evidence: measured; see the seed table.** The paper gives no seed (D-02). Our training is also not bit-for-bit
repeatable: on one laptop, with seed 0, the same code and the same 11 threads, two training runs already differ after
the first epoch (loss 1.87459 vs 1.873058; final 0.680394 vs 0.682085). The likely cause is that parallel threads add
numbers in a different order each run; we have not proven it. The same seed on Aaliyah's laptop (8 threads) gave
TP 58, TN 375, FP 0, FN 42 (`results/reproduction-amoorefi/`).

**Six seeds of Version A** (0, 1, 2, 3, 4 and 12345; same code, data, split and threshold rule;
`results/seeds_summary.md`, made by `python -m kairos_repro.eval.seeds`):

| Seed | TP | TN | FP | FN | Accuracy | AUC (scores) | Attack margin | Benign margin |
|---|---|---|---|---|---|---|---|---|
| 0 (headline) | 60 | 372 | 3 | 40 | 0.909 | 0.961 | -0.324 | -0.045 |
| 1 | 38 | 366 | 9 | 62 | 0.851 | 0.931 | -0.279 | -0.093 |
| 2 | 84 | 370 | 5 | 16 | 0.956 | 0.991 | -0.313 | -0.067 |
| 3 | 88 | 372 | 3 | 12 | 0.968 | 0.994 | -0.212 | -0.086 |
| 4 | 57 | 373 | 2 | 43 | 0.905 | 0.974 | -0.271 | -0.092 |
| 12345 | 5 | 373 | 2 | 95 | 0.796 | 0.896 | -0.580 | -0.037 |
| **Mean (sd)** | **55.3 (30.8)** | 371.0 (2.7) | 4.0 (2.7) | 44.7 (30.8) | 0.898 (0.065) | 0.958 (0.038) | -0.330 | -0.070 |
| Paper | 100 | 375 | 0 | 0 | 1.000 | | | |

What the seeds show:

1. **No seed reproduces the paper.** 0 of 6 match 100 / 375 / 0 / 0. Every seed both misses attacks and raises false
   alarms (both margins are negative in every row), so the gap is not bad luck.
2. **The number of attacks caught swings from 5 to 88.** The ranking is fairly stable (AUC from scores 0.896 to
   0.994), but the 0/1 result is not: a small shift in where the highest benign validation graph lands moves the
   threshold across the attack band. This supports explanation 2: the threshold rule, not only the model, decides
   Version A's result.
3. **Seed 0, our headline, is close to the mean** (60 vs 55.3), so the headline is a typical run, not a lucky or
   unlucky one. With an sd of 30.8 attacks, any single Version A number should be read as "roughly half the attacks".
4. Version B was run with seed 0 only; its seed spread is not measured.

### 5. Unstated settings that may matter but were not tested

Epochs, learning rate and batch size (D-01), attention heads and dropout (D-08), how the edge embedding is built
(D-18), batching (D-19) and decoder size (D-20) are all our choices where the paper is silent. We fixed them before
seeing any test result and did not search over them, because that would mean choosing settings with test labels.
Any of them could move Version A's number; none is needed to explain the gap, since Version B closes it.

### 6. Errors on our side: checked, none found

- Metrics and comparison checked against confusion matrices worked out by hand (`tests/test_metrics_hand.py`, M2-08).
- The edge-type decoder cannot see the edge it predicts (leak test in `tests/test_model.py`).
- Renumbering node ids per graph changes no score (M2-09, D-13).
- Data: SHA-256 of the download, 600 graphs and 89,770,902 edges, matching the dataset (M2-01 to M2-04).
- Validation graphs are never counted in the test metrics (`tests/test_metrics_hand.py`).

### Stated differences

Out of scope by plan: the DARPA datasets, 15-minute time windows, queues and attack reconstruction (D-09, D-10). None of
these is used by the Table 4 StreamSpot row, so none explains this gap.

## What was not attempted

- Running the authors' own repository on our split (M3-07): started but not completed. Their code needs more than
  20 GB of RAM on our split (it was killed at about 15.6 GB RAM plus 4 GB swap on a 16 GB laptop), so we report no
  result for it (track X). D-25 stays based on reading their `preprocess.py`, not on running it.
- An edge-by-edge test of explanation 3: save each edge's error and compare edges that touch a first-seen node with
  all other edges.
- Deterministic training (one thread, or PyTorch's deterministic mode) to remove the run-to-run difference.

## What would settle it

| Question | Experiment |
|---|---|
| Is the objective the whole story? | Version B over the same six seeds (Version A done, M3-05) |
| Is it the cold-start effect? | Per-edge errors for first-seen vs already-seen nodes, a few GMail and attack graphs |
| How much is the threshold? | The same scores under one or two other validation-only threshold rules, reported as a labelled sensitivity table |
| Is the variation only thread order? | Retrain with one thread twice and compare the losses |
