import random
from discovery_controller import run_discovery

def check(f, expected):
    start = [{"x": i, "y": f(i)} for i in range(2)]
    status = run_discovery(f, start)["status"]
    assert status == expected, status

for f in (lambda x: x * x, lambda x: x ** 3,
          lambda x: 3 * x + 1, lambda x: 2 ** x + 1):
    check(f, "DISCOVERED")

random.seed(1)
noise = [random.randint(-999, 999) for _ in range(30)]
check(lambda x: noise[x], "UNKNOWN")
print("Regression tests passed.")
