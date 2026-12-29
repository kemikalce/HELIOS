from fractions import Fraction
from math import comb


MAX_DEGREE = 4
EXP_BASES = (2, 3, 4)
EXP_AMPLITUDES = range(-5, 6)
EXP_OFFSETS = range(-10, 11)
MAX_PERIOD = 4


def normalize(observations):
    points = sorted(
        (int(item["x"]), int(item["y"]))
        for item in observations
    )

    if len(points) < 2:
        raise ValueError("At least two observations are required")

    xs = [x for x, _ in points]

    if len(set(xs)) != len(xs):
        raise ValueError("Duplicate input values")

    if xs != list(range(xs[0], xs[-1] + 1)):
        raise ValueError("Observations must use consecutive inputs")

    return points


def polynomial_candidates(points):
    xs = [x for x, _ in points]
    ys = [Fraction(y) for _, y in points]

    if len(points) < 2:
        return []

    # Interpolate using the first five observations.
    training = ys[:MAX_DEGREE + 1]
    coefficients = []
    row = training[:]

    while row:
        coefficients.append(row[0])
        row = [
            row[i + 1] - row[i]
            for i in range(len(row) - 1)
        ]

    coefficients = coefficients[:MAX_DEGREE + 1]
    while len(coefficients) > 1 and coefficients[-1] == 0:
        coefficients.pop()
    origin = xs[0]

    def predict(x):
        dx = x - origin
        return sum(
            coefficient * comb(dx, degree)
            for degree, coefficient in enumerate(coefficients)
        )

    if all(predict(x) == y for x, y in zip(xs, ys)):
        return [{
            "family": "polynomial",
            "degree": len(coefficients) - 1,
            "origin": origin,
            "coefficients": [str(c) for c in coefficients]
        }]

    return []


def exponential_candidates(points):
    candidates = []

    for amplitude in EXP_AMPLITUDES:
        if amplitude == 0:
            continue

        for base in EXP_BASES:
            for offset in EXP_OFFSETS:
                if all(
                    amplitude * (base ** x) + offset == y
                    for x, y in points
                ):
                    candidates.append({
                        "family": "exponential",
                        "amplitude": amplitude,
                        "base": base,
                        "offset": offset
                    })

    return candidates


def periodic_candidates(points):
    candidates = []
    xs = [x for x, _ in points]
    ys = [y for _, y in points]

    for period in range(1, MAX_PERIOD + 1):
        if len(ys) < 2 * period:
            continue

        pattern = ys[:period]

        if all(
            y == pattern[i % period]
            for i, y in enumerate(ys)
        ):
            candidates.append({
                "family": "periodic",
                "period": period,
                "origin": xs[0],
                "pattern": pattern
            })

    return candidates


def generate_hypotheses(observations):
    points = normalize(observations)

    candidates = []
    candidates.extend(polynomial_candidates(points))
    candidates.extend(exponential_candidates(points))
    candidates.extend(periodic_candidates(points))

    return candidates


def predict(model, x):
    family = model["family"]

    if family == "polynomial":
        dx = x - model["origin"]
        return sum(
            Fraction(c) * comb(dx, degree)
            for degree, c in enumerate(model["coefficients"])
        )

    if family == "exponential":
        return (
            model["amplitude"] * model["base"] ** x
            + model["offset"]
        )

    if family == "periodic":
        index = (x - model["origin"]) % model["period"]
        return model["pattern"][index]

    raise ValueError(f"Unknown model family: {family}")


if __name__ == "__main__":
    import json
    import sys

    observations = json.load(sys.stdin)
    hypotheses = generate_hypotheses(observations)

    print(json.dumps({
        "status": "CANDIDATES_GENERATED" if hypotheses else "UNKNOWN",
        "observations_used": len(observations),
        "candidate_count": len(hypotheses),
        "hypotheses": hypotheses
    }, indent=2))
