"""Frame = length(2) | payload | CRC32(4); every byte sent three times,
decoded by bitwise majority vote. No sender, grammar or label metadata."""
import zlib

class TransportError(ValueError):
    pass

def encode(tokens):
    payload = " ".join(tokens).encode("ascii")
    body = len(payload).to_bytes(2, "big") + payload
    frame = body + zlib.crc32(body).to_bytes(4, "big")
    return bytes(b for byte in frame for b in (byte, byte, byte))

def decode(wire):
    if len(wire) % 3 or len(wire) < 18:
        raise TransportError("truncated")
    frame = bytes((a & b) | (a & c) | (b & c)
                  for a, b, c in zip(wire[0::3], wire[1::3], wire[2::3]))
    body, crc = frame[:-4], frame[-4:]
    if zlib.crc32(body).to_bytes(4, "big") != crc:
        raise TransportError("crc mismatch")
    if int.from_bytes(body[:2], "big") != len(body) - 2:
        raise TransportError("length mismatch")
    return body[2:].decode("ascii").split()

def add_noise(wire, ber, rng):
    out = bytearray(wire)
    for i in range(len(out)):
        for bit in range(8):
            if rng.random() < ber:
                out[i] ^= 1 << bit
    return bytes(out)
