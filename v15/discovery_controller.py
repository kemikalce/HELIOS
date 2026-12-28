from hypothesis_engine import generate_hypotheses, predict
from hypothesis_filter import filter_hypotheses
from question_selector import select_question


def run_discovery(sender, initial_observations, holdout_inputs=(6, 7),
                  max_queries=8):

    observations = list(initial_observations)
    hypotheses = generate_hypotheses(observations)
    history = []

    if not hypotheses:
        return {"status": "UNKNOWN", "history": history}

    for _ in range(max_queries):
        if len(hypotheses) == 1:
            break

        selection = select_question(
            hypotheses,
            observed_x=[item["x"] for item in observations],
            min_x=0,
            max_x=5
        )

        if selection["status"] != "QUESTION_SELECTED":
            return {
                "status": "AMBIGUOUS",
                "remaining_hypotheses": len(hypotheses),
                "history": history
            }

        x = selection["question"]
        y = sender(x)
        result = filter_hypotheses(hypotheses, {"x": x, "y": y})

        history.append({
            "question": x,
            "answer": y,
            "candidates_before": result["candidates_before"],
            "candidates_after": result["candidates_after"]
        })

        observations.append({"x": x, "y": y})
        hypotheses = result["survivors"]

        if not hypotheses:
            return {
                "status": "UNKNOWN",
                "history": history
            }

    if len(hypotheses) != 1:
        return {
            "status": "INCONCLUSIVE",
            "remaining_hypotheses": len(hypotheses),
            "history": history
        }

    model = hypotheses[0]
    holdout_results = []

    for x in holdout_inputs:
        actual = sender(x)
        predicted = predict(model, x)

        holdout_results.append({
            "x": x,
            "predicted": str(predicted),
            "actual": actual,
            "passed": predicted == actual
        })

    passed = all(item["passed"] for item in holdout_results)

    return {
        "status": "DISCOVERED" if passed else "INCONCLUSIVE",
        "model": model,
        "training_observations": observations,
        "holdout_results": holdout_results,
        "history": history
    }
