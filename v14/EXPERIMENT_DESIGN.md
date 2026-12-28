# PROJECT HELIOS v1.4
## Open-Ended Mathematical Discovery

### Objective
Develop a receiver that constructs polynomial models from
observations rather than selecting from a predefined hypothesis library.

### Agent A
- Holds a private mathematical function.
- Responds to numerical input queries.
- Does not disclose its formula.

### Agent B
- Receives input-output observations.
- Constructs a polynomial model using finite differences.
- Infers the polynomial degree and coefficients.
- Predicts unseen values.
- Requests independent verification.

### Experimental controls
1. Test a polynomial absent from the v1.3 hypothesis library.
2. Withhold selected input values from training.
3. Test predictions against the sender.
4. Record incorrect predictions.
5. Reject models that fail verification.

### Success criteria
- Correctly reconstruct the tested polynomial within the
  declared degree limit.
- Correctly predict at least three unseen inputs.
- Record all observations and predictions.
- Return INCONCLUSIVE when evidence is insufficient.

### Limitations
Polynomial reconstruction is not unrestricted mathematical
intelligence. The method operates within a defined model family.
