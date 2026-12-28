"""Independent receiver. No access to the sender's rule."""
import json
import subprocess
import sys
import zlib
from pathlib import Path
from math import comb

ROOT = Path(__file__).resolve().parent

def encode(data):
    payload = json.dumps(data).encode()
    body = len(payload).to_bytes(4, "big") + payload
    frame = body + zlib.crc32(body).to_bytes(4, "big")
    return bytes(b for v in frame for b in (v, v, v))

def decode(wire):
    if len(wire) < 24 or len(wire) % 3:
        raise ValueError("Invalid frame")

    frame = bytes(
        (a & b) | (a & c) | (b & c)
        for a, b, c in zip(wire[0::3], wire[1::3], wire[2::3])
    )
    body, crc = frame[:-4], frame[-4:]

    if zlib.crc32(body).to_bytes(4, "big") != crc:
        raise ValueError("CRC mismatch")

    size = int.from_bytes(body[:4], "big")
    if size != len(body) - 4:
        raise ValueError("Length mismatch")

    return json.loads(body[4:])

def read_frame(stream):
    header = stream.read(12)
    if len(header) != 12:
        raise EOFError("Missing message header")

    decoded_header = bytes(
        (a & b) | (a & c) | (b & c)
        for a, b, c in zip(header[0::3], header[1::3], header[2::3])
    )
    size = int.from_bytes(decoded_header, "big")
    rest = stream.read((size + 4) * 3)

    if len(rest) != (size + 4) * 3:
        raise EOFError("Incomplete message")

    return decode(header + rest)

def send(stream, data):
    stream.write(encode(data))
    stream.flush()

def difference_rows(values):
    rows = [values[:]]
    while len(rows[-1]) > 1:
        previous = rows[-1]
        rows.append([
            previous[i+1] - previous[i]
            for i in range(len(previous)-1)
        ])
    return rows

def infer_model(pairs):
    pairs = sorted(pairs)
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]

    if xs != list(range(len(xs))):
        raise ValueError("Expected consecutive inputs starting at zero")

    rows = difference_rows(ys)

    # Require at least two equal values in a difference row.
    # A single value is not enough to establish a constant difference.
    for degree in range(1, len(rows)):
        row = rows[degree]
        if len(row) >= 2 and len(set(row)) == 1:
            coefficients = [r[0] for r in rows[:degree+1]]
            return degree, coefficients

    return None, [r[0] for r in rows]

def predict(coefficients, x):
    return sum(
        coefficients[k] * comb(x, k)
        for k in range(len(coefficients))
    )

def main():
    sender = subprocess.Popen(
        [sys.executable, str(ROOT / "agent_a_adaptive.py")],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE
    )

    try:
        initial = read_frame(sender.stdout)
        if initial.get("type") != "observations":
            raise ValueError("Invalid initial message")

        pairs = initial["pairs"]
        events = []

        # First provisional model: four observations imply a
        # possible degree-three polynomial, not a proven rule.
        provisional = predict(
            [r[0] for r in difference_rows([p[1] for p in pairs])],
            4
        )

        send(sender.stdin, {"type": "query", "x": 4})
        response = read_frame(sender.stdout)
        pair = response["pair"]
        pairs.append(pair)

        events.append({
            "event": "challenge_initial_model",
            "x": pair[0],
            "provisional_prediction": provisional,
            "observed_value": pair[1],
            "model_rejected": provisional != pair[1]
        })

        if provisional == pair[1]:
            raise RuntimeError(
                "Initial model survived first challenge; more testing needed"
            )

        # Request another observation to identify a stable
        # finite-difference pattern.
        send(sender.stdin, {"type": "query", "x": 5})
        response = read_frame(sender.stdout)
        pairs.append(response["pair"])

        degree, coefficients = infer_model(pairs)

        if degree is None:
            raise RuntimeError("No stable finite-difference degree discovered")

        # Test the inferred model on an unseen input.
        test_x = 7
        prediction = predict(coefficients, test_x)

        send(sender.stdin, {"type": "query", "x": test_x})
        response = read_frame(sender.stdout)
        actual = response["pair"][1]

        events.append({
            "event": "unseen_prediction",
            "x": test_x,
            "prediction": prediction,
            "observed_value": actual,
            "passed": prediction == actual
        })

        send(sender.stdin, {"type": "stop"})

        result = {
            "status": "DISCOVERED_AND_TESTED" if prediction == actual else "FAILED",
            "training_observations": len(pairs),
            "inferred_degree": degree,
            "finite_difference_coefficients": coefficients,
            "events": events
        }

        print(json.dumps(result, indent=2))

    finally:
        sender.stdin.close()
        sender.wait(timeout=5)

if __name__ == "__main__":
    main()
