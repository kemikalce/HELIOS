# HELIOS v1.7 — Architecture Specification

**Status:** Implemented architecture
**Benchmark:** E01 — Competing Mathematical Explanations

## 1. Objective

HELIOS v1.7 is a controlled mathematical hypothesis-discovery
implementation. It generates candidate explanations from training
observations, selects a discriminating experiment, evaluates active
observations, and validates surviving candidates against holdout data.

## 2. Implemented modules

### observation_manager.py
- Validates observation structure and integer inputs and outputs.
- Sorts observations deterministically.
- Rejects duplicate inputs.
- Separates training, active and holdout partitions.
- Rejects overlapping input values across partitions.

### hypothesis_engine.py
- Generates bounded polynomial, exponential and periodic candidates.
- Supports non-consecutive integer inputs.
- Uses exact rational arithmetic for polynomial interpolation.
- Assigns deterministic candidate identifiers.
- Predicts outputs for supported candidate families.

### hypothesis_filter.py
- Compares candidate predictions with observations.
- Retains candidates consistent with observations.
- Rejects candidates contradicted by observations.
- Records supporting and contradictory observations.

### question_selector.py
- Groups candidates by predicted output for each eligible input.
- Calculates Shannon entropy of the prediction partitions.
- Uses equal candidate weights.
- Selects the input with the highest information gain.
- Uses the smallest input as a deterministic tie-breaker.
- Returns score records and partition details.

### evidence_evaluator.py
- Classifies candidate evidence as UNTESTED, SUPPORTED,
  REJECTED or CHALLENGED.
- Reports observed consistency ratios.
- Explicitly avoids interpreting these ratios as probabilities
  that hypotheses are true.

### prediction_validator.py
- Evaluates candidate predictions against supplied holdout observations.
- Records predicted and actual values for each holdout input.
- Reports HOLDOUT_PASSED or HOLDOUT_FAILED.
- Does not treat passing supplied holdout observations as proof
  of universal correctness.

### discovery_controller.py
- Coordinates candidate generation and experiment selection.
- Requires active observations to include the selected input.
- Filters candidates using active observations.
- Requires exactly one surviving candidate before final validation.
- Requires holdout validation before returning DISCOVERED.
- Returns consistent result fields and surviving candidate IDs.

## 3. Candidate evaluation

Candidates are generated from training observations and evaluated
against active observations after experiment selection.

A candidate may be retained when it agrees with the observations
evaluated so far. Contradictory observations reject it.

Evidence classifications describe observed consistency. They are
not calibrated probabilities or guarantees of truth.

## 4. Experiment selection

The implemented primary criterion is information gain calculated
from candidate prediction partitions under equal candidate weights.

For a candidate partition with proportions p_i:

IG(x) = -sum(p_i * log2(p_i))

The current implementation does not implement evidence-weighted
priors, experiment-cost penalties, reliability scoring or a
multi-component weighted selection formula.

When scores tie, the smallest eligible input is selected.

## 5. Data integrity

Training observations influence candidate generation.

Active observations are evaluated after the experiment is selected.

Holdout values do not influence candidate generation or question
selection. Holdout validation is performed after active filtering.

The observation manager validates partition structure and rejects
overlapping input values.

## 6. Discovery states

- DISCOVERED: Exactly one candidate survives active evaluation and
  correctly predicts all supplied holdout observations.
- INCONCLUSIVE: Multiple candidates remain, no candidates survive,
  holdout data is missing, or holdout validation fails.
- UNKNOWN: No candidate explanations can be generated or selected.
- AWAITING_EXPERIMENT: A question has been selected but active
  observations have not yet been supplied.

DISCOVERED is a result under the supplied benchmark protocol, not
proof that a candidate is universally correct.

## 7. E01 benchmark

Training observations:

- (0, 2)
- (1, 3)
- (2, 5)

Competing explanations:

- Exponential: y = 2^x + 1
- Polynomial: y = (x^2 + x + 4) / 2

The eligible inputs are 3 through 8. Both candidates predict
different outputs at each eligible input, producing two equally
sized prediction groups and one bit of information gain.

The deterministic tie-break selects x = 3.

Two mirrored trials test the competing explanations:

- Exponential oracle: active x=3 gives 9; holdouts x=4 gives 17
  and x=5 gives 33.
- Polynomial oracle: active x=3 gives 8; holdouts x=4 gives 12
  and x=5 gives 17.

Both trials must preserve the initial ambiguity, eliminate the
contradicted candidate, retain the correct candidate and pass
the supplied holdout observations.

E01 does not test ranking among inputs with different information
gain values because all eligible inputs produce the same score.

## 8. Scientific limitations

E01 is a controlled proof-of-mechanism benchmark.

The candidate families and their parameter ranges are bounded.
Equal candidate weights are used. The benchmark does not establish
unrestricted mathematical discovery, calibrated uncertainty,
universal generalisation or general intelligence.

Passing tests establishes behavior under the tested conditions,
not correctness for all possible datasets.

## 9. Planned work not yet implemented

Potential future capabilities include:
- Evidence-weighted candidate priors.
- Experiment-cost and reliability scoring.
- Persistent experiment logging.
- Expanded candidate lifecycle and archival management.
- Benchmarks with varied information-gain partitions.
- Broader hypothesis families and out-of-distribution tests.

These are planned extensions, not current v1.7 capabilities.

## 10. Version integrity

HELIOS v1.5 and v1.6 are preserved independently.
All v1.7 implementation and experiment files belong inside v17.
