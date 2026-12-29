def validate_observations(observations, allow_empty=False):
    if not isinstance(observations, (list, tuple)):
        raise TypeError("Observations must be a list or tuple")

    if not observations and not allow_empty:
        raise ValueError("At least one observation is required")

    normalized = []
    seen = set()

    for item in observations:
        if not isinstance(item, dict):
            raise TypeError("Each observation must be a dictionary")

        if "x" not in item or "y" not in item:
            raise ValueError("Each observation requires x and y")

        x = item["x"]
        y = item["y"]

        if (isinstance(x, bool) or not isinstance(x, int)
                or isinstance(y, bool) or not isinstance(y, int)):
            raise TypeError("Input and output values must be integers")

        if x in seen:
            raise ValueError(f"Duplicate input value: {x}")

        seen.add(x)
        normalized.append({"x": x, "y": y})

    return sorted(normalized, key=lambda item: item["x"])


def partition_observations(training, active=None, holdout=None):
    training = validate_observations(training)
    active = validate_observations(active or [], allow_empty=True)
    holdout = validate_observations(holdout or [], allow_empty=True)

    datasets = {
        "training": training,
        "active": active,
        "holdout": holdout
    }

    ownership = {}

    for name, observations in datasets.items():
        for item in observations:
            x = item["x"]

            if x in ownership:
                raise ValueError(
                    f"Input {x} appears in both "
                    f"{ownership[x]} and {name}"
                )

            ownership[x] = name

    return datasets
