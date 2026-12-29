from hypothesis_engine import predict


def filter_hypotheses(hypotheses, observation):
    x = int(observation["x"])
    actual = int(observation["y"])

    survivors = []
    eliminated = []

    for model in hypotheses:
        predicted = predict(model, x)

        record = {
            "family": model["family"],
            "predicted": str(predicted),
            "actual": actual
        }

        if predicted == actual:
            survivors.append(model)
        else:
            eliminated.append(record)

    if not survivors:
        status = "UNKNOWN"
    elif len(survivors) == 1:
        status = "SINGLE_CANDIDATE_REMAINS"
    else:
        status = "AMBIGUOUS"

    return {
        "status": status,
        "observation": {"x": x, "y": actual},
        "candidates_before": len(hypotheses),
        "candidates_after": len(survivors),
        "eliminated": eliminated,
        "survivors": survivors
    }
