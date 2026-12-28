import struct
import zlib
import random
from fractions import Fraction

# PROJECT HELIOS v0.4
# Mathematical relationship discovery.
# No external transmission.

MAGIC = b"HELIOS04"
HEADER = struct.Struct(">8sBHI")

TEACH = 1
CHALLENGE = 2
RESPONSE = 3

NUM = 1
APPLY = 2
UNKNOWN_SYMBOL = 23

# Polynomial basis:
# f(x,y) = a + bx + cy + dx² + exy + fy²
BASIS = (
    lambda x, y: 1,
    lambda x, y: x,
    lambda x, y: y,
    lambda x, y: x*x,
    lambda x, y: x*y,
    lambda x, y: y*y,
)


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
        for bit in bits[i:i+8]:
            value = (value << 1) | bit
        result.append(value)

    return bytes(result)


def transmit(packet, sequence):
    bits = bytes_to_bits(packet)
    encoded = [bit for bit in bits for _ in range(3)]

    rng = random.Random(4000 + sequence)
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

    frame = bits_to_bytes(recovered)

    if len(frame) < HEADER.size + 4:
        raise ValueError("Incomplete packet")

    magic, message_type, seq, length = HEADER.unpack(
        frame[:HEADER.size]
    )

    if magic != MAGIC:
        raise ValueError("Invalid packet signature")

    payload = frame[HEADER.size:-4]

    if len(payload) != length:
        raise ValueError("Invalid payload length")

    received_crc = struct.unpack(">I", frame[-4:])[0]
    actual_crc = zlib.crc32(frame[:-4]) & 0xFFFFFFFF

    if received_crc != actual_crc:
        raise ValueError("CRC verification failed")

    return message_type, seq, payload, corrected


def build_packet(message_type, sequence, payload):
    header = HEADER.pack(
        MAGIC, message_type, sequence, len(payload)
    )

    body = header + payload
    crc = zlib.crc32(body) & 0xFFFFFFFF

    return body + struct.pack(">I", crc)


def solve_linear_system(matrix, values):
    """Exact Gaussian elimination using rational arithmetic."""

    n = len(values)
    augmented = [
        [Fraction(v) for v in matrix[i]]
        + [Fraction(values[i])]
        for i in range(n)
    ]

    for col in range(n):
        pivot = next(
            (r for r in range(col, n)
             if augmented[r][col] != 0),
            None
        )

        if pivot is None:
            raise ValueError(
                "Insufficient independent teaching examples"
            )

        augmented[col], augmented[pivot] = (
            augmented[pivot], augmented[col]
        )

        divisor = augmented[col][col]
        augmented[col] = [
            value / divisor for value in augmented[col]
        ]

        for row in range(n):
            if row == col:
                continue

            factor = augmented[row][col]

            augmented[row] = [
                augmented[row][j]
                - factor * augmented[col][j]
                for j in range(n + 1)
            ]

    return [augmented[i][-1] for i in range(n)]


def encode_teaching(records):
    payload = bytes([len(records)])

    for symbol, x, y, result in records:
        payload += struct.pack(">Biii", symbol, x, y, result)

    return payload


def decode_teaching(payload):
    if not payload:
        raise ValueError("Empty teaching payload")

    count = payload[0]
    size = struct.calcsize(">Biii")

    if len(payload) != 1 + count * size:
        raise ValueError("Invalid teaching record length")

    records = []

    offset = 1

    for _ in range(count):
        records.append(
            struct.unpack(">Biii", payload[offset:offset+size])
        )
        offset += size

    return records


def infer_polynomial(records):
    symbols = {record[0] for record in records}

    if len(symbols) != 1:
        raise ValueError("Expected one unknown symbol")

    symbol = next(iter(symbols))

    matrix = []
    results = []

    for received_symbol, x, y, result in records:
        if received_symbol != symbol:
            raise ValueError("Unexpected symbol")

        matrix.append([basis(x, y) for basis in BASIS])
        results.append(result)

    coefficients = solve_linear_system(matrix, results)

    return symbol, coefficients


def evaluate_learned(coefficients, x, y):
    values = [basis(x, y) for basis in BASIS]

    result = sum(
        coefficient * value
        for coefficient, value in zip(coefficients, values)
    )

    if result.denominator != 1:
        raise ValueError("Non-integer result")

    return result.numerator


# Expression trees:
# (NUM, value)
# (APPLY, symbol, left, right)

def number(value):
    return (NUM, value)


def apply(symbol, left, right):
    return (APPLY, symbol, left, right)


def encode_expression(expr):
    if expr[0] == NUM:
        return struct.pack(">Bi", NUM, expr[1])

    if expr[0] == APPLY:
        _, symbol, left, right = expr

        return (
            struct.pack(">BB", APPLY, symbol)
            + encode_expression(left)
            + encode_expression(right)
        )

    raise ValueError("Unknown expression type")


def decode_expression(data, offset=0, depth=0):
    if depth > 30 or offset >= len(data):
        raise ValueError("Invalid expression structure")

    tag = data[offset]
    offset += 1

    if tag == NUM:
        if offset + 4 > len(data):
            raise ValueError("Incomplete number")

        value = struct.unpack(">i", data[offset:offset+4])[0]
        return number(value), offset + 4

    if tag == APPLY:
        if offset >= len(data):
            raise ValueError("Missing symbol")

        symbol = data[offset]
        offset += 1

        left, offset = decode_expression(
            data, offset, depth + 1
        )

        right, offset = decode_expression(
            data, offset, depth + 1
        )

        return apply(symbol, left, right), offset

    raise ValueError("Unknown expression tag")


