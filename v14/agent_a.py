import json
import sys

def private_function(x):
    return 2*x**4 - 3*x**3 + 5*x**2 + 7*x + 11

for line in sys.stdin:
    try:
        request = json.loads(line)
        x = int(request["x"])

        response = {
            "x": x,
            "y": private_function(x)
        }

        print(json.dumps(response), flush=True)

    except Exception as exc:
        print(json.dumps({
            "error": str(exc)
        }), flush=True)
