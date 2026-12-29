from discovery_controller import run_discovery


training = [
    {"x": 0, "y": 2},
    {"x": 1, "y": 3},
    {"x": 2, "y": 5}
]

eligible = range(3, 9)


# T01: Without active data, the controller waits for an experiment.
result = run_discovery(training, eligible)

assert result["status"] == "AWAITING_EXPERIMENT"
assert result["selected_input"] == 3


# T02: Exponential trial discovers the exponential candidate.
result = run_discovery(
    training,
    eligible,
    active_observations=[{"x": 3, "y": 9}],
    holdout_observations=[
        {"x": 4, "y": 17},
        {"x": 5, "y": 33}
    ]
)

assert result["status"] == "DISCOVERED"
assert result["selected_input"] == 3
assert len(result["surviving_candidate_ids"]) == 1
assert result["holdout_evaluation"][0]["status"] == "HOLDOUT_PASSED"


# T03: Polynomial trial discovers the polynomial candidate.
result = run_discovery(
    training,
    eligible,
    active_observations=[{"x": 3, "y": 8}],
    holdout_observations=[
        {"x": 4, "y": 12},
        {"x": 5, "y": 17}
    ]
)

assert result["status"] == "DISCOVERED"
assert len(result["surviving_candidate_ids"]) == 1
assert result["holdout_evaluation"][0]["status"] == "HOLDOUT_PASSED"


# T04: Holdout failure prevents discovery.
result = run_discovery(
    training,
    eligible,
    active_observations=[{"x": 3, "y": 9}],
    holdout_observations=[
        {"x": 4, "y": 999}
    ]
)

assert result["status"] == "INCONCLUSIVE"
assert result["holdout_evaluation"][0]["status"] == "HOLDOUT_FAILED"


# T05: Missing holdout data prevents discovery.
result = run_discovery(
    training,
    eligible,
    active_observations=[{"x": 3, "y": 9}]
)

assert result["status"] == "INCONCLUSIVE"
assert result["holdout_evaluation"] == []


# T06: Active observations must include the selected input.
try:
    run_discovery(
        training,
        eligible,
        active_observations=[{"x": 4, "y": 17}],
        holdout_observations=[{"x": 5, "y": 33}]
    )
    raise AssertionError("Incorrect active input was accepted")
except ValueError:
    pass


# T07: Contradictory active observation leaves no candidate.
result = run_discovery(
    training,
    eligible,
    active_observations=[{"x": 3, "y": 999}],
    holdout_observations=[{"x": 4, "y": 17}]
)

assert result["status"] == "INCONCLUSIVE"
assert result["surviving_candidate_ids"] == []


# T08: Holdout inputs cannot overlap training or active inputs.
try:
    run_discovery(
        training,
        eligible,
        active_observations=[{"x": 3, "y": 9}],
        holdout_observations=[{"x": 3, "y": 9}]
    )
    raise AssertionError("Overlapping partitions were accepted")
except ValueError:
    pass


# T09: Holdout values do not influence experiment selection.
first = run_discovery(
    training,
    eligible,
    holdout_observations=[
        {"x": 4, "y": 17},
        {"x": 5, "y": 33}
    ]
)

second = run_discovery(
    training,
    eligible,
    holdout_observations=[
        {"x": 4, "y": 999},
        {"x": 5, "y": -100}
    ]
)

assert first["selected_input"] == second["selected_input"] == 3
assert first["selection"]["scores"] == second["selection"]["scores"]


# T10: Active data does not change the selected input.
result = run_discovery(
    training,
    eligible,
    active_observations=[{"x": 3, "y": 9}],
    holdout_observations=[
        {"x": 4, "y": 17},
        {"x": 5, "y": 33}
    ]
)

assert result["selected_input"] == 3


# T11: Non-consecutive partitions remain supported.
result = run_discovery(
    [
        {"x": 0, "y": 2},
        {"x": 2, "y": 5},
        {"x": 5, "y": 33}
    ],
    [6, 7, 8],
    active_observations=[{"x": 6, "y": 65}],
    holdout_observations=[{"x": 7, "y": 129}]
)

assert result["selected_input"] in [6, 7, 8]


# T12: Invalid overlapping training and active inputs are rejected.
try:
    run_discovery(
        training,
        eligible,
        active_observations=[{"x": 2, "y": 5}],
        holdout_observations=[{"x": 4, "y": 17}]
    )
    raise AssertionError("Overlapping training and active data accepted")
except ValueError:
    pass



# T13: Standardized response schema across controller outcomes.
required_fields = {
    "status",
    "reason",
    "selected_input",
    "candidate_count",
    "candidates",
    "active_evaluation",
    "evidence_evaluation",
    "holdout_evaluation",
    "surviving_candidate_ids"
}

def check_schema(result):
    assert required_fields.issubset(result.keys())
    assert isinstance(result["surviving_candidate_ids"], list)
    candidate_ids = {
        candidate["candidate_id"] for candidate in result["candidates"]
    }
    assert set(result["surviving_candidate_ids"]).issubset(candidate_ids)

schema_awaiting = run_discovery(training, eligible)
check_schema(schema_awaiting)
assert schema_awaiting["surviving_candidate_ids"] == [
    candidate["candidate_id"] for candidate in schema_awaiting["candidates"]
]

schema_discovered = run_discovery(
    training,
    eligible,
    active_observations=[{"x": 3, "y": 9}],
    holdout_observations=[
        {"x": 4, "y": 17},
        {"x": 5, "y": 33}
    ]
)
check_schema(schema_discovered)
assert len(schema_discovered["surviving_candidate_ids"]) == 1

schema_missing_holdout = run_discovery(
    training,
    eligible,
    active_observations=[{"x": 3, "y": 9}]
)
check_schema(schema_missing_holdout)
assert len(schema_missing_holdout["surviving_candidate_ids"]) == 1

schema_contradictory = run_discovery(
    training,
    eligible,
    active_observations=[{"x": 3, "y": 999}],
    holdout_observations=[{"x": 4, "y": 17}]
)
check_schema(schema_contradictory)
assert schema_contradictory["surviving_candidate_ids"] == []

schema_failed_holdout = run_discovery(
    training,
    eligible,
    active_observations=[{"x": 3, "y": 9}],
    holdout_observations=[{"x": 4, "y": 999}]
)
check_schema(schema_failed_holdout)
assert len(schema_failed_holdout["surviving_candidate_ids"]) == 1

print("Standardized response schema: PASS")
print("Survivor ID consistency: PASS")

print("HELIOS v1.7 DISCOVERY CONTROLLER")
print("Awaiting experiment state: PASS")
print("Exponential E01 discovery: PASS")
print("Polynomial E01 discovery: PASS")
print("Holdout failure protection: PASS")
print("Missing holdout protection: PASS")
print("Selected input enforcement: PASS")
print("Contradictory active evidence: PASS")
print("Partition isolation: PASS")
print("Holdout selection isolation: PASS")
print("Active selection isolation: PASS")
print("Non-consecutive input handling: PASS")
print("Training-active separation: PASS")
print("All discovery controller tests passed.")
