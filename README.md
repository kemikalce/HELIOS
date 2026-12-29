# HELIOS
## Mathematical First-Contact and Autonomous Hypothesis Discovery Research

HELIOS is an experimental research project investigating how computational agents can discover unfamiliar mathematical systems through observation, communication, hypothesis generation, experimentation, and prediction.

## Research Question

Can an intelligent system independently discover an unknown mathematical system without being given its underlying rules?

## Research Objectives

- Discover mathematical relationships from observations.
- Infer unfamiliar mathematical operation symbols.
- Develop compositional mathematical representations.
- Enable independent agents to communicate mathematical information.
- Generate competing mathematical hypotheses.
- Select informative experimental questions.
- Eliminate contradicted hypotheses.
- Predict unseen mathematical observations.
- Preserve ambiguity when evidence is insufficient.
- Detect when no supported hypothesis remains.

## Development History

### v1.1 — Independent Decoding
Established the initial mathematical communication framework.

### v1.2 — Mathematical Representation
Expanded unfamiliar mathematical representation and inference.

### v1.3 — Compositional Mathematical Language
Introduced nested expressions and inference of unknown operation symbols.

### v1.4 — Active Mathematical Learning
Introduced active questioning and learning from observations.

### v1.5 — Autonomous Hypothesis Discovery
Introduced structured hypothesis generation, testing, prediction, and elimination.

### v1.6 — Hypothesis Regeneration
Hypotheses are rebuilt from all observations after every answer, so a rejected first guess no longer ends in UNKNOWN. A polynomial is accepted only with at least one point beyond what is needed to fit it, and trailing zero coefficients are trimmed.

The controller currently queries consecutive inputs and does not use the v1.5 question selector, because the engine only accepts consecutive data.

### v1.7 — Experimental Discovery Controller
A modular controller that accepts non-consecutive inputs, selects the experiment with the highest information gain, keeps training, active and holdout data separate, and reports evidence for each candidate. See [v17/ARCHITECTURE.md](v17/ARCHITECTURE.md) and the [E01 report](v17/experiments/evaluation_reports/E01_report.md).

Known limitations:

- Polynomial candidates of several degrees can describe the same rule, so data such as 3x + 1 can end INCONCLUSIVE.
- Each run is one cycle. Hypotheses are not regenerated after the active observation, unlike v1.6.

## Running v1.7

```bash
cd v17
for t in tests/test_*.py; do PYTHONPATH=. python "$t"; done
```

## Running v1.6

Requires Python 3.8 or later.

```bash
cd v16
for t in test_*.py; do python "$t"; done
```

## v1.5 Experimental Results

| Experiment | Status |
|---|---|
| Polynomial hypothesis testing | PASS |
| Exponential hypothesis testing | PASS |
| Periodic hypothesis testing | PASS |
| Unseen prediction | PASS |
| Competing hypotheses | PASS |
| Contradiction elimination | PASS |
| Single candidate retention | PASS |
| Ambiguity preservation | PASS |
| Unknown detection | PASS |

These results demonstrate successful execution of the implemented test cases, not unrestricted mathematical intelligence.

## Architecture

The intended discovery pipeline:

1. Acquire observations.
2. Analyze mathematical relationships.
3. Generate hypotheses.
4. Select informative questions.
5. Evaluate predictions.
6. Identify contradictions.
7. Eliminate unsupported candidates.
8. Preserve unresolved ambiguity.
9. Validate against unseen observations.

## Research Principles

**Evidence before certainty:** Conclusions must be supported by observations.

**Uncertainty before invention:** The system must not invent explanations when evidence is insufficient.

**Prediction before confidence:** Hypotheses must face unseen experimental observations.

## Current Limitations

HELIOS remains an experimental prototype.

- Hypothesis families are currently bounded.
- Finite observations may support multiple explanations.
- Passing tests do not establish general mathematical intelligence.
- Independent validation and broader generalization remain necessary.

## v1.8 Research Roadmap

- Remove duplicate polynomial candidates and require a spare point before accepting a polynomial.
- Regenerate hypotheses and repeat experiments until resolved or a query limit is reached.
- Add benchmarks where eligible inputs differ in information gain.

## Research Significance

HELIOS explores connections between active learning, scientific reasoning, inductive inference, symbol grounding, mathematical discovery, and multi-agent communication.

Its long-term ambition is to investigate how computational agents can construct mathematical understanding through systematic experimentation.

## Repository

https://github.com/kemikalce/HELIOS

Current generation: v1.7  
Next proposed generation: v1.8

## License

MIT. See [LICENSE](LICENSE).

## Contributing

Contributions involving reproducible experiments, independent validation, mathematical inference, and improvements to the discovery architecture are welcome.

Research claims should be supported by documented and independently verifiable experiments.
