import json
import sys

def private_function(x):
    return 2**x + 3*x + 1

for line in sys.stdin:
    try:
        request = json.loads(line)
        x = int(request["x"])
        print(json.dumps({
            "x": x,
            "y": private_function(x)
        }), flush=True)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}), flush=True)
