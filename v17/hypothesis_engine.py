from fractions import Fraction
from hashlib import sha256
from math import prod
import json

from observation_manager import validate_observations


MAX_DEGREE = 4
EXP_BASES = (2, 3, 4)
EXP_AMPLITUDES = range(-5, 6)
EXP_OFFSETS = range(-10, 11)
MAX_PERIOD = 4


def candidate_id(model):
    payload = json.dumps(model, sort_keys=True, separators=(",", ":"))
    return "H-" + sha256(payload.encode()).hexdigest()[:16]


def divided_difference_coefficients(points):
    nodes = [x for x, _ in points]
    row = [Fraction(y) for _, y in points]
    coefficients = [row[0]]

    for order in range(1, len(points)):
        row = [
            (row[i + 1] - row[i]) /
            (nodes[i + order] - nodes[i])
            for i in range(len(row) - 1)
        ]
        coefficients.append(row[0])

    return nodes, coefficients


def polynomial_candidates(points):
    candidates = []

    max_degree = min(MAX_DEGREE, len(points) - 1)

    for degree in range(max_degree + 1):
        training = points[:degree + 1]
        nodes, coefficients = divided_difference_coefficients(training)

        model = {
            "family": "polynomial",
            "degree": degree,
            "nodes": nodes,
            "coefficients": [str(c) for c in coefficients]
        }

        if all(predict(model, x) == y for x, y in points):
            model["candidate_id"] = candidate_id(model)
            candidates.append(model)

    return candidates


def exponential_value(amplitude, base, offset, x):
    if x >= 0:
        return amplitude * (base ** x) + offset

    return Fraction(amplitude, base ** (-x)) + offset


def exponential_candidates(points):
    candidates = []

    for amplitude in EXP_AMPLITUDES:
        if amplitude == 0:
            continue

        for base in EXP_BASES:
            for offset in EXP_OFFSETS:
                if all(
                    exponential_value(amplitude, base, offset, x) == y
                    for x, y in points
                ):
                    model = {
                        "family": "exponential",
                        "amplitude": amplitude,
                        "base": base,
                        "offset": offset
                    }
                    model["candidate_id"] = candidate_id(model)
                    candidates.append(model)

    return candidates


def periodic_candidates(points):
    candidates = []

    if len(points) < 4:
        return candidates

    origin = points[0][0]

    for period in range(1, MAX_PERIOD + 1):
        groups = [[] for _ in range(period)]

        for x, y in points:
            groups[(x - origin) % period].append(y)

        # Require at least two observations for every cycle position.
        if any(len(group) < 2 for group in groups):
            continue

        pattern = [group[0] for group in groups]

        if all(
            all(value == pattern[index] for value in group)
            for index, group in enumerate(groups)
        ):
            model = {
                "family": "periodic",
                "period": period,
                "origin": origin,
                "pattern": pattern
            }
            model["candidate_id"] = candidate_id(model)
            candidates.append(model)

    return candidates


def generate_hypotheses(observations):
    normalized = validate_observations(observations)

    points = [(item["x"], item["y"]) for item in normalized]

    candidates = []
    candidates.extend(polynomial_candidates(points))
    candidates.extend(exponential_candidates(points))
    candidates.extend(periodic_candidates(points))

    return sorted(
        candidates,
        key=lambda model: (
            model["family"],
            model["candidate_id"]
        )
    )


def predict(model, x):
    if isinstance(x, bool) or not isinstance(x, int):
        raise TypeError("Prediction input must be an integer")

    family = model["family"]

    if family == "polynomial":
        nodes = model["nodes"]
        coefficients = [Fraction(c) for c in model["coefficients"]]

        result = Fraction(0)

        for index, coefficient in enumerate(coefficients):
            basis = prod(x - nodes[j] for j in range(index))
            result += coefficient * basis

        return result

    if family == "exponential":
        return exponential_value(
            model["amplitude"],
            model["base"],
            model["offset"],
            x
        )

    if family == "periodic":
        index = (x - model["origin"]) % model["period"]
        return model["pattern"][index]

    raise ValueError(f"Unknown model family: {family}")
