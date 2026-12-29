# HELIOS v1.7 — E01 Research Report

**Experiment:** E01 — Competing Mathematical Explanations
**Result:** PASS under the declared benchmark protocol
**System:** HELIOS v1.7

## 1. Research question

Can HELIOS generate competing mathematical explanations from
limited observations, select a discriminating experiment, eliminate
contradicted candidates, and validate the surviving explanation
against independent holdout observations?

## 2. Initial observations

| x | y |
|---:|---:|
| 0 | 2 |
| 1 | 3 |
| 2 | 5 |

Two candidate explanations are considered.

**H1 — Exponential**

y = 2^x + 1

**H2 — Polynomial**

y = (x² + x + 4) / 2

Both reproduce the initial observations.

## 3. Experiment selection

Eligible inputs: 3, 4, 5, 6, 7, 8.

At each eligible input, the candidates predict different outputs.
The resulting prediction partition contains two equally sized groups.

Information gain:

IG = -[0.5 log₂(0.5) + 0.5 log₂(0.5)] = 1 bit.

All six eligible inputs have the same information gain.
The deterministic tie-break selects the smallest input, x = 3.

This experiment demonstrates discrimination, not ranking among
different information-gain values.

## 4. Trial A — Exponential oracle

Active observation:

x = 3, y = 9.

The exponential candidate predicts 9.
The polynomial candidate predicts 8.

The polynomial candidate is rejected.

Holdout observations:

| x | Actual y | Exponential prediction |
|---:|---:|---:|
| 4 | 17 | 17 |
| 5 | 33 | 33 |

Result: exponential candidate passes both supplied holdout checks.

Controller status: DISCOVERED.

## 5. Trial B — Polynomial oracle

Active observation:

x = 3, y = 8.

The polynomial candidate predicts 8.
The exponential candidate predicts 9.

The exponential candidate is rejected.

Holdout observations:

| x | Actual y | Polynomial prediction |
|---:|---:|---:|
| 4 | 12 | 12 |
| 5 | 17 | 17 |

Result: polynomial candidate passes both supplied holdout checks.

Controller status: DISCOVERED.

## 6. Contradictory evidence test

Active observation:

x = 3, y = 999.

Neither generated candidate explains this observation.

Result:
- No surviving candidates.
- No forced selection of an unsupported explanation.
- Controller status: INCONCLUSIVE.

## 7. Interpretation

E01 demonstrates the implemented mechanism for:

1. Generating competing explanations.
2. Preserving ambiguity before an informative observation.
3. Selecting a discriminating experiment.
4. Rejecting contradicted candidates.
5. Preserving a candidate consistent with active evidence.
6. Checking predictions against supplied holdout observations.
7. Returning an inconclusive outcome when no candidate survives.

The mirrored trials demonstrate that the controller can select
different explanations when the active observation changes.

## 8. Limitations

E01 is a controlled proof-of-mechanism experiment.

The hypothesis families and parameter ranges are bounded.
The experiment uses equal candidate weights.
All eligible inputs have identical information gain.
Only a small number of holdout observations are used.

Passing these holdout checks does not establish universal
mathematical correctness or generalisation.

E01 does not establish unrestricted mathematical discovery,
calibrated uncertainty, or general intelligence.

## 9. Conclusion

HELIOS v1.7 passed E01 under the declared benchmark protocol.

Both mirrored trials identified the correct candidate within
the tested candidate space and passed their supplied holdout checks.
The contradictory trial correctly returned INCONCLUSIVE.

Further experiments are required to evaluate broader hypothesis
spaces, varied information-gain distributions, noisy observations,
and generalisation beyond the tested examples.
