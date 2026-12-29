from observation_manager import partition_observations
from hypothesis_engine import generate_hypotheses
from hypothesis_filter import evaluate_hypotheses
from question_selector import select_question
from evidence_evaluator import evaluate_evidence
from prediction_validator import validate_predictions


def run_discovery(
    training_observations,
    eligible_inputs,
    active_observations=None,
    holdout_observations=None
):
    """
    Run one controlled discovery cycle.

    Information flow:
    1. Generate candidates from training observations.
    2. Select an experiment using training-derived candidates.
    3. Evaluate active observations against those candidates.
    4. Only then validate surviving candidates against holdout data.

    Holdout observations never influence generation or selection.
    """

    partitions = partition_observations(
        training_observations,
        active_observations,
        holdout_observations
    )

    training = partitions["training"]
    active = partitions["active"]
    holdout = partitions["holdout"]

    candidates = generate_hypotheses(training)

    if not candidates:
        return {
            "status": "UNKNOWN",
            "reason": "No supported candidate explanations were generated.",
            "selected_input": None,
            "candidate_count": 0,
            "candidates": [],
            "active_evaluation": [],
            "evidence_evaluation": [],
            "holdout_evaluation": [],
            "surviving_candidate_ids": []
        }

    selection = select_question(candidates, eligible_inputs)

    if selection is None:
        return {
            "status": "UNKNOWN",
            "reason": "No candidate explanations available for selection.",
            "selected_input": None,
            "candidate_count": len(candidates),
            "candidates": candidates,
            "active_evaluation": [],
            "evidence_evaluation": [],
            "holdout_evaluation": [],
            "surviving_candidate_ids": [
                candidate["candidate_id"] for candidate in candidates
            ]
        }

    base_result = {
        "selected_input": selection["selected_input"],
        "selection": selection,
        "candidate_count": len(candidates),
        "candidates": candidates
    }

    if not active:
        return {
            **base_result,
            "status": "AWAITING_EXPERIMENT",
            "reason": (
                "An informative input was selected. "
                "The system is waiting for its observed result."
            ),
            "active_evaluation": [],
            "evidence_evaluation": [],
            "holdout_evaluation": [],
            "surviving_candidate_ids": [
                candidate["candidate_id"] for candidate in candidates
            ]
        }

    if not any(
        item["x"] == selection["selected_input"]
        for item in active
    ):
        raise ValueError(
            "Active observations must include the selected experiment input"
        )

    active_evaluation = evaluate_hypotheses(
        candidates,
        active
    )

    evidence_evaluation = evaluate_evidence(
        active_evaluation
    )

    surviving_ids = {
        item["candidate_id"]
        for item in active_evaluation
        if item["status"] != "REJECTED"
    }

    survivors = [
        candidate
        for candidate in candidates
        if candidate["candidate_id"] in surviving_ids
    ]

    if not survivors:
        return {
            **base_result,
            "status": "INCONCLUSIVE",
            "reason": (
                "All generated candidates were contradicted "
                "by the active observations."
            ),
            "active_evaluation": active_evaluation,
            "evidence_evaluation": evidence_evaluation,
            "holdout_evaluation": [],
            "surviving_candidate_ids": []
        }

    if len(survivors) > 1:
        return {
            **base_result,
            "status": "INCONCLUSIVE",
            "reason": (
                "Multiple candidates remain after active evaluation."
            ),
            "active_evaluation": active_evaluation,
            "evidence_evaluation": evidence_evaluation,
            "holdout_evaluation": [],
            "surviving_candidate_ids": [
                candidate["candidate_id"] for candidate in survivors
            ]
        }

    # Holdout data is accessed only after active filtering.
    if not holdout:
        return {
            **base_result,
            "status": "INCONCLUSIVE",
            "reason": (
                "One candidate remains, but no holdout observations "
                "are available for independent validation."
            ),
            "active_evaluation": active_evaluation,
            "evidence_evaluation": evidence_evaluation,
            "holdout_evaluation": [],
            "surviving_candidate_ids": [
                candidate["candidate_id"] for candidate in survivors
            ]
        }

    holdout_evaluation = validate_predictions(
        survivors,
        holdout
    )

    validation = holdout_evaluation[0]

    if validation["status"] == "HOLDOUT_PASSED":
        status = "DISCOVERED"
        reason = (
            "One candidate survived active evaluation and correctly "
            "predicted every supplied holdout observation."
        )
    else:
        status = "INCONCLUSIVE"
        reason = (
            "The surviving candidate failed independent holdout "
            "validation."
        )

    return {
        **base_result,
        "status": status,
        "reason": reason,
        "active_evaluation": active_evaluation,
        "evidence_evaluation": evidence_evaluation,
        "holdout_evaluation": holdout_evaluation,
        "surviving_candidate_ids": [
            candidate["candidate_id"]
            for candidate in survivors
        ]
    }
