from hypothesis_engine import generate_hypotheses, predict


def observations(function, count):
    return [{"x": x, "y": function(x)} for x in range(count)]


# Test 1: Polynomial
quartic = observations(
    lambda x: 2*x**4 - 3*x**3 + 5*x**2 + 7*x + 11,
    7
)
models = generate_hypotheses(quartic)
polynomials = [m for m in models if m["family"] == "polynomial"]

assert polynomials
assert all(predict(polynomials[0], x) == 2*x**4 - 3*x**3 + 5*x**2 + 7*x + 11
           for x in range(7))


# Test 2: Exponential
exponential = observations(lambda x: 2**x + 1, 7)
models = generate_hypotheses(exponential)
exponentials = [m for m in models if m["family"] == "exponential"]

assert any(
    m["amplitude"] == 1 and m["base"] == 2 and m["offset"] == 1
    for m in exponentials
)


# Test 3: Periodic
periodic = observations(lambda x: [4, 9, 2][x % 3], 9)
models = generate_hypotheses(periodic)
periodic_models = [m for m in models if m["family"] == "periodic"]

assert any(m["period"] == 3 for m in periodic_models)


# Test 4: Unseen prediction
model = next(m for m in periodic_models if m["period"] == 3)
assert predict(model, 10) == 9

print("HELIOS v1.5 HYPOTHESIS ENGINE")
print("Polynomial test: PASS")
print("Exponential test: PASS")
print("Periodic test: PASS")
print("Unseen prediction test: PASS")
print("All tests passed.")
