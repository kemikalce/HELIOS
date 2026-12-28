"""Independent sender. Its mathematical rule remains private."""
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

def send(data):
    sys.stdout.buffer.write(encode(data))
    sys.stdout.buffer.flush()

def main():
    send({
        "type": "observations",
        "pairs": [[x, secret_rule(x)] for x in range(4)]
    })

    while True:
        request = read_frame(sys.stdin.buffer)

        if request.get("type") == "stop":
            break

        if request.get("type") != "query":
            raise ValueError("Unknown request")

        x = int(request["x"])
        send({
            "type": "observation",
            "pair": [x, secret_rule(x)]
        })

if __name__ == "__main__":
    main()
