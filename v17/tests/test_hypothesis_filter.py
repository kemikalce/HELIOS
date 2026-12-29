from hypothesis_engine import generate_hypotheses
from hypothesis_filter import evaluate_hypotheses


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


# T01: Consistent observations retain a candidate.
results = evaluate_hypotheses(
    [exponential],
    [{"x": 3, "y": 9}]
)

assert results[0]["status"] == "RETAINED"
assert len(results[0]["evidence"]) == 1
assert not results[0]["contradictions"]


# T02: Contradictory observations reject a candidate.
results = evaluate_hypotheses(
    [exponential],
    [{"x": 3, "y": 8}]
)

assert results[0]["status"] == "REJECTED"
assert len(results[0]["contradictions"]) == 1


# T03: E01 exponential trial eliminates the polynomial.
results = evaluate_hypotheses(
    [exponential, polynomial],
    [{"x": 3, "y": 9}]
)

statuses = {
    result["candidate_id"]: result["status"]
    for result in results
}

assert statuses[exponential["candidate_id"]] == "RETAINED"
assert statuses[polynomial["candidate_id"]] == "REJECTED"


# T04: E01 polynomial trial eliminates the exponential.
results = evaluate_hypotheses(
    [exponential, polynomial],
    [{"x": 3, "y": 8}]
)

statuses = {
    result["candidate_id"]: result["status"]
    for result in results
}

assert statuses[exponential["candidate_id"]] == "REJECTED"
assert statuses[polynomial["candidate_id"]] == "RETAINED"


# T05: Empty evidence leaves candidates GENERATED.
results = evaluate_hypotheses([exponential], [])

assert results[0]["status"] == "GENERATED"
assert results[0]["observations_evaluated"] == 0


# T06: Multiple observations are evaluated independently.
results = evaluate_hypotheses(
    [exponential],
    [
        {"x": 3, "y": 9},
        {"x": 4, "y": 17},
        {"x": 5, "y": 33}
    ]
)

assert results[0]["status"] == "RETAINED"
assert len(results[0]["evidence"]) == 3


# T07: A later contradiction rejects an otherwise retained candidate.
results = evaluate_hypotheses(
    [exponential],
    [
        {"x": 3, "y": 9},
        {"x": 4, "y": 17},
        {"x": 5, "y": 999}
    ]
)

assert results[0]["status"] == "REJECTED"
assert len(results[0]["evidence"]) == 2
assert len(results[0]["contradictions"]) == 1


# T08: Input candidates are not mutated.
original = dict(exponential)
evaluate_hypotheses([exponential], [{"x": 3, "y": 9}])

assert exponential == original


# T09: Candidate ordering is deterministic.
first = evaluate_hypotheses(
    [exponential, polynomial],
    [{"x": 3, "y": 9}]
)

second = evaluate_hypotheses(
    [polynomial, exponential],
    [{"x": 3, "y": 9}]
)

assert [r["candidate_id"] for r in first] == [
    r["candidate_id"] for r in second
]


# T10: Invalid observation input is rejected.
try:
    evaluate_hypotheses([exponential], [{"x": 3}])
    raise AssertionError("Invalid observation was accepted")
except ValueError:
    pass


print("HELIOS v1.7 HYPOTHESIS FILTER")
print("Consistent evidence retention: PASS")
print("Contradiction rejection: PASS")
print("E01 exponential trial: PASS")
print("E01 polynomial trial: PASS")
print("Empty evidence handling: PASS")
print("Multiple observation evaluation: PASS")
print("Later contradiction detection: PASS")
print("Input candidate immutability: PASS")
print("Deterministic ordering: PASS")
print("Invalid observation rejection: PASS")
print("All hypothesis filter tests passed.")
