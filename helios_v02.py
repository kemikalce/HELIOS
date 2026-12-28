import struct
import zlib
import random
import operator
from pathlib import Path

# PROJECT HELIOS v0.2
# Symbolic mathematical learning simulation.
# No external transmission.

MAGIC = b"HELIOS02"
HEADER = struct.Struct(">8sBHI")
RECORD = struct.Struct(">Biii")

TEACH = 1
CHALLENGE = 2
RESPONSE = 3

# These are deliberately opaque to the receiver.
SYMBOL_ADD = 17
SYMBOL_MULTIPLY = 18

REFERENCE_OPERATIONS = {
    SYMBOL_ADD: operator.add,
    SYMBOL_MULTIPLY: operator.mul,
}


def bytes_to_bits(data):
    return [
        (byte >> shift) & 1
        for byte in data
        for shift in range(7, -1, -1)
    ]


def bits_to_bytes(bits):
    if len(bits) % 8:
        raise ValueError("Invalid bit length")

    result = bytearray()

    for i in range(0, len(bits), 8):
        value = 0
        for bit in bits[i:i + 8]:
            value = (value << 1) | bit
        result.append(value)

    return bytes(result)


def repeat_encode(bits):
    return [bit for bit in bits for _ in range(3)]


def majority_decode(bits):
    if len(bits) % 3:
        raise ValueError("Invalid repetition-coded data")

    decoded = []
    corrected = 0

    for i in range(0, len(bits), 3):
        group = bits[i:i + 3]
        value = 1 if sum(group) >= 2 else 0
        decoded.append(value)

        if len(set(group)) > 1:
            corrected += 1

    return decoded, corrected


def build_packet(message_type, sequence, payload):
    header = HEADER.pack(
        MAGIC,
        message_type,
        sequence,
        len(payload)
    )

    body = header + payload
    checksum = zlib.crc32(body) & 0xFFFFFFFF

    return body + struct.pack(">I", checksum)


def read_packet(frame):
    if len(frame) < HEADER.size + 4:
        raise ValueError("Packet too short")

    header = frame[:HEADER.size]
    magic, message_type, sequence, length = HEADER.unpack(header)

    if magic != MAGIC:
        raise ValueError("Invalid HELIOS signature")

    payload = frame[HEADER.size:-4]

    if len(payload) != length:
        raise ValueError("Payload length mismatch")

    received_crc = struct.unpack(">I", frame[-4:])[0]
    calculated_crc = zlib.crc32(frame[:-4]) & 0xFFFFFFFF

    if received_crc != calculated_crc:
        raise ValueError("CRC verification failed")

    return message_type, sequence, payload


def transmit(packet, sequence, attempts=5, error_rate=0.001):
    original_bits = bytes_to_bits(packet)

    for attempt in range(1, attempts + 1):
        encoded = repeat_encode(original_bits)
        rng = random.Random(1000 + sequence * 20 + attempt)

        noisy = [
            bit ^ (1 if rng.random() < error_rate else 0)
            for bit in encoded
        ]

        recovered, corrected = majority_decode(noisy)

        try:
            frame = bits_to_bytes(recovered)
            message_type, seq, payload = read_packet(frame)

            return {
                "type": message_type,
                "sequence": seq,
                "payload": payload,
                "attempt": attempt,
                "corrected": corrected,
            }

        except ValueError:
            continue

    raise RuntimeError("Packet failed after all retransmission attempts")


def encode_records(records):
    if len(records) > 255:
        raise ValueError("Too many records")

    payload = bytes([len(records)])

    for symbol, x, y, result in records:
        payload += RECORD.pack(symbol, x, y, result)

    return payload


def decode_records(payload):
    if not payload:
        raise ValueError("Empty record payload")

    count = payload[0]
    expected_length = 1 + count * RECORD.size

    if len(payload) != expected_length:
        raise ValueError("Invalid record structure")

    records = []

    offset = 1
    for _ in range(count):
        records.append(RECORD.unpack(
            payload[offset:offset + RECORD.size]
        ))
        offset += RECORD.size

    return records


# The receiver does not receive the sender's operation definitions.
# It tests its own candidate mathematical hypotheses.

def safe_power(x, y):
    if y < 0 or y > 10:
        raise ValueError("Exponent outside learning range")

    result = x ** y

    if abs(result) > 1_000_000_000:
        raise ValueError("Result outside learning range")

    return result


CANDIDATES = {
    "addition": operator.add,
    "multiplication": operator.mul,
    "subtraction": operator.sub,
    "power": safe_power,
}


def infer_symbol_meanings(training_records):
    observations = {}

    for symbol, x, y, result in training_records:
        observations.setdefault(symbol, []).append(
            (x, y, result)
        )

    learned = {}

    for symbol, examples in observations.items():
        surviving = []

        for name, function in CANDIDATES.items():
            matches = True

            for x, y, expected in examples:
                try:
                    if function(x, y) != expected:
                        matches = False
                        break
                except (ValueError, OverflowError):
                    matches = False
                    break

            if matches:
                surviving.append((name, function))

        if len(surviving) == 1:
            learned[symbol] = surviving[0]
        else:
            names = [name for name, _ in surviving]
            raise ValueError(
                f"Symbol {symbol} is ambiguous: {names}"
            )

    return learned


