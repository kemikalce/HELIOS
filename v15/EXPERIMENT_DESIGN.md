# PROJECT HELIOS v1.5
## Adaptive Hypothesis Discovery

### Objective
Develop a receiver that compares multiple mathematical model
families, eliminates inconsistent hypotheses, and selects
observations that distinguish surviving hypotheses.

### Agents

Agent A:
- Holds a private mathematical function.
- Answers numerical queries.
- Does not disclose its formula.

Agent B:
- Receives numerical observations.
- Generates candidate models from bounded model families.
- Eliminates inconsistent candidates.
- Selects informative queries.
- Tests predictions against unseen observations.
- Reports uncertainty when evidence is insufficient.

### Initial model families

1. Polynomial:
   Degree 0 through 4.

2. Exponential:
   a * b^x + c, with bounded candidate parameters.

3. Periodic:
   Repeating integer sequences with bounded periods.

### Experimental stages

1. Candidate generation.
2. Candidate elimination.
3. Adaptive query selection.
4. Hypothesis identification or ambiguity detection.
5. Independent holdout verification.

### Required statuses

DISCOVERED:
A surviving model passes the required independent tests.

AMBIGUOUS:
Multiple distinguishable hypotheses remain.

UNKNOWN:
No candidate model explains the observations.

INCONCLUSIVE:
Insufficient observations or verification evidence.

### Controls

- Test a function represented in the candidate library.
- Test a function absent from the candidate library.
- Test two models that initially produce identical observations.
- Test whether adaptive queries distinguish competing models.
- Test whether incorrect predictions trigger rejection.

### Scientific limitations

The receiver searches only the declared model families
and parameter ranges. It cannot discover arbitrary functions.

A model fitting observed values does not prove that it
is the sender's true underlying function.

Independent holdout predictions are required before
claiming successful discovery.
