# E01 — Test Plan

**Generation:** HELIOS v1.7
**Benchmark:** Competing Mathematical Explanations
**Status:** Proposed tests

## Objective

Verify that HELIOS can preserve competing mathematical explanations,
select a discriminating experiment, eliminate contradicted candidates
and validate surviving predictions against isolated holdout observations.

## Unit tests

### T01 — Hypothesis generation
Input: observations (0,2), (1,3), (2,5).
Expected: exponential and polynomial candidates are generated.

### T02 — Initial ambiguity
Expected: both candidates remain consistent with all training observations.
Neither is declared discovered.

### T03 — Prediction correctness
At x=3:
- Exponential predicts 9.
- Polynomial predicts 8.

### T04 — Question selection
Eligible inputs: integers 3 through 8.
Expected selection: x=3.

### T05 — Information gain
With equal prior weights and distinct predictions:
- Each eligible input provides 1 bit of information gain.
- The selector records this result.
- The smallest-input tie-breaking rule selects x=3.

### T06 — Exponential trial
Oracle returns 9 at x=3.
Expected: polynomial candidate is rejected.

### T07 — Polynomial trial
Oracle returns 8 at x=3.
Expected: exponential candidate is rejected.

### T08 — Holdout validation
Trial A:
- x=4 -> 17
- x=5 -> 33

Trial B:
- x=4 -> 12
- x=5 -> 17

Expected: surviving candidates correctly predict both holdout outputs.

### T09 — Holdout isolation
Holdout observations must not be available to:
- Initial hypothesis generation.
- Active question selection.
- Training model fitting.
- Evidence weighting before final validation.

### T10 — Deterministic selection
Repeated runs with identical inputs and configuration must select the same question and produce identical score records.

### T11 — Experiment evidence
The experiment record must contain:
- Candidate identifiers.
- Candidate predictions.
- Prior weights.
- Information gain.
- Uncertainty score.
- Reliability score.
- Experiment cost.
- Final selection score.
- Selected input.
- Selection explanation.

### T12 — Failed holdout
If any required holdout prediction fails, final status must not be DISCOVERED.

## Integration tests

Run both mirrored trials through the complete discovery pipeline.

Expected:
- Trial A retains the exponential candidate.
- Trial B retains the polynomial candidate.
- Both pass their respective holdouts.
- Both produce DISCOVERED under the E01 evaluation protocol.

## Test integrity

The selector and hypothesis generator must not receive hidden oracle formulas or holdout answers.

The test harness may retain these values for independent evaluation.

The expected selected input must not be hardcoded into the selection implementation.

## Scope limitation

Passing E01 establishes only the tested behaviour.
It does not establish general mathematical intelligence,
calibrated probabilities or unrestricted autonomous discovery.
