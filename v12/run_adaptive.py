import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent

result = subprocess.run(
    [sys.executable, str(root / "agent_b_adaptive.py")],
    capture_output=True,
    text=True,
    timeout=30
)

print("PROJECT HELIOS v1.2 — ADAPTIVE DISCOVERY")
print("========================================")
print(result.stdout)

if result.returncode:
    print("ERROR:")
    print(result.stderr)
    raise SystemExit(result.returncode)
