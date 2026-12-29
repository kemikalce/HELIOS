from hypothesis_engine import generate_hypotheses, predict


def supported(model, count):
    # a polynomial needs one point beyond those required to fit it
    return (model["family"] != "polynomial"
            or count > len(model["coefficients"]))


def run_discovery(sender, initial_observations, holdout_inputs=(6, 7),
                  max_queries=8):
    observations = sorted(initial_observations, key=lambda o: o["x"])
    history = []

    while True:
        # regenerate from ALL observations every round
        hypotheses = generate_hypotheses(observations)
        count = len(observations)

        if len(hypotheses) == 1 and supported(hypotheses[0], count):
            break
        if len(history) == max_queries:
            status = "INCONCLUSIVE" if hypotheses else "UNKNOWN"
            return {"status": status, "history": history}

        x = observations[-1]["x"] + 1
        y = sender(x)
        observations.append({"x": x, "y": y})
        history.append({"question": x, "answer": y})

    model = hypotheses[0]
    last = observations[-1]["x"]
    if min(holdout_inputs) <= last:
        holdout_inputs = (last + 1, last + 2)

    results = []
    for x in holdout_inputs:
        actual = sender(x)
        predicted = predict(model, x)
        results.append({"x": x, "predicted": str(predicted),
                        "actual": actual, "passed": predicted == actual})

    passed = all(r["passed"] for r in results)
    return {"status": "DISCOVERED" if passed else "INCONCLUSIVE",
            "model": model, "training_observations": observations,
            "holdout_results": results, "history": history}
