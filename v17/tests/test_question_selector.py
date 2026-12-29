from hypothesis_engine import generate_hypotheses
from question_selector import select_question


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

competing = [exponential, polynomial]


# T01: E01 selects the smallest eligible input.
result = select_question(competing, range(3, 9))

assert result["selected_input"] == 3


# T02: Both E01 candidates are separated at x=3.
assert result["partitions"]
assert len(result["partitions"]) == 2


# T03: Information gain is exactly one bit within tolerance.
assert abs(result["information_gain_bits"] - 1.0) < 1e-10


# T04: All E01 eligible inputs have one bit of information gain.
assert all(
    abs(score["information_gain_bits"] - 1.0) < 1e-10
    for score in result["scores"]
)


# T05: Tie-breaking is deterministic regardless of input order.
reversed_result = select_question(competing, [8, 6, 4, 3, 7, 5])

assert reversed_result["selected_input"] == 3


# T06: A non-discriminating input has zero information gain.
# Both models predict 2 at x=0.
result = select_question(competing, [0])

assert result["selected_input"] == 0
assert abs(result["information_gain_bits"]) < 1e-10


# T07: Unequal partitions are scored by entropy.
# The quadratic predicts 8 at x=3.
# A separately generated linear candidate also predicts 8.
# The exponential candidate predicts 9.
linear_models = generate_hypotheses([
    {"x": 0, "y": 2},
    {"x": 1, "y": 4}
])

linear = next(
    model for model in linear_models
    if model["family"] == "polynomial"
    and model["degree"] == 1
)

three_candidates = [exponential, polynomial, linear]

result = select_question(three_candidates, [3])

assert result["candidate_count"] == 3
assert len(result["partitions"]) == 2
assert sorted(p["count"] for p in result["partitions"]) == [1, 2]

expected_gain = -(
    (2/3) * __import__("math").log2(2/3)
    + (1/3) * __import__("math").log2(1/3)
)

assert abs(
    result["information_gain_bits"] - expected_gain
) < 1e-10


# T08: No candidates returns None.
assert select_question([], [3, 4]) is None


# T09: Empty eligible inputs are rejected.
try:
    select_question(competing, [])
    raise AssertionError("Empty eligible inputs were accepted")
except ValueError:
    pass


# T10: Boolean eligible inputs are rejected.
try:
    select_question(competing, [True])
    raise AssertionError("Boolean input was accepted")
except TypeError:
    pass


# T11: Duplicate eligible inputs are rejected.
try:
    select_question(competing, [3, 3])
    raise AssertionError("Duplicate inputs were accepted")
except ValueError:
    pass


# T12: Candidate inputs are not mutated.
before = [dict(model) for model in competing]
select_question(competing, [3, 4, 5])

assert competing == before


print("HELIOS v1.7 QUESTION SELECTOR")
print("E01 smallest-input selection: PASS")
print("E01 prediction separation: PASS")
print("One-bit information gain: PASS")
print("Equal-score verification: PASS")
print("Deterministic tie-breaking: PASS")
print("Non-discriminating input: PASS")
print("Unequal candidate partition: PASS")
print("Empty candidate handling: PASS")
print("Empty input rejection: PASS")
print("Boolean input rejection: PASS")
print("Duplicate input rejection: PASS")
print("Candidate immutability: PASS")
print("All question selector tests passed.")
