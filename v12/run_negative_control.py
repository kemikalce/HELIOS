import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = sys.executable

sender = subprocess.run(
    [PYTHON, str(ROOT / "agent_a_degree4.py")],
    capture_output=True, check=True
)

receiver = subprocess.run(
    [PYTHON, str(ROOT / "agent_b.py")],
    input=sender.stdout,
    capture_output=True, check=True
)

result = json.loads(receiver.stdout)

verification = subprocess.run(
    [PYTHON, str(ROOT / "agent_a_degree4.py"), "--verify"],
    input=json.dumps(result).encode(),
    capture_output=True,
    check=True
)

print("HELIOS v1.2 — NEGATIVE CONTROL")
print(json.dumps(result, indent=2))
print("Independent verification:")
print(verification.stdout.decode())
