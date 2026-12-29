from collections import Counter
from math import log2
from hypothesis_engine import predict


def select_question(hypotheses, observed_x, min_x=0, max_x=20):
    observed = {int(x) for x in observed_x}

    if len(hypotheses) < 2:
        return {
            "status": "INSUFFICIENT_HYPOTHESES",
            "question": None
        }

    candidates = []

    for x in range(min_x, max_x + 1):
        if x in observed:
            continue

        predictions = [str(predict(model, x)) for model in hypotheses]
        groups = Counter(predictions)

        if len(groups) < 2:
            continue

        total = len(predictions)
        entropy = -sum(
            (count / total) * log2(count / total)
            for count in groups.values()
        )

        score = (
            len(groups),
            entropy,
            -max(groups.values()),
            -x
        )

        candidates.append((score, x, groups))

    if not candidates:
        return {
            "status": "NO_DISCRIMINATING_QUESTION",
            "question": None
        }

    _, best_x, groups = max(candidates, key=lambda item: item[0])

    return {
        "status": "QUESTION_SELECTED",
        "question": best_x,
        "distinct_predictions": len(groups),
        "prediction_groups": dict(groups),
        "hypotheses_considered": len(hypotheses)
    }
