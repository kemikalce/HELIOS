import json
import subprocess
import sys
from fractions import Fraction

SENDER = [sys.executable, "v14/agent_a.py"]
RECEIVER = [sys.executable, "v14/agent_b.py"]

def ask_sender(process, x):
    process.stdin.write(json.dumps({"x": x}) + "\n")
    process.stdin.flush()
    return json.loads(process.stdout.readline())

sender = subprocess.Popen(
    SENDER,
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

training = [ask_sender(sender, x) for x in range(5)]

receiver_input = {
    "observations": training,
    "holdout_inputs": [5, 6, 7, 9, 12]
}

receiver = subprocess.run(
    RECEIVER,
    input=json.dumps(receiver_input) + "\n",
    capture_output=True,
    text=True
)

if receiver.returncode != 0:
    raise RuntimeError(receiver.stderr)

model = json.loads(receiver.stdout)

if model.get("status") != "MODEL_CONSTRUCTED":
    print(json.dumps({"status": "INCONCLUSIVE", "model": model}, indent=2))
    sender.terminate()
    sys.exit(0)

checks = []

for x in [5, 6, 7, 9, 12]:
    actual = ask_sender(sender, x)["y"]
    predicted = Fraction(model["predictions"][str(x)])
    passed = predicted == actual

    checks.append({
        "x": x,
        "predicted": str(predicted),
        "actual": actual,
        "passed": passed
    })

    if x in [5, 6] and not passed:
        break

sender.terminate()

early_checks = [item for item in checks if item["x"] in [5, 6]]
later_checks = [item for item in checks if item["x"] in [7, 9, 12]]

status = (
    "PASS"
    if len(checks) == 5 and all(item["passed"] for item in checks)
    else "FAIL"
)

result = {
    "experiment": "HELIOS v1.4 Experiment 002",
    "status": status,
    "training_observations": training,
    "inferred_model": model,
    "sequential_validation": early_checks,
    "additional_holdouts": later_checks
}

with open("v14/experiment_002_results.json", "w") as f:
    json.dump(result, f, indent=2)

print(json.dumps(result, indent=2))
