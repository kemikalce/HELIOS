"""HELIOS v1.3: autonomous hypothesis-selection receiver."""
import json
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Receiver's explicitly bounded hypothesis library.
HYPOTHESES = {
    "linear_2x_plus_1": lambda x: 2*x + 1,
    "linear_3x_plus_1": lambda x: 3*x + 1,
    "quadratic_x2_plus_1": lambda x: x*x + 1,
    "quadratic_x2_plus_3x_plus_1": lambda x: x*x + 3*x + 1,
    "quadratic_x2_plus_2x_plus_6": lambda x: x*x + 2*x + 6,
    "cubic_x3_plus_1": lambda x: x**3 + 1,
    "exponential_2x": lambda x: 2**x,
    "exponential_2x_plus_1": lambda x: 2**x + 1,
    "periodic_mod3": lambda x: x % 3
}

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
        raise EOFError("Missing response")
    decoded = bytes(
        (a & b) | (a & c) | (b & c)
        for a, b, c in zip(header[0::3], header[1::3], header[2::3])
    )
    size = int.from_bytes(decoded, "big")
    rest = stream.read((size + 4) * 3)
    if len(rest) != (size + 4) * 3:
        raise EOFError("Incomplete response")
    return decode(header + rest)

def send(stream, data):
    stream.write(encode(data))
    stream.flush()

def choose_question(survivors, observed, candidates):
    """Maximize the number of distinct predicted answers."""
    best_x = None
    best_score = None

    for x in candidates:
        if x in observed:
            continue

        predictions = [HYPOTHESES[h](x) for h in survivors]
        counts = [predictions.count(v) for v in set(predictions)]

        # Prefer many distinct predictions and balanced partitions.
        score = (
            len(set(predictions)),
            -sum(c*c for c in counts)
        )

        if best_score is None or score > best_score:
            best_score = score
            best_x = x

    return best_x

def main():
    sender = subprocess.Popen(
        [sys.executable, str(ROOT / "agent_a.py")],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE
    )

    try:
        ready = read_frame(sender.stdout)
        if ready.get("type") != "ready":
            raise ValueError("Sender did not initialize")

        survivors = list(HYPOTHESES)
        observations = {}
        events = []
        query_budget = 1

        for _ in range(query_budget):
            x = choose_question(
                survivors, observations, range(0, 16)
            )

            if x is None:
                break

            send(sender.stdin, {"type": "query", "x": x})
            response = read_frame(sender.stdout)

            if response.get("type") != "observation":
                raise ValueError("Invalid observation")

            y = response["y"]
            observations[x] = y

            previous = len(survivors)
            survivors = [
                name for name in survivors
                if HYPOTHESES[name](x) == y
            ]

            events.append({
                "question": x,
                "answer": y,
                "hypotheses_before": previous,
                "hypotheses_after": len(survivors)
            })

            if len(survivors) <= 1:
                break

        send(sender.stdin, {"type": "stop"})

        if len(survivors) == 1:
            status = "DISCOVERED_WITHIN_LIBRARY"
        elif len(survivors) == 0:
            status = "UNKNOWN"
        else:
            status = "AMBIGUOUS"

        print(json.dumps({
            "status": status,
            "queries_used": len(events),
            "observations": observations,
            "remaining_hypotheses": survivors,
            "question_selection_history": events
        }, indent=2))

    finally:
        sender.stdin.close()
        sender.wait(timeout=5)

if __name__ == "__main__":
    main()
