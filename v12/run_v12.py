"""Launch two isolated HELIOS agents and verify their exchange."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = sys.executable

sender = subprocess.run(
    [PYTHON, str(ROOT / "agent_a.py")],
    capture_output=True,
    check=True
)

receiver = subprocess.run(
    [PYTHON, str(ROOT / "agent_b.py")],
    input=sender.stdout,
    capture_output=True,
    check=True
)

result = json.loads(receiver.stdout)

verification = subprocess.run(
    [PYTHON, str(ROOT / "agent_a.py"), "--verify"],
    input=json.dumps(result).encode(),
    capture_output=True,
    check=True
)

print("PROJECT HELIOS v1.2")
print("===================")
print("Sender and receiver: separate processes")
print("Communication: encoded byte stream")
print("Sender's private rule: not supplied to receiver")
print("Receiver's result:")
print(json.dumps(result, indent=2))
print("Independent sender verification:")
print(verification.stdout.decode().strip())
