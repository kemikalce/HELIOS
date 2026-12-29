from discovery_controller import run_discovery


def known_sender(x):
    return 2 ** x + 1


def unknown_sender(x):
    from math import factorial
    return factorial(x)


initial = [
    {"x": 0, "y": known_sender(0)},
    {"x": 1, "y": known_sender(1)}
]

known = run_discovery(known_sender, initial)

assert known["status"] == "DISCOVERED"
assert len(known["history"]) >= 1
assert all(item["passed"] for item in known["holdout_results"])

unknown_initial = [
    {"x": 0, "y": unknown_sender(0)},
    {"x": 1, "y": unknown_sender(1)}
]

unknown = run_discovery(unknown_sender, unknown_initial)

assert unknown["status"] == "UNKNOWN"

print("HELIOS v1.6 AUTONOMOUS DISCOVERY")
print("Known-rule discovery: PASS")
print("Adaptive questioning: PASS")
print("Unseen prediction verification: PASS")
print("Unknown-rule rejection: PASS")
print("All integration tests passed.")
print()
print("Known-rule questions:", known["history"])
print("Holdout results:", known["holdout_results"])
print("Unknown-rule status:", unknown["status"])