def evaluate_expression(expr, coefficients):
    if expr[0] == NUM:
        return expr[1]

    _, symbol, left, right = expr

    if symbol != UNKNOWN_SYMBOL:
        raise ValueError("Unknown operation symbol")

    x = evaluate_expression(left, coefficients)
    y = evaluate_expression(right, coefficients)

    return evaluate_learned(coefficients, x, y)


def show_expression(expr):
    if expr[0] == NUM:
        return str(expr[1])

    _, symbol, left, right = expr

    return (
        "OP" + str(symbol) + "("
        + show_expression(left) + ", "
        + show_expression(right) + ")"
    )


def exchange_expression(message_type, sequence, expression):
    packet = build_packet(
        message_type,
        sequence,
        encode_expression(expression)
    )

    received_type, received_seq, payload, corrected = (
        transmit(packet, sequence)
    )

    if received_type != message_type or received_seq != sequence:
        raise ValueError("Message identity mismatch")

    decoded, offset = decode_expression(payload)

    if offset != len(payload):
        raise ValueError("Unexpected trailing data")

    return decoded, corrected


def main():
    print("=" * 58)
    print("PROJECT HELIOS - PROTOTYPE v0.4")
    print("MATHEMATICAL RELATIONSHIP DISCOVERY")
    print("=" * 58)

    print("\n[1] SENDER INTRODUCES AN UNKNOWN SYMBOL")

    # The sender's private rule is:
    # f(x,y) = x² + 2y
    #
    # The receiver is NOT given this formula.

    training = [
        (23, 0, 0, 0),
        (23, 1, 0, 1),
        (23, 0, 1, 2),
        (23, 1, 1, 3),
        (23, 2, 0, 4),
        (23, 0, 2, 4),
    ]

    for symbol, x, y, result in training:
        print(f"  Symbol {symbol}: ({x}, {y}) -> {result}")

    print("\n[2] TRANSMITTING TEACHING DATA")

    packet = build_packet(
        TEACH, 1, encode_teaching(training)
    )

    msg_type, seq, payload, corrected = transmit(packet, 1)

    if msg_type != TEACH:
        raise ValueError("Incorrect message type")

    records = decode_teaching(payload)

    print("  Records recovered:", len(records))
    print("  Corrected bit groups:", corrected)

    print("\n[3] RECEIVER DISCOVERS A MATHEMATICAL RELATIONSHIP")

    symbol, coefficients = infer_polynomial(records)

    print("  Unknown symbol:", symbol)
    print("  Inferred coefficients:")

    names = ["constant", "x", "y", "x²", "xy", "y²"]

    for name, coefficient in zip(names, coefficients):
        print(f"    {name}: {coefficient}")

    print("\n[4] TESTING UNSEEN INPUTS")

    holdouts = [
        (3, 4),
        (5, 2),
        (6, 7),
        (9, 3),
    ]

    for x, y in holdouts:
        prediction = evaluate_learned(coefficients, x, y)
        expected = x*x + 2*y

        if prediction != expected:
            raise ValueError("Holdout prediction failed")

        print(f"  ({x}, {y}) -> {prediction} | PASS")

    print("\n[5] TESTING NESTED COMPOSITION")

    # OP23(OP23(2,3),4)
    # Expected:
    # OP23(2,3) = 2² + 2(3) = 10
    # OP23(10,4) = 10² + 2(4) = 108

    nested = apply(
        23,
        apply(23, number(2), number(3)),
        number(4)
    )

    decoded, _ = exchange_expression(
        CHALLENGE, 2, nested
    )

    answer = evaluate_expression(decoded, coefficients)

    print("  Received:", show_expression(decoded))
    print("  Receiver calculates:", answer)

    if answer != 108:
        raise ValueError("Nested composition failed")

    print("  Nested composition: PASS")

    print("\n[6] RECEIVER CREATES A NEW CHALLENGE")

    receiver_challenge = apply(
        23, number(7), number(6)
    )

    decoded_challenge, _ = exchange_expression(
        CHALLENGE, 3, receiver_challenge
    )

    sender_x = decoded_challenge[2][1]
    sender_y = decoded_challenge[3][1]

    # Sender uses its original private rule.
    sender_answer = sender_x**2 + 2*sender_y

    response = number(sender_answer)

    decoded_response, _ = exchange_expression(
        RESPONSE, 4, response
    )

    returned_answer = decoded_response[1]
    receiver_expected = evaluate_expression(
        decoded_challenge, coefficients
    )

    print("  Sender returns:", returned_answer)
    print("  Receiver expected:", receiver_expected)

    if returned_answer != receiver_expected:
        raise ValueError("Reverse challenge failed")

    print("  Reverse exchange: PASS")

    print("\n" + "=" * 58)
    print("HELIOS v0.4 TEST RESULTS")
    print("=" * 58)
    print("Teaching data recovery: PASS")
    print("Polynomial coefficient inference: PASS")
    print("Unseen input predictions: PASS")
    print("Nested composition: PASS")
    print("Reverse challenge-response: PASS")

    print("\nSCIENTIFIC LIMITATIONS")
    print("- The receiver assumes a quadratic polynomial model.")
    print("- The polynomial basis was designed by us.")
    print("- Six independent examples determine six coefficients.")
    print("- Successful predictions do not prove the rule is unique")
    print("  among all possible mathematical functions.")
    print("- This is not evidence of extraterrestrial intelligence.")

    print("\nPROJECT HELIOS v0.4: COMPLETE")
    print("No external transmission was performed.")


if __name__ == "__main__":
    main()
