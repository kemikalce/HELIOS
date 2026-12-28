# PROJECT HELIOS v1.5 — Experimental Results

## Objective

Test whether an independent mathematical learner can generate
competing hypotheses, eliminate contradictions, select informative
questions, and verify a surviving model against unseen observations.

## Implemented components

1. `hypothesis_engine.py`
   - Generates bounded polynomial, exponential, and periodic models.
   - Evaluates candidate models.

2. `hypothesis_filter.py`
   - Eliminates candidates contradicted by new observations.
   - Preserves ambiguity.
   - Reports UNKNOWN when no candidates survive.

3. `question_selector.py`
   - Selects an unobserved input that distinguishes surviving models.
   - Uses prediction diversity and entropy.
   - Detects when no useful question is available.

4. `discovery_controller.py`
   - Connects hypothesis generation, elimination, and question selection.
   - Collects observations from a simulated sender.
   - Checks surviving candidates against holdout inputs.

## Successful discovery experiment

Hidden sender:

    f(x) = 2^x + 1

Initial observations:

    f(0) = 2
    f(1) = 3

The learner generated two competing explanations:

    f1(x) = x + 2
    f2(x) = 2^x + 1

It selected x = 2 because the candidates predicted different outputs:

    f1(2) = 4
    f2(2) = 5

The sender returned 5. The incorrect candidate was eliminated.

Holdout verification:

| Input | Predicted | Actual | Result |
|---|---:|---:|---|
| 6 | 65 | 65 | PASS |
| 7 | 129 | 129 | PASS |

Controller result: DISCOVERED.

## Unknown-rule experiment

A sender using a rule outside the tested candidate space was
not identified by the learner.

Controller result: UNKNOWN.

## Adversarial experiment

The sender initially behaved as:

    f(x) = 2^x + 1

For inputs greater than 5, it returned 999 instead.

The candidate fitted the initial observations, but failed both
holdout checks:

| Input | Predicted | Actual | Result |
|---|---:|---:|---|
| 6 | 65 | 999 | FAIL |
| 7 | 129 | 999 | FAIL |

Controller result: INCONCLUSIVE.

The system correctly refused to report a successful discovery.

## Validation

All five test suites passed:

- `test_hypothesis_engine.py`
- `test_hypothesis_filter.py`
- `test_question_selector.py`
- `test_discovery_controller.py`
- `test_adversarial.py`

Full regression result: PASS.

## Scientific limitations

- The hypothesis families and parameter ranges are bounded.
- Candidate generation is not unrestricted mathematical reasoning.
- A surviving candidate is not proof of the sender's true rule.
- Holdout checks provide limited evidence of generalisation, not proof.
- The sender is a simulated function, not an independent extraterrestrial
  or naturally occurring intelligence.
- The agents and transport are not yet a hardened communication system.
- The current controller uses a bounded input search and a fixed
  holdout configuration.

## Conclusion

The v1.5 prototype demonstrates a complete bounded hypothesis-discovery
cycle with adaptive questioning, contradiction elimination, holdout
verification, and explicit uncertainty outcomes.

Further work is required to test broader hypothesis spaces, independent
implementations, noisy communication, and more demanding adversarial
conditions.
