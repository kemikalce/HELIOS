from discovery_controller import run_discovery


def misleading_sender(x):
    if x <= 5:
        return 2 ** x + 1
    return 999


initial = [
    {"x": 0, "y": misleading_sender(0)},
    {"x": 1, "y": misleading_sender(1)}
]

result = run_discovery(
    misleading_sender,
    initial,
    holdout_inputs=(6, 7)
)

assert result["status"] == "INCONCLUSIVE"
assert any(not item["passed"] for item in result["holdout_results"])

print("HELIOS v1.5 ADVERSARIAL VALIDATION")
print("Misleading training observations: PASS")
print("False generalisation detection: PASS")
print("Failed holdout prevents discovery: PASS")
print("Final status:", result["status"])
print("Holdout results:", result["holdout_results"])
print("All adversarial tests passed.")
