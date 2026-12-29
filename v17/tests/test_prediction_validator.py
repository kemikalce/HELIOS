from hypothesis_engine import generate_hypotheses
from prediction_validator import validate_predictions


training = [
    {"x": 0, "y": 2},
    {"x": 1, "y": 3},
    {"x": 2, "y": 5}
]

candidates = generate_hypotheses(training)

exponential = next(
    model for model in candidates
    if model["family"] == "exponential"
    and model["amplitude"] == 1
    and model["base"] == 2
    and model["offset"] == 1
)

polynomial = next(
    model for model in candidates
    if model["family"] == "polynomial"
    and model["degree"] == 2
)


# T01: Correct exponential holdout passes.
result = validate_predictions(
    [exponential],
    [{"x": 3, "y": 9}, {"x": 4, "y": 17}]
)[0]

assert result["status"] == "HOLDOUT_PASSED"
assert result["correct_predictions"] == 2
assert result["incorrect_predictions"] == 0


# T02: Correct polynomial holdout passes.
result = validate_predictions(
    [polynomial],
    [{"x": 3, "y": 8}, {"x": 4, "y": 12}]
)[0]

assert result["status"] == "HOLDOUT_PASSED"


# T03: Incorrect holdout prediction fails.
result = validate_predictions(
    [exponential],
    [{"x": 3, "y": 8}]
)[0]

assert result["status"] == "HOLDOUT_FAILED"
assert result["incorrect_predictions"] == 1


# T04: Mixed holdout results fail overall.
result = validate_predictions(
    [exponential],
    [{"x": 3, "y": 9}, {"x": 4, "y": 999}]
)[0]

assert result["status"] == "HOLDOUT_FAILED"
assert result["correct_predictions"] == 1
assert result["incorrect_predictions"] == 1


# T05: Empty holdout is not treated as success.
result = validate_predictions([exponential], [])[0]

assert result["status"] == "NO_HOLDOUT"
assert result["holdout_count"] == 0


# T06: Both E01 oracle outcomes are distinguished.
results = validate_predictions(
    [exponential, polynomial],
    [{"x": 3, "y": 9}]
)

statuses = {
    item["candidate_id"]: item["status"]
    for item in results
}

assert statuses[exponential["candidate_id"]] == "HOLDOUT_PASSED"
assert statuses[polynomial["candidate_id"]] == "HOLDOUT_FAILED"


# T07: Multiple holdout observations are checked.
result = validate_predictions(
    [exponential],
    [
        {"x": 3, "y": 9},
        {"x": 4, "y": 17},
        {"x": 5, "y": 33},
        {"x": 6, "y": 65}
    ]
)[0]

assert result["holdout_count"] == 4
assert result["correct_predictions"] == 4


# T08: Duplicate candidate IDs are rejected.
try:
    validate_predictions([exponential, exponential], [{"x": 3, "y": 9}])
    raise AssertionError("Duplicate candidate IDs were accepted")
except ValueError:
    pass


# T09: Duplicate holdout inputs are rejected.
try:
    validate_predictions(
        [exponential],
        [{"x": 3, "y": 9}, {"x": 3, "y": 9}]
    )
    raise AssertionError("Duplicate holdout inputs were accepted")
except ValueError:
    pass


# T10: Boolean holdout values are rejected.
try:
    validate_predictions([exponential], [{"x": True, "y": 9}])
    raise AssertionError("Boolean holdout input was accepted")
except TypeError:
    pass


# T11: Candidate input is not mutated.
original = dict(exponential)

validate_predictions(
    [exponential],
    [{"x": 3, "y": 9}]
)

assert exponential == original


# T12: Deterministic output ordering.
results = validate_predictions(
    [polynomial, exponential],
    [{"x": 3, "y": 9}]
)

assert [item["candidate_id"] for item in results] == sorted([
    exponential["candidate_id"],
    polynomial["candidate_id"]
])


print("HELIOS v1.7 PREDICTION VALIDATOR")
print("Exponential holdout pass: PASS")
print("Polynomial holdout pass: PASS")
print("Incorrect prediction failure: PASS")
print("Mixed holdout failure: PASS")
print("Empty holdout handling: PASS")
print("E01 candidate discrimination: PASS")
print("Multiple holdout observations: PASS")
print("Duplicate candidate rejection: PASS")
print("Duplicate holdout input rejection: PASS")
print("Boolean input rejection: PASS")
print("Candidate immutability: PASS")
print("Deterministic output ordering: PASS")
print("All prediction validator tests passed.")
