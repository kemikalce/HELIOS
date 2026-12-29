def evaluate_evidence(filter_results):
    if not isinstance(filter_results, (list, tuple)):
        raise TypeError("Filter results must be a list or tuple")

    evaluations = []

    seen_ids = set()

    for result in filter_results:
        if not isinstance(result, dict):
            raise TypeError("Each filter result must be a dictionary")

        required = {
            "candidate_id",
            "evidence",
            "contradictions",
            "observations_evaluated"
        }

        if not required.issubset(result):
            raise ValueError("Filter result is missing required fields")

        candidate_id = result["candidate_id"]

        if not isinstance(candidate_id, str) or not candidate_id:
            raise ValueError("Candidate ID must be a non-empty string")

        if candidate_id in seen_ids:
            raise ValueError(f"Duplicate candidate ID: {candidate_id}")

        seen_ids.add(candidate_id)

        evidence = result["evidence"]
        contradictions = result["contradictions"]
        evaluated = result["observations_evaluated"]

        if not isinstance(evidence, list):
            raise TypeError("Evidence must be a list")

        if not isinstance(contradictions, list):
            raise TypeError("Contradictions must be a list")

        if (
            isinstance(evaluated, bool)
            or not isinstance(evaluated, int)
            or evaluated < 0
        ):
            raise ValueError("Observation count must be a non-negative integer")

        support_count = len(evidence)
        contradiction_count = len(contradictions)

        if support_count + contradiction_count != evaluated:
            raise ValueError(
                "Evidence and contradiction counts must equal "
                "observations_evaluated"
            )

        if evaluated == 0:
            status = "UNTESTED"
            consistency_ratio = None
        elif contradiction_count == 0:
            status = "SUPPORTED"
            consistency_ratio = 1.0
        elif support_count == 0:
            status = "REJECTED"
            consistency_ratio = 0.0
        else:
            status = "CHALLENGED"
            consistency_ratio = support_count / evaluated

        evaluations.append({
            "candidate_id": candidate_id,
            "status": status,
            "support_count": support_count,
            "contradiction_count": contradiction_count,
            "observations_evaluated": evaluated,
            "consistency_ratio": consistency_ratio,
            "interpretation": (
                "Observed consistency ratio; not a probability "
                "that the hypothesis is true."
            )
        })

    return sorted(
        evaluations,
        key=lambda item: item["candidate_id"]
    )
