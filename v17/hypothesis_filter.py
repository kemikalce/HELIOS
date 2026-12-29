from copy import deepcopy

from hypothesis_engine import predict
from observation_manager import validate_observations


def evaluate_hypotheses(candidates, observations):
    observations = validate_observations(
        observations,
        allow_empty=True
    )

    results = []

    for candidate in candidates:
        model = deepcopy(candidate)
        evidence = []
        contradictions = []

        for observation in observations:
            x = observation["x"]
            actual = observation["y"]
            predicted = predict(model, x)

            record = {
                "x": x,
                "predicted": str(predicted),
                "actual": actual
            }

            if predicted == actual:
                evidence.append(record)
            else:
                contradictions.append(record)

        if contradictions:
            status = "REJECTED"
        elif evidence:
            status = "RETAINED"
        else:
            status = "GENERATED"

        results.append({
            "candidate_id": model["candidate_id"],
            "model": model,
            "status": status,
            "evidence": evidence,
            "contradictions": contradictions,
            "observations_evaluated": len(observations)
        })

    return sorted(
        results,
        key=lambda result: result["candidate_id"]
    )
