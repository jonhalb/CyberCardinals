# Baselines

Stories M2-06 and M2-07. Owner: Aaliyah Moorefield.

A model result means little on its own. Before any model was trained we scored two simple baselines on **exactly the
same split, labels and threshold rule** as the model (see [Evaluation Protocol](Evaluation-Protocol)), so the model has
something to beat. Both are produced by `make baselines` and committed under `results/baselines/`.

## B0: do nothing (M2-06)

**What it does:** predicts "benign" for every graph. It never raises an alert.

| Metric | Paper | B0 do nothing |
|---|---|---|
| TP | 100 | 0 |
| TN | 375 | 375 |
| FP | 0 | 0 |
| FN | 0 | 100 |
| Precision | 1.000 | 0.000 |
| Recall | 1.000 | 0.000 |
| Accuracy | 1.000 | **0.789** |
| AUC | 1.000 | 0.500 |

Source: `results/baselines/do_nothing/comparison_seed0.md`.

**What it tells us:** the test set has 375 benign and 100 attack graphs, so a detector that does nothing is already
"79% accurate" (375 / 475 = 0.789). Accuracy is therefore a weak metric here: any accuracy near 0.79 means the detector
found almost nothing. That is why we always report recall (how many of the 100 attacks were caught) and AUC next to
accuracy. An AUC of 0.500 is what a coin flip gets.

## B1: edge-type histogram distance (M2-07)

**What it does:** for each graph, count how often each of the 26 edge types appears (for example *read*, *write*,
*connect*) and turn the counts into fractions that add up to 1. Average those fractions over the 5 training graphs to get
a "normal" profile. A graph's score is how far its profile is from the normal one (the sum of the absolute differences,
called L1 distance). The threshold is the highest score among the 120 benign validation graphs, the same rule the model
uses. Code: `src/kairos_repro/baselines/histogram_distance.py`. It has no neural network, no training loop and no
time order; it runs in about a second.

| Metric | Paper | B1 histogram distance |
|---|---|---|
| TP | 100 | **97** |
| TN | 375 | 375 |
| FP | 0 | 0 |
| FN | 0 | 3 |
| Precision | 1.000 | 1.000 |
| Recall | 1.000 | 0.970 |
| Accuracy | 1.000 | 0.994 |
| AUC (from 0/1 predictions) | 1.000 | 0.985 |
| AUC (from scores, threshold-free) | | **1.000** |

Source: `results/baselines/histogram_distance/comparison_seed0.md` and `graph_scores_seed0.csv`.

**What it tells us:**

1. **The ranking is perfect.** AUC from the scores is 1.000: every attack graph scores higher than every benign test
   graph. The highest benign test graph (492, Download) scores 0.916; the lowest attack (366) scores 0.971.
2. **All three misses are a threshold effect, not a detection failure.** The threshold (0.97191) is set by one benign
   validation graph, 420 (Download). The three missed attacks, 366, 388 and 333, score 0.97095, 0.97110 and 0.97188:
   all within 0.001 of the threshold. A single unusual validation graph decides the outcome, exactly the weakness of the
   "maximum validation score" rule noted in the [Method and Deviations](Method-and-Deviations) page (D-05).
3. **Attacks look different from normal activity in their mix of edge types.** Counting edge types is already enough to
   separate the classes on StreamSpot. This suggests StreamSpot is an easy benchmark for this task.

## What the model has to beat, and what it adds

| | TP | TN | FP | FN | Accuracy |
|---|---|---|---|---|---|
| B0 do nothing | 0 | 375 | 0 | 100 | 0.789 |
| B1 histogram distance | 97 | 375 | 0 | 3 | 0.994 |
| Our model as the paper describes it (seed 0, headline) | 60 | 372 | 3 | 40 | 0.909 |
| Our model as the authors' code does it (seed 0, ablation) | 100 | 375 | 0 | 0 | 1.000 |
| Paper | 100 | 375 | 0 | 0 | 1.000 |

The paper-faithful model clearly beats doing nothing but is **beaten by B1**, a method with no learning at all. The
authors'-code version beats B1 by 3 attacks, which is the entire margin a graph neural network adds over counting edge
types on this dataset. This does not show that KAIROS is a bad detector in general (it was built for long, streaming
DARPA attacks, which we did not test); it shows that StreamSpot alone cannot demonstrate what the neural network adds.
Why the paper-faithful model falls short is explained on the [Gap Explanation](Gap-Explanation) page.
