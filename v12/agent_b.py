"""HELIOS v1.2 — independent receiver."""
import json
import sys
import zlib
from math import comb

def decode(wire):
    if len(wire) < 18 or len(wire) % 3:
        raise ValueError("Invalid frame length")

    frame = bytes(
        (a & b) | (a & c) | (b & c)
        for a, b, c in zip(wire[0::3], wire[1::3], wire[2::3])
    )

    body, crc = frame[:-4], frame[-4:]

    if zlib.crc32(body).to_bytes(4, "big") != crc:
        raise ValueError("CRC mismatch")

    size = int.from_bytes(body[:4], "big")
    if size != len(body) - 4:
        raise ValueError("Payload length mismatch")

    return json.loads(body[4:])

def differences(values):
    result = [values[0]]
    row = values[:]

    while len(row) > 1:
        row = [row[i+1] - row[i] for i in range(len(row)-1)]
        result.append(row[0])

    return result

def predict(coefficients, x):
    return sum(
        coefficients[k] * comb(x, k)
        for k in range(len(coefficients))
    )

def main():
    message = decode(sys.stdin.buffer.read())

    if message.get("type") != "observations":
        raise ValueError("Unexpected message")

    pairs = message["pairs"]
    pairs.sort(key=lambda p: p[0])

    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]

    if xs != list(range(len(xs))):
        raise ValueError("Training inputs must be consecutive from zero")

    coefficients = differences(ys)

    # The model is explicitly limited to polynomial degree 3.
    if len(coefficients) != 4:
        raise ValueError("Expected four training observations")

    test_inputs = [4, 7, 11]
    predictions = [[x, predict(coefficients, x)] for x in test_inputs]

    result = {
        "status": "DISCOVERED_WITHIN_DEGREE_3_MODEL",
        "training_observations": len(pairs),
        "finite_difference_coefficients": coefficients,
        "predictions": predictions
    }

    print(json.dumps(result))

if __name__ == "__main__":
    main()
