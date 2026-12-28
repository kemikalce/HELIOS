from hypothesis_engine import generate_hypotheses, predict
from hypothesis_filter import filter_hypotheses


# Two observations permit competing explanations:
# y = x + 2 and y = 2^x + 1 both fit x=0 and x=1.
training = [
    {"x": 0, "y": 2},
    {"x": 1, "y": 3}
]

candidates = generate_hypotheses(training)

assert len(candidates) >= 2

families = {model["family"] for model in candidates}
assert "polynomial" in families
assert "exponential" in families

# New observation eliminates the linear polynomial.
result = filter_hypotheses(
    candidates,
    {"x": 2, "y": 5}
)

assert result["candidates_after"] < result["candidates_before"]
assert result["status"] == "SINGLE_CANDIDATE_REMAINS"

# The remaining candidates must predict the observed value.
assert all(
    predict(model, 2) == 5
    for model in result["survivors"]
)

# A contradictory observation must eliminate every candidate.
rejected = filter_hypotheses(
    candidates,
    {"x": 2, "y": 100}
)

assert rejected["status"] == "UNKNOWN"
assert rejected["candidates_after"] == 0

# Multiple surviving explanations must remain ambiguous.
ambiguous_models = [
    {
        "family": "polynomial",
        "degree": 1,
        "origin": 0,
        "coefficients": ["2", "1"]
    },
    {
        "family": "polynomial",
        "degree": 2,
        "origin": 0,
        "coefficients": ["2", "1", "0"]
    }
]

ambiguous = filter_hypotheses(
    ambiguous_models,
    {"x": 2, "y": 4}
)

assert ambiguous["status"] == "AMBIGUOUS"
assert ambiguous["candidates_after"] == 2

print("HELIOS v1.5 HYPOTHESIS ELIMINATION")
print("Competing hypotheses: PASS")
print("Contradiction elimination: PASS")
print("Single candidate retention: PASS")
print("Ambiguity preservation: PASS")
print("Unknown detection: PASS")
print("All tests passed.")
