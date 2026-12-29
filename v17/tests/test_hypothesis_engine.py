from hypothesis_engine import generate_hypotheses, predict


def observations(function, inputs):
    return [{"x": x, "y": function(x)} for x in inputs]


# T01: E01 generates the polynomial explanation.
training = [
    {"x": 0, "y": 2},
    {"x": 1, "y": 3},
    {"x": 2, "y": 5}
]

models = generate_hypotheses(training)

polynomials = [
    model for model in models
    if model["family"] == "polynomial"
]

assert any(model["degree"] == 2 for model in polynomials)


# T02: E01 generates the exponential explanation.
exponentials = [
    model for model in models
    if model["family"] == "exponential"
]

assert any(
    model["amplitude"] == 1
    and model["base"] == 2
    and model["offset"] == 1
    for model in exponentials
)


# T03: Both E01 candidates predict their training observations.
for model in polynomials + exponentials:
    assert all(
        predict(model, item["x"]) == item["y"]
        for item in training
    )


# T04: E01 candidates disagree at x=3.
exponential = next(
    model for model in exponentials
    if model["amplitude"] == 1
    and model["base"] == 2
    and model["offset"] == 1
)

polynomial = next(
    model for model in polynomials
    if model["degree"] == 2
)

assert predict(exponential, 3) == 9
assert predict(polynomial, 3) == 8


# T05: Polynomial interpolation supports irregular inputs.
function = lambda x: 2*x**2 + 3*x + 7
irregular = observations(function, [0, 2, 5, 9])

models = generate_hypotheses(irregular)
polynomials = [
    model for model in models
    if model["family"] == "polynomial"
]

assert any(
    model["degree"] == 2
    and all(predict(model, x) == function(x) for x in range(-2, 12))
    for model in polynomials
)


# T06: Quartic polynomial fitting remains supported.
quartic = lambda x: 2*x**4 - 3*x**3 + 5*x**2 + 7*x + 11
data = observations(quartic, range(7))

models = generate_hypotheses(data)
quartics = [
    model for model in models
    if model["family"] == "polynomial"
    and model["degree"] == 4
]

assert quartics
assert all(predict(quartics[0], x) == quartic(x) for x in range(-2, 10))


# T07: Exponential generation and unseen prediction.
data = observations(lambda x: 2**x + 1, range(7))
models = generate_hypotheses(data)

exponentials = [
    model for model in models
    if model["family"] == "exponential"
]

assert any(
    model["amplitude"] == 1
    and model["base"] == 2
    and model["offset"] == 1
    and predict(model, 8) == 257
    for model in exponentials
)


# T08: Periodic generation and unseen prediction.
data = observations(
    lambda x: [4, 9, 2][x % 3],
    range(9)
)

models = generate_hypotheses(data)
periodic = [
    model for model in models
    if model["family"] == "periodic"
]

assert any(
    model["period"] == 3 and predict(model, 10) == 9
    for model in periodic
)


# T09: Candidate IDs are deterministic.
first = generate_hypotheses(training)
second = generate_hypotheses(training)

assert [m["candidate_id"] for m in first] == [
    m["candidate_id"] for m in second
]


# T10: Contradictory data must not produce a fitting polynomial
# when no supported degree-four polynomial explains all observations.
misleading = [
    {"x": x, "y": 2**x + 1 if x <= 5 else 999}
    for x in range(7)
]

models = generate_hypotheses(misleading)

assert not any(
    model["family"] == "polynomial"
    for model in models
)


# T11: Boolean prediction inputs are rejected.
try:
    predict(exponential, True)
    raise AssertionError("Boolean input was accepted")
except TypeError:
    pass


print("HELIOS v1.7 HYPOTHESIS ENGINE")
print("E01 polynomial generation: PASS")
print("E01 exponential generation: PASS")
print("Training consistency: PASS")
print("E01 prediction discrimination: PASS")
print("Irregular polynomial interpolation: PASS")
print("Quartic polynomial fitting: PASS")
print("Exponential unseen prediction: PASS")
print("Periodic generation: PASS")
print("Deterministic candidate IDs: PASS")
print("Contradictory data rejection: PASS")
print("Prediction input validation: PASS")
print("All hypothesis engine tests passed.")
