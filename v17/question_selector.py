from collections import defaultdict
from math import log2

from hypothesis_engine import predict


def entropy(counts):
    total = sum(counts)

    if total == 0:
        return 0.0

    return -sum(
        (count / total) * log2(count / total)
        for count in counts
        if count > 0
    )


def select_question(candidates, eligible_inputs):
    candidates = list(candidates)
    eligible_inputs = list(eligible_inputs)

    if not candidates:
        return None

    if not eligible_inputs:
        raise ValueError("At least one eligible input is required")

    if any(
        isinstance(x, bool) or not isinstance(x, int)
        for x in eligible_inputs
    ):
        raise TypeError("Eligible inputs must be integers")

    if len(set(eligible_inputs)) != len(eligible_inputs):
        raise ValueError("Eligible inputs must be unique")

    scored = []

    for x in sorted(eligible_inputs):
        predictions = [
            predict(candidate, x)
            for candidate in candidates
        ]

        groups = defaultdict(list)

        for candidate, value in zip(candidates, predictions):
            groups[value].append(candidate["candidate_id"])

        score = entropy([len(group) for group in groups.values()])

        partitions = [
            {
                "prediction": str(value),
                "candidate_ids": sorted(candidate_ids),
                "count": len(candidate_ids)
            }
            for value, candidate_ids in sorted(
                groups.items(),
                key=lambda item: str(item[0])
            )
        ]

        scored.append({
            "input": x,
            "information_gain_bits": score,
            "partitions": partitions,
            "distinct_predictions": len(groups),
            "candidate_count": len(candidates)
        })

    # Highest information gain first; smallest input breaks ties.
    selected = min(
        scored,
        key=lambda item: (
            -item["information_gain_bits"],
            item["input"]
        )
    )

    return {
        "selected_input": selected["input"],
        "information_gain_bits": selected["information_gain_bits"],
        "partitions": selected["partitions"],
        "candidate_count": len(candidates),
        "scores": scored,
        "tie_break_rule": "smallest eligible input"
    }
