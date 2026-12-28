"""Negative-control sender: private fourth-degree rule."""
import json
import sys
import zlib

def secret_rule(x):
    return x**4 + 2*x + 1

def encode(data):
    payload = json.dumps(data).encode()
    body = len(payload).to_bytes(4, "big") + payload
    frame = body + zlib.crc32(body).to_bytes(4, "big")
    return bytes(b for v in frame for b in (v, v, v))

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--verify":
        result = json.load(sys.stdin)
        tests = result["predictions"]
        passed = all(secret_rule(x) == y for x, y in tests)
        print(json.dumps({
            "verification": "PASS" if passed else "FAIL",
            "tests": len(tests),
            "mismatches": [
                {"x": x, "predicted": y, "actual": secret_rule(x)}
                for x, y in tests if secret_rule(x) != y
            ]
        }))
        return

    pairs = [[x, secret_rule(x)] for x in range(4)]
    sys.stdout.buffer.write(encode({
        "type": "observations",
        "pairs": pairs
    }))

if __name__ == "__main__":
    main()
