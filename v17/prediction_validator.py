from hypothesis_engine import predict
from observation_manager import validate_observations


def validate_predictions(candidates, holdout):
    if not isinstance(candidates, (list, tuple)):
        raise TypeError("Candidates must be a list or tuple")

    holdout = validate_observations(
        holdout,
        allow_empty=True
    )

    results = []
    seen_ids = set()

    for candidate in candidates:
        if not isinstance(candidate, dict):
            raise TypeError("Each candidate must be a dictionary")

        candidate_id = candidate.get("candidate_id")

        if not isinstance(candidate_id, str) or not candidate_id:
            raise ValueError("Candidate requires a valid candidate_id")

        if candidate_id in seen_ids:
            raise ValueError(f"Duplicate candidate ID: {candidate_id}")

        seen_ids.add(candidate_id)

        if not holdout:
            results.append({
                "candidate_id": candidate_id,
                "status": "NO_HOLDOUT",
                "holdout_count": 0,
                "correct_predictions": 0,
                "incorrect_predictions": 0,
                "results": []
            })
            continue

        records = []

        for observation in holdout:
            predicted = predict(candidate, observation["x"])
            actual = observation["y"]

            records.append({
                "x": observation["x"],
                "predicted": str(predicted),
                "actual": actual,
                "correct": predicted == actual
            })

        correct = sum(item["correct"] for item in records)
        incorrect = len(records) - correct

        status = (
            "HOLDOUT_PASSED"
            if incorrect == 0
            else "HOLDOUT_FAILED"
        )

        results.append({
            "candidate_id": candidate_id,
            "status": status,
            "holdout_count": len(records),
            "correct_predictions": correct,
            "incorrect_predictions": incorrect,
            "results": records
        })

    return sorted(
        results,
        key=lambda item: item["candidate_id"]
    )
