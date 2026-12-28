import json
import subprocess
import sys

SENDER = [sys.executable, "v14/agent_a.py"]
RECEIVER = [sys.executable, "v14/agent_b.py"]

TRAINING_INPUTS = [0, 1, 2, 3, 4]
HOLDOUT_INPUTS = [7, 9, 12]

def query_sender(process, x):
    process.stdin.write(json.dumps({"x": x}) + "\n")
    process.stdin.flush()
    response = json.loads(process.stdout.readline())

    if "error" in response:
        raise RuntimeError(response["error"])

    return response

def main():
    sender = subprocess.Popen(
        SENDER,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    try:
        observations = [
            query_sender(sender, x)
            for x in TRAINING_INPUTS
        ]

        learner_input = {
            "observations": observations,
            "holdout_inputs": HOLDOUT_INPUTS
        }

        learner = subprocess.run(
            RECEIVER,
            input=json.dumps(learner_input),
            capture_output=True,
            text=True,
            check=True
        )

        model = json.loads(learner.stdout)

        if model["status"] != "MODEL_CONSTRUCTED":
            print(json.dumps(model, indent=2))
            return

        predictions = model["predictions"]
        verification = []

        for x in HOLDOUT_INPUTS:
            actual = query_sender(sender, x)["y"]
            predicted = float(predictions[str(x)])

            verification.append({
                "x": x,
                "predicted": predicted,
                "actual": actual,
                "passed": predicted == actual
            })

        result = {
            "status": (
                "PASS"
                if all(v["passed"] for v in verification)
                else "FAIL"
            ),
            "training_observations": observations,
            "inferred_model": model,
            "holdout_verification": verification
        }

        print(json.dumps(result, indent=2))

        with open("v14/experiment_001_results.json", "w") as f:
            json.dump(result, f, indent=2)

    finally:
        sender.terminate()
        sender.wait()

if __name__ == "__main__":
    main()