def main():
    print("=" * 58)
    print("PROJECT HELIOS - PROTOTYPE v0.2")
    print("SYMBOLIC MATHEMATICAL LEARNING SIMULATION")
    print("=" * 58)

    print("\n[1] SENDER PREPARES MATHEMATICAL TEACHING EXAMPLES")

    teaching_records = [
        # Symbol 17: examples of an unknown operation
        (17, 1, 1, 2),
        (17, 2, 1, 3),
        (17, 2, 3, 5),

        # Symbol 18: examples of another unknown operation
        (18, 2, 3, 6),
        (18, 3, 4, 12),
        (18, 4, 5, 20),
    ]

    for symbol, x, y, result in teaching_records:
        print(f"  Symbol {symbol}: ({x}, {y}) -> {result}")

    print("\n[2] ENCODING TEACHING DATA INTO BINARY RECORDS")

    teaching_payload = encode_records(teaching_records)
    teaching_packet = build_packet(
        TEACH, 1, teaching_payload
    )

    print(f"  Binary payload: {len(teaching_payload)} bytes")
    print(f"  Complete packet: {len(teaching_packet)} bytes")

    print("\n[3] SIMULATING NOISY COMMUNICATION")

    received = transmit(teaching_packet, 1)

    print(f"  Transmission attempts: {received['attempt']}")
    print(f"  Corrected bit groups: {received['corrected']}")

    print("\n[4] RECEIVER DECODES THE TEACHING DATA")

    if received["type"] != TEACH:
        raise RuntimeError("Unexpected message type")

    decoded_training = decode_records(received["payload"])

    print(f"  Recovered examples: {len(decoded_training)}")

    print("\n[5] RECEIVER INFERS THE UNKNOWN SYMBOLS")

    learned = infer_symbol_meanings(decoded_training)

    for symbol, (name, _) in sorted(learned.items()):
        print(f"  Symbol {symbol} inferred as: {name}")

    print("\n[6] TESTING GENERALISATION")

    # These tests were not included in the teaching examples.
    holdout_tests = [
        (17, 7, 4, 11),
        (18, 7, 4, 28),
    ]

    for symbol, x, y, expected in holdout_tests:
        name, function = learned[symbol]
        prediction = function(x, y)

        if prediction != expected:
            raise RuntimeError("Holdout test failed")

        print(
            f"  Symbol {symbol}: ({x}, {y}) -> "
            f"{prediction} | PASS"
        )

    print("\n[7] FRESH TWO-WAY CHALLENGES")

    rng = random.Random(20261228)

    for index in range(1, 5):
        symbol = rng.choice([17, 18])
        x = rng.randint(5, 15)
        y = rng.randint(2, 9)

        challenge_record = [(symbol, x, y, 0)]
        challenge_payload = encode_records(challenge_record)

        challenge_packet = build_packet(
            CHALLENGE, index + 1, challenge_payload
        )

        challenge_received = transmit(
            challenge_packet, index + 1
        )

        _, _, challenge_data = (
            challenge_received["type"],
            challenge_received["sequence"],
            challenge_received["payload"],
        )

        decoded_challenge = decode_records(challenge_data)
        received_symbol, received_x, received_y, _ = (
            decoded_challenge[0]
        )

        inferred_name, inferred_function = learned[received_symbol]

        # Receiver calculates using its inferred model.
        answer = inferred_function(received_x, received_y)

        response_payload = encode_records([
            (received_symbol, received_x, received_y, answer)
        ])

        response_packet = build_packet(
            RESPONSE, index + 1, response_payload
        )

        response_received = transmit(
            response_packet, index + 10
        )

        if response_received["type"] != RESPONSE:
            raise RuntimeError("Invalid response message")

        response = decode_records(
            response_received["payload"]
        )[0]

        returned_symbol, returned_x, returned_y, returned_answer = (
            response
        )

        # Sender validates against its original operation.
        expected = REFERENCE_OPERATIONS[returned_symbol](
            returned_x, returned_y
        )

        passed = (
            returned_symbol == symbol
            and returned_x == x
            and returned_y == y
            and returned_answer == expected
        )

        if not passed:
            raise RuntimeError("Challenge-response verification failed")

        print(
            f"  Challenge {index}: symbol={symbol}, "
            f"({x}, {y}) -> {returned_answer} "
            f"[{inferred_name}] PASS"
        )

    print("\n" + "=" * 58)
    print("HELIOS v0.2 TEST RESULTS")
    print("=" * 58)
    print("Binary record encoding: PASS")
    print("Noisy-channel recovery: PASS")
    print("Unknown-symbol inference: PASS")
    print("Unseen holdout tests: PASS")
    print("Fresh challenge-response: PASS")
    print("\nInterpretation:")
    print("The receiver inferred two mathematical operations")
    print("from examples and applied them to unseen inputs.")
    print("\nLimitations:")
    print("- Candidate operations were predefined.")
    print("- This is a controlled learning simulation.")
    print("- It does not demonstrate alien communication")
    print("  or general intelligence.")
    print("- No external transmission was performed.")

    print("\nPROJECT HELIOS v0.2: COMPLETE")


if __name__ == "__main__":
    main()
