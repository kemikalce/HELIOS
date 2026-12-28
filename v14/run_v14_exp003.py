import json
import subprocess
import sys
from fractions import Fraction

SENDER = [sys.executable, "v14/agent_a_exp003.py"]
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

try:
    training = [ask_sender(sender, x) for x in range(5)]

    receiver_input = {
        "observations": training,
        "holdout_inputs": [5, 6]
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
        result = {
            "experiment": "HELIOS v1.4 Experiment 003",
            "status": "INCONCLUSIVE",
            "reason": "Receiver did not construct a model",
            "training_observations": training,
            "receiver": model
        }
    else:
        checks = []

        for x in [5, 6]:
            actual = ask_sender(sender, x)["y"]
            predicted = Fraction(model["predictions"][str(x)])

            checks.append({
                "x": x,
                "predicted": str(predicted),
                "actual": actual,
                "prediction_correct": predicted == actual
            })

        rejected = any(not item["prediction_correct"] for item in checks)

        status = (
            "PASS"
            if all(not item["prediction_correct"] for item in checks)
            else "FAIL"
        )

        result = {
            "experiment": "HELIOS v1.4 Experiment 003",
            "status": status,
            "model_rejected": rejected,
            "training_observations": training,
            "inferred_model": model,
            "unseen_verification": checks
        }

    with open("v14/experiment_003_results.json", "w") as f:
        json.dump(result, f, indent=2)

    print(json.dumps(result, indent=2))

finally:
    sender.terminate()
    sender.wait(timeout=5)
