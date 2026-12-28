from hypothesis_engine import generate_hypotheses
from question_selector import select_question

training = [
    {"x": 0, "y": 2},
    {"x": 1, "y": 3}
]

hypotheses = generate_hypotheses(training)

result = select_question(hypotheses, observed_x=[0, 1])

assert result["status"] == "QUESTION_SELECTED"
assert result["question"] not in [0, 1]
assert result["distinct_predictions"] >= 2

identical_models = [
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

no_question = select_question(
    identical_models,
    observed_x=[0, 1]
)

assert no_question["status"] == "NO_DISCRIMINATING_QUESTION"
assert no_question["question"] is None

insufficient = select_question(
    [identical_models[0]],
    observed_x=[0, 1]
)

assert insufficient["status"] == "INSUFFICIENT_HYPOTHESES"

print("HELIOS v1.5 ADAPTIVE QUESTION SELECTION")
print("Distinguishing input selection: PASS")
print("Previously observed inputs excluded: PASS")
print("No-discrimination detection: PASS")
print("Insufficient-hypothesis detection: PASS")
print("All tests passed.")
print()
print("Selected question:", result["question"])
print("Prediction groups:", result["prediction_groups"])
