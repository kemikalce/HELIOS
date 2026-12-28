import struct
import zlib
import random
from itertools import combinations, product

# PROJECT HELIOS v0.5
# Symbolic regression and mathematical relationship discovery.
# Simulation only.

MAGIC = b"HELIOS05"
HEADER = struct.Struct(">8sBHI")
RECORD = struct.Struct(">Biii")

TEACH = 1
CHALLENGE = 2
RESPONSE = 3

SYMBOL = 23

# Receiver's expression search library.
# The receiver is not told which terms the sender uses.
FEATURES = {
    "1": lambda x, y: 1,
    "x": lambda x, y: x,
    "y": lambda x, y: y,
    "x^2": lambda x, y: x**2,
    "xy": lambda x, y: x*y,
    "y^2": lambda x, y: y**2,
    "x^3": lambda x, y: x**3,
    "x^2y": lambda x, y: x**2*y,
    "xy^2": lambda x, y: x*y**2,
    "y^3": lambda x, y: y**3,
}

COEFFICIENTS = range(-5, 6)


def build_packet(message_type, sequence, payload):
    header = HEADER.pack(
        MAGIC, message_type, sequence, len(payload)
    )
    body = header + payload
    crc = zlib.crc32(body) & 0xFFFFFFFF
    return body + struct.pack(">I", crc)


def transmit(packet, sequence):
    bits = [
        (byte >> shift) & 1
        for byte in packet
        for shift in range(7, -1, -1)
    ]

    encoded = [bit for bit in bits for _ in range(3)]

    rng = random.Random(5000 + sequence)
    noisy = [
        bit ^ int(rng.random() < 0.001)
        for bit in encoded
    ]

    recovered = []
    corrected = 0

    for i in range(0, len(noisy), 3):
        group = noisy[i:i+3]
        recovered.append(int(sum(group) >= 2))

        if len(set(group)) > 1:
            corrected += 1

    frame = bytearray()

    for i in range(0, len(recovered), 8):
        value = 0
        for bit in recovered[i:i+8]:
            value = (value << 1) | bit
        frame.append(value)

    frame = bytes(frame)

    if len(frame) < HEADER.size + 4:
        raise ValueError("Incomplete packet")

    magic, msg_type, seq, length = HEADER.unpack(
        frame[:HEADER.size]
    )

    if magic != MAGIC:
        raise ValueError("Invalid packet signature")

    payload = frame[HEADER.size:-4]

    if len(payload) != length:
        raise ValueError("Payload length mismatch")

    received_crc = struct.unpack(">I", frame[-4:])[0]
    actual_crc = zlib.crc32(frame[:-4]) & 0xFFFFFFFF

    if received_crc != actual_crc:
        raise ValueError("CRC verification failed")

    return msg_type, seq, payload, corrected


def encode_records(records):
    payload = bytes([len(records)])

    for symbol, x, y, result in records:
        payload += RECORD.pack(symbol, x, y, result)

    return payload


def decode_records(payload):
    if not payload:
        raise ValueError("Empty payload")

    count = payload[0]

    if len(payload) != 1 + count * RECORD.size:
        raise ValueError("Invalid teaching data")

    records = []

    for i in range(count):
        start = 1 + i * RECORD.size
        records.append(
            RECORD.unpack(payload[start:start+RECORD.size])
        )

    return records


def infer_relationship(records):
    observations = [
        (x, y, result)
        for symbol, x, y, result in records
        if symbol == SYMBOL
    ]

    if len(observations) != len(records):
        raise ValueError("Unexpected symbol in teaching data")

    if len(observations) < 3:
        raise ValueError("Insufficient observations")

    # A model is a tuple of (feature name, coefficient).
    # First search all one-term models, then two-term models.
    # Coefficients are nonzero integers between -5 and 5.

    coefficient_values = [
        c for c in COEFFICIENTS if c != 0
    ]

    solutions = []

    def fits(model):
        for x, y, expected in observations:
            prediction = sum(
                coefficient * FEATURES[name](x, y)
                for name, coefficient in model
            )

            if prediction != expected:
                return False

        return True

    names = list(FEATURES)

    # One-term models.
    for name in names:
        for coefficient in coefficient_values:
            model = ((name, coefficient),)

            if fits(model):
                solutions.append(model)

    # Two-term models.
    for name_a, name_b in combinations(names, 2):
        for coefficient_a, coefficient_b in product(
            coefficient_values, repeat=2
        ):
            model = (
                (name_a, coefficient_a),
                (name_b, coefficient_b),
            )

            if fits(model):
                solutions.append(model)

    if not solutions:
        raise ValueError(
            "No exact model found within the search library"
        )

    # Prefer models with fewer nonzero terms.
    minimum_terms = min(len(model) for model in solutions)

    best = [
        model for model in solutions
        if len(model) == minimum_terms
    ]

    # Remove duplicate representations.
    unique = list(dict.fromkeys(best))

    return unique, len(solutions)


def evaluate_model(model, x, y):
    return sum(
        coefficient * FEATURES[name](x, y)
        for name, coefficient in model
    )


def describe_model(model):
    parts = []

    for name, coefficient in model:
        if coefficient == 1:
            parts.append(name)
        elif coefficient == -1:
            parts.append("-" + name)
        else:
            parts.append(f"{coefficient}*{name}")

    return " + ".join(parts).replace("+ -", "- ")


