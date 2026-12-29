from hypothesis_engine import generate_hypotheses
from hypothesis_filter import evaluate_hypotheses
from evidence_evaluator import evaluate_evidence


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


# T01: Fully consistent evidence is SUPPORTED.
filtered = evaluate_hypotheses(
    [exponential],
    [{"x": 3, "y": 9}, {"x": 4, "y": 17}]
)

result = evaluate_evidence(filtered)[0]

assert result["status"] == "SUPPORTED"
assert result["support_count"] == 2
assert result["contradiction_count"] == 0
assert result["consistency_ratio"] == 1.0


# T02: Fully contradictory evidence is REJECTED.
filtered = evaluate_hypotheses(
    [exponential],
    [{"x": 3, "y": 8}, {"x": 4, "y": 12}]
)

result = evaluate_evidence(filtered)[0]

assert result["status"] == "REJECTED"
assert result["support_count"] == 0
assert result["contradiction_count"] == 2
assert result["consistency_ratio"] == 0.0


# T03: Mixed evidence is CHALLENGED.
filtered = evaluate_hypotheses(
    [exponential],
    [{"x": 3, "y": 9}, {"x": 4, "y": 999}]
)

result = evaluate_evidence(filtered)[0]

assert result["status"] == "CHALLENGED"
assert result["support_count"] == 1
assert result["contradiction_count"] == 1
assert result["consistency_ratio"] == 0.5


# T04: No observations means UNTESTED.
filtered = evaluate_hypotheses([exponential], [])
result = evaluate_evidence(filtered)[0]

assert result["status"] == "UNTESTED"
assert result["consistency_ratio"] is None


# T05: Both E01 trial outcomes are evaluated correctly.
filtered = evaluate_hypotheses(
    [exponential, polynomial],
    [{"x": 3, "y": 9}]
)

results = evaluate_evidence(filtered)
statuses = {
    item["candidate_id"]: item["status"]
    for item in results
}

assert statuses[exponential["candidate_id"]] == "SUPPORTED"
assert statuses[polynomial["candidate_id"]] == "REJECTED"


# T06: Consistency ratio is explicitly not a probability.
assert "not a probability" in result["interpretation"].lower()


# T07: Duplicate candidate IDs are rejected.
try:
    evaluate_evidence([
        {
            "candidate_id": "H-1",
            "evidence": [],
            "contradictions": [],
            "observations_evaluated": 0
        },
        {
            "candidate_id": "H-1",
            "evidence": [],
            "contradictions": [],
            "observations_evaluated": 0
        }
    ])
    raise AssertionError("Duplicate IDs were accepted")
except ValueError:
    pass


# T08: Inconsistent evidence totals are rejected.
try:
    evaluate_evidence([{
        "candidate_id": "H-2",
        "evidence": [{"x": 1}],
        "contradictions": [],
        "observations_evaluated": 2
    }])
    raise AssertionError("Inconsistent totals were accepted")
except ValueError:
    pass


# T09: Invalid observation counts are rejected.
try:
    evaluate_evidence([{
        "candidate_id": "H-3",
        "evidence": [],
        "contradictions": [],
        "observations_evaluated": True
    }])
    raise AssertionError("Boolean count was accepted")
except ValueError:
    pass


# T10: Deterministic output ordering.
sample = [
    {
        "candidate_id": "H-B",
        "evidence": [],
        "contradictions": [],
        "observations_evaluated": 0
    },
    {
        "candidate_id": "H-A",
        "evidence": [],
        "contradictions": [],
        "observations_evaluated": 0
    }
]

results = evaluate_evidence(sample)
assert [item["candidate_id"] for item in results] == ["H-A", "H-B"]


print("HELIOS v1.7 EVIDENCE EVALUATOR")
print("Consistent evidence classification: PASS")
print("Contradictory evidence classification: PASS")
print("Mixed evidence classification: PASS")
print("Untested candidate classification: PASS")
print("E01 trial evaluation: PASS")
print("Non-probabilistic interpretation: PASS")
print("Duplicate candidate rejection: PASS")
print("Evidence total validation: PASS")
print("Observation count validation: PASS")
print("Deterministic ordering: PASS")
print("All evidence evaluator tests passed.")
