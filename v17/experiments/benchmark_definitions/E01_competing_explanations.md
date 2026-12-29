# E01 — Competing Mathematical Explanations

**Generation:** HELIOS v1.7
**Status:** Proposed benchmark

## Research question

Can HELIOS distinguish competing mathematical explanations by independently selecting an informative experiment?

## Initial observations

| Input | Output |
|---:|---:|
| 0 | 2 |
| 1 | 3 |
| 2 | 5 |

## Competing hypotheses

H1 — Exponential:
y = 2^x + 1

H2 — Polynomial:
y = (x^2 + x + 4) / 2

Both explain all three initial observations.

## Experiment domain

Eligible inputs: integers 3 through 8.

All oracle calls have equal cost. If candidates have equal selection scores, choose the smallest eligible input.

The selector must not receive the hidden function or the expected answer.

## Expected discrimination

At x = 3:

- H1 predicts 9.
- H2 predicts 8.

With equal prior weights, the outcome provides one bit of information gain.

HELIOS should independently select x = 3. This must not be hardcoded.

## Trial A — Exponential oracle

Hidden function: y = 2^x + 1.

- Initial observations: (0,2), (1,3), (2,5).
- Selected input: 3.
- Actual answer: 9.
- Reject H2.
- Retain H1.
- Holdout inputs: 4 and 5.
- Expected holdout outputs: 17 and 33.

## Trial B — Polynomial oracle

Hidden function: y = (x^2 + x + 4) / 2.

- Initial observations: (0,2), (1,3), (2,5).
- Selected input: 3.
- Actual answer: 8.
- Reject H1.
- Retain H2.
- Holdout inputs: 4 and 5.
- Expected holdout outputs: 12 and 17.

The hidden functions and holdout answers are evaluation-only information. They must not be exposed to the hypothesis generator or question selector.

## Data separation

- Training: x = 0, 1, 2.
- Active experiment: x = 3.
- Holdout: x = 4, 5.

Holdout observations must not influence fitting, hypothesis generation, evidence weighting or question selection before final evaluation.

## Acceptance criteria

1. Generate both hypotheses from initial observations.
2. Preserve both candidates before the experiment.
3. Independently select x = 3.
4. Explain the selection with recorded score components.
5. Trial A rejects H2 and retains H1.
6. Trial B rejects H1 and retains H2.
7. Both surviving candidates correctly predict their respective holdouts.
8. Holdout data remains isolated.
9. Repeated deterministic runs produce identical results.
10. Discovery requires successful holdout evaluation, not merely one surviving candidate.

## Required experiment record

Record initial observations, candidates, predictions, prior weights, eligible inputs, score components, selected input, actual response, candidate updates, holdout predictions, actual holdout outputs and final status.

## Limitations

E01 is a controlled proof-of-mechanism benchmark. Passing it does not establish unrestricted mathematical discovery, calibrated uncertainty or general intelligence.

Future benchmarks must investigate noise, more competing candidates, unequal evidence weights, varying experiment costs and unknown mathematical families.