def main():
    print("=" * 58)
    print("PROJECT HELIOS - PROTOTYPE v0.5")
    print("SYMBOLIC MATHEMATICAL RELATIONSHIP DISCOVERY")
    print("=" * 58)

    print("\n[1] SENDER TEACHES AN UNKNOWN SYMBOL")

    # Sender's private relationship:
    # f(x,y) = x^2 + 2y
    #
    # The receiver does not receive this formula.

    training = [
        (23, 0, 0, 0),
        (23, 1, 0, 1),
        (23, 0, 1, 2),
        (23, 1, 1, 3),
        (23, 2, 0, 4),
        (23, 0, 2, 4),
        (23, 2, 1, 6),
        (23, 1, 2, 5),
    ]

    for symbol, x, y, result in training:
        print(f"  Symbol {symbol}: ({x}, {y}) -> {result}")

    print("\n[2] BINARY TRANSMISSION")

    packet = build_packet(
        TEACH, 1, encode_records(training)
    )

    msg_type, sequence, payload, corrected = transmit(
        packet, 1
    )

    if msg_type != TEACH or sequence != 1:
        raise ValueError("Teaching packet mismatch")

    records = decode_records(payload)

    print("  Recovered observations:", len(records))
    print("  Corrected bit groups:", corrected)
    print("  Packet integrity: PASS")

    print("\n[3] RECEIVER SEARCHES FOR A MATHEMATICAL RULE")

    print("  Candidate features:", len(FEATURES))
    print("  Maximum terms per model: 2")
    print("  Coefficient range: -5 to +5")

    solutions, total = infer_relationship(records)

    print("  Exact fitting models found:", total)
    print("  Simplest models remaining:", len(solutions))

    if len(solutions) > 1:
        print("\n  AMBIGUITY DETECTED")

        for index, model in enumerate(solutions[:10], 1):
            print(f"  Candidate {index}: {describe_model(model)}")

        print("\n  Receiver refuses to claim a unique discovery.")
        print("  More observations are required.")

        raise SystemExit(2)

    discovered = solutions[0]

    print("  Discovered relationship:")
    print("  f(x,y) =", describe_model(discovered))

    print("\n[4] TESTING UNSEEN INPUTS")

    holdouts = [
        (3, 4),
        (5, 2),
        (6, 7),
        (9, 3),
        (12, 8),
    ]

    for x, y in holdouts:
        prediction = evaluate_model(discovered, x, y)

        # Sender's private rule is used only for verification.
        expected = x*x + 2*y

        if prediction != expected:
            raise ValueError(
                f"Prediction failed at ({x},{y})"
            )

        print(f"  ({x}, {y}) -> {prediction} | PASS")

    print("\n[5] TESTING A NEW COMPOSITION")

    # Apply the discovered function to its own output.
    # f(f(2,3),4) = f(10,4) = 108

    first = evaluate_model(discovered, 2, 3)
    nested = evaluate_model(discovered, first, 4)

    if nested != 108:
        raise ValueError("Nested prediction failed")

    print("  First evaluation:", first)
    print("  Nested evaluation:", nested)
    print("  Composition: PASS")

    print("\n[6] RECEIVER CREATES A FRESH CHALLENGE")

    challenge_x = 7
    challenge_y = 6

    challenge = build_packet(
        CHALLENGE,
        2,
        encode_records([
            (SYMBOL, challenge_x, challenge_y, 0)
        ])
    )

    c_type, c_seq, c_payload, _ = transmit(challenge, 2)

    if c_type != CHALLENGE or c_seq != 2:
        raise ValueError("Challenge packet mismatch")

    decoded_challenge = decode_records(c_payload)[0]
    _, received_x, received_y, _ = decoded_challenge

    receiver_prediction = evaluate_model(
        discovered, received_x, received_y
    )

    # Independent sender-side calculation.
    sender_answer = received_x**2 + 2*received_y

    response = build_packet(
        RESPONSE,
        3,
        encode_records([
            (SYMBOL, received_x, received_y, sender_answer)
        ])
    )

    r_type, r_seq, r_payload, _ = transmit(response, 3)

    if r_type != RESPONSE or r_seq != 3:
        raise ValueError("Response packet mismatch")

    returned = decode_records(r_payload)[0][3]

    if receiver_prediction != returned:
        raise ValueError("Response verification failed")

    print(f"  Challenge: f({received_x},{received_y})")
    print("  Receiver prediction:", receiver_prediction)
    print("  Sender response:", returned)
    print("  Verification: PASS")

    print("\n" + "=" * 58)
    print("HELIOS v0.5 TEST RESULTS")
    print("=" * 58)
    print("Binary transmission: PASS")
    print("Observation recovery: PASS")
    print("Expression search: PASS")
    print("Unseen predictions: PASS")
    print("Nested composition: PASS")
    print("Two-way verification: PASS")

    print("\nSCIENTIFIC LIMITATIONS")
    print("- The receiver has a predefined feature library.")
    print("- It searches only models with at most two terms.")
    print("- Coefficients are restricted to -5 through +5.")
    print("- A unique result means unique within this search space,")
    print("  not unique among every possible mathematical function.")
    print("- The sender's hidden formula is used for verification.")

    print("\nPROJECT HELIOS v0.5: COMPLETE")
    print("No external transmission was performed.")


if __name__ == "__main__":
    main()
