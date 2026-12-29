from observation_manager import (
    validate_observations,
    partition_observations
)


# T01: Valid observations are sorted deterministically.
result = validate_observations([
    {"x": 5, "y": 12},
    {"x": 0, "y": 2},
    {"x": 2, "y": 5}
])

assert result == [
    {"x": 0, "y": 2},
    {"x": 2, "y": 5},
    {"x": 5, "y": 12}
]


# T02: Non-consecutive inputs are accepted.
assert len(result) == 3


# T03: Duplicate inputs are rejected.
try:
    validate_observations([
        {"x": 1, "y": 2},
        {"x": 1, "y": 3}
    ])
    raise AssertionError("Duplicate input was accepted")
except ValueError:
    pass


# T04: Missing fields are rejected.
try:
    validate_observations([{"x": 1}])
    raise AssertionError("Missing output was accepted")
except ValueError:
    pass


# T05: Non-integer values are rejected.
try:
    validate_observations([{"x": 1.5, "y": 2}])
    raise AssertionError("Non-integer input was accepted")
except TypeError:
    pass


# T06: Empty training data is rejected.
try:
    validate_observations([])
    raise AssertionError("Empty training data was accepted")
except ValueError:
    pass


# T07: Empty optional partitions are accepted.
partitions = partition_observations(
    [{"x": 0, "y": 2}],
    active=[],
    holdout=[]
)

assert partitions["training"] == [{"x": 0, "y": 2}]
assert partitions["active"] == []
assert partitions["holdout"] == []


# T08: Dataset separation is enforced.
partitions = partition_observations(
    [{"x": 0, "y": 2}, {"x": 1, "y": 3}],
    [{"x": 3, "y": 8}],
    [{"x": 4, "y": 12}]
)

assert partitions["training"][0]["x"] == 0
assert partitions["active"][0]["x"] == 3
assert partitions["holdout"][0]["x"] == 4


# T09: Cross-partition leakage is rejected.
try:
    partition_observations(
        [{"x": 0, "y": 2}],
        [{"x": 0, "y": 2}],
        []
    )
    raise AssertionError("Cross-partition overlap was accepted")
except ValueError:
    pass


print("HELIOS v1.7 OBSERVATION MANAGER")
print("Deterministic ordering: PASS")
print("Non-consecutive inputs: PASS")
print("Duplicate detection: PASS")
print("Required fields: PASS")
print("Integer validation: PASS")
print("Empty training rejection: PASS")
print("Optional empty partitions: PASS")
print("Dataset separation: PASS")
print("Cross-partition leakage prevention: PASS")
print("All observation manager tests passed.")
