from fractions import Fraction
import json
import sys

MAX_DEGREE = 4

def finite_differences(values):
    table = [[Fraction(v) for v in values]]

    while len(table[-1]) > 1:
        previous = table[-1]
        current = [
            previous[i + 1] - previous[i]
            for i in range(len(previous) - 1)
        ]
        table.append(current)

    return table

def newton_coefficients(values):
    table = finite_differences(values)

    for degree in range(len(table)):
        if all(v == 0 for v in table[degree]):
            return [
                table[k][0]
                for k in range(degree)
            ], degree - 1

    return [
        table[k][0]
        for k in range(len(table))
    ], len(table) - 1

def predict(coefficients, x):
    result = Fraction(0)
    basis = Fraction(1)

    for k, coefficient in enumerate(coefficients):
        if k > 0:
            basis *= Fraction(x - (k - 1), k)

        result += coefficient * basis

    return result

def main():
    data = json.load(sys.stdin)
    observations = data["observations"]

    if len(observations) <= MAX_DEGREE:
        print(json.dumps({
            "status": "INCONCLUSIVE",
            "reason": "Insufficient observations"
        }, indent=2))
        return

    observations.sort(key=lambda item: item["x"])

    xs = [item["x"] for item in observations]
    ys = [item["y"] for item in observations]

    if xs != list(range(xs[0], xs[0] + len(xs))):
        print(json.dumps({
            "status": "INCONCLUSIVE",
            "reason": "Training inputs must be consecutive"
        }, indent=2))
        return

    coefficients, degree = newton_coefficients(ys)

    if degree > MAX_DEGREE:
        print(json.dumps({
            "status": "INCONCLUSIVE",
            "reason": "Degree exceeds model limit"
        }, indent=2))
        return

    print(json.dumps({
        "status": "MODEL_CONSTRUCTED",
        "degree": degree,
        "newton_coefficients": [
            str(c) for c in coefficients
        ],
        "predictions": {
            str(x): str(predict(coefficients, x))
            for x in data["holdout_inputs"]
        }
    }, indent=2))

if __name__ == "__main__":
    main()
