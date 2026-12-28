import struct
import zlib
import random
import operator

# PROJECT HELIOS v0.3
# Compositional mathematical language simulation.
# No external transmission.

MAGIC = b"HELIOS03"
HEADER = struct.Struct(">8sBHI")

TEACH = 1
CHALLENGE = 2
RESPONSE = 3

NUM = 1
APPLY = 2

SYMBOL_ADD = 17
SYMBOL_MULTIPLY = 18

SENDER_OPERATIONS = {
    SYMBOL_ADD: operator.add,
    SYMBOL_MULTIPLY: operator.mul,
}

# Receiver's candidate hypotheses.
CANDIDATES = {
    "addition": operator.add,
    "multiplication": operator.mul,
    "subtraction": operator.sub,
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
        decoded.append(1 if sum(group) >= 2 else 0)

        if len(set(group)) > 1:
            corrected += 1

    return decoded, corrected


def build_packet(message_type, sequence, payload):
    header = HEADER.pack(
        MAGIC, message_type, sequence, len(payload)
    )
    body = header + payload
    crc = zlib.crc32(body) & 0xFFFFFFFF

    return body + struct.pack(">I", crc)


def read_packet(frame):
    if len(frame) < HEADER.size + 4:
        raise ValueError("Packet too short")

    magic, message_type, sequence, length = (
        HEADER.unpack(frame[:HEADER.size])
    )

    if magic != MAGIC:
        raise ValueError("Invalid HELIOS signature")

    payload = frame[HEADER.size:-4]

    if len(payload) != length:
        raise ValueError("Payload length mismatch")

    received_crc = struct.unpack(">I", frame[-4:])[0]
    actual_crc = zlib.crc32(frame[:-4]) & 0xFFFFFFFF

    if received_crc != actual_crc:
        raise ValueError("CRC verification failed")

    return message_type, sequence, payload


def transmit(packet, sequence):
    original = bytes_to_bits(packet)
    encoded = repeat_encode(original)

    rng = random.Random(3000 + sequence)
    noisy = [
        bit ^ (1 if rng.random() < 0.001 else 0)
        for bit in encoded
    ]

    recovered, corrected = majority_decode(noisy)
    frame = bits_to_bytes(recovered)

    message_type, seq, payload = read_packet(frame)

    return message_type, seq, payload, corrected


# Mathematical expression tree:
#
# Number:  (NUM, value)
# Operation: (APPLY, symbol, left_expression, right_expression)
#
# Example:
# (7 + 4) * 3
# becomes:
# (APPLY, 18,
#     (APPLY, 17, (NUM, 7), (NUM, 4)),
#     (NUM, 3))


def number(value):
    return (NUM, value)


def apply(symbol, left, right):
    return (APPLY, symbol, left, right)


def encode_expression(expression):
    tag = expression[0]

    if tag == NUM:
        return struct.pack(">Bi", NUM, expression[1])

    if tag == APPLY:
        symbol, left, right = expression[1:]

        return (
            struct.pack(">BB", APPLY, symbol)
            + encode_expression(left)
            + encode_expression(right)
        )

    raise ValueError("Unknown expression node")


def decode_expression(data, offset=0, depth=0):
    if depth > 30:
        raise ValueError("Expression nesting too deep")

    if offset >= len(data):
        raise ValueError("Unexpected end of expression")

    tag = data[offset]
    offset += 1

    if tag == NUM:
        if offset + 4 > len(data):
            raise ValueError("Incomplete number")

        value = struct.unpack(">i", data[offset:offset + 4])[0]
        return number(value), offset + 4

    if tag == APPLY:
        if offset >= len(data):
            raise ValueError("Missing operation symbol")

        symbol = data[offset]
        offset += 1

        left, offset = decode_expression(data, offset, depth + 1)
        right, offset = decode_expression(data, offset, depth + 1)

        return apply(symbol, left, right), offset

    raise ValueError(f"Unknown expression tag: {tag}")


def evaluate(expression, operations):
    tag = expression[0]

    if tag == NUM:
        return expression[1]

    if tag == APPLY:
        symbol, left, right = expression[1:]

        if symbol not in operations:
            raise ValueError(f"Unknown operation: {symbol}")

        a = evaluate(left, operations)
        b = evaluate(right, operations)

        return operations[symbol](a, b)

    raise ValueError("Invalid expression")


def infer_operations(records):
    observations = {}

    for symbol, x, y, result in records:
        observations.setdefault(symbol, []).append(
            (x, y, result)
        )

    learned = {}

    for symbol, examples in observations.items():
        matches = []

        for name, function in CANDIDATES.items():
            valid = True

            for x, y, expected in examples:
                if function(x, y) != expected:
                    valid = False
                    break

            if valid:
                matches.append((name, function))

        if len(matches) != 1:
            raise ValueError(
                f"Ambiguous symbol {symbol}: "
                f"{[name for name, _ in matches]}"
            )

        learned[symbol] = matches[0]

    return learned


def encode_teaching(records):
    payload = bytes([len(records)])

    for symbol, x, y, result in records:
        payload += struct.pack(">Biii", symbol, x, y, result)

    return payload


def decode_teaching(payload):
    if not payload:
        raise ValueError("Empty teaching payload")

    count = payload[0]
    record_size = struct.calcsize(">Biii")

    if len(payload) != 1 + count * record_size:
        raise ValueError("Invalid teaching data")

    records = []

    offset = 1

    for _ in range(count):
        records.append(
            struct.unpack(
                ">Biii",
                payload[offset:offset + record_size]
            )
        )
        offset += record_size

    return records


def show_expression(expression):
    if expression[0] == NUM:
        return str(expression[1])

    _, symbol, left, right = expression

    symbol_text = {
        SYMBOL_ADD: "+",
        SYMBOL_MULTIPLY: "*",
    }.get(symbol, f"OP{symbol}")

    return (
        "(" + show_expression(left)
        + " " + symbol_text + " "
        + show_expression(right) + ")"
    )


def send_expression(message_type, sequence, expression):
    payload = encode_expression(expression)
    packet = build_packet(message_type, sequence, payload)

    received_type, received_seq, received_payload, corrected = (
        transmit(packet, sequence)
    )

    if received_type != message_type or received_seq != sequence:
        raise ValueError("Packet identity mismatch")

    decoded, offset = decode_expression(received_payload)

    if offset != len(received_payload):
        raise ValueError("Unexpected trailing expression data")

    return decoded, corrected


def main():
    print("=" * 58)
    print("PROJECT HELIOS - PROTOTYPE v0.3")
    print("COMPOSITIONAL MATHEMATICAL LANGUAGE")
    print("=" * 58)

    print("\n[1] TEACHING THE RECEIVER")

    teaching = [
        (17, 1, 1, 2),
        (17, 2, 1, 3),
        (17, 2, 3, 5),
        (18, 2, 3, 6),
        (18, 3, 4, 12),
        (18, 4, 5, 20),
    ]

    packet = build_packet(TEACH, 1, encode_teaching(teaching))
    msg_type, seq, payload, corrected = transmit(packet, 1)

    if msg_type != TEACH:
        raise ValueError("Teaching message type mismatch")

    records = decode_teaching(payload)
    learned = infer_operations(records)

    for symbol, (name, _) in sorted(learned.items()):
        print(f"  Symbol {symbol} inferred as {name}")

    receiver_operations = {
        symbol: function
        for symbol, (_, function) in learned.items()
    }

    print(f"  Teaching records recovered: {len(records)}")
    print(f"  Corrected bit groups: {corrected}")

    print("\n[2] SENDER SENDS A NESTED EXPRESSION")

    sender_expression = apply(
        18,
        apply(17, number(7), number(4)),
        number(3)
    )

    print("  Expression:", show_expression(sender_expression))

    decoded, corrected = send_expression(
        CHALLENGE, 2, sender_expression
    )

    print("  Receiver reconstructed:", show_expression(decoded))

    receiver_answer = evaluate(decoded, receiver_operations)

    print("  Receiver calculates:", receiver_answer)

    sender_expected = evaluate(
        sender_expression, SENDER_OPERATIONS
    )

    if receiver_answer != sender_expected:
        raise RuntimeError("Compositional challenge failed")

    print("  Sender verification: PASS")

    print("\n[3] TESTING A DEEPER EXPRESSION")

    deeper_expression = apply(
        17,
        apply(
            18,
            apply(17, number(2), number(3)),
            number(4)
        ),
        number(5)
    )

    print("  Expression:", show_expression(deeper_expression))

    decoded_deeper, _ = send_expression(
        CHALLENGE, 3, deeper_expression
    )

    deeper_answer = evaluate(
        decoded_deeper, receiver_operations
    )

    expected_deeper = evaluate(
        deeper_expression, SENDER_OPERATIONS
    )

    print("  Receiver calculates:", deeper_answer)

    if deeper_answer != expected_deeper:
        raise RuntimeError("Nested expression test failed")

    print("  Deeper composition: PASS")

    print("\n[4] RECEIVER CREATES ITS OWN CHALLENGE")

    receiver_challenge = apply(
        17,
        apply(18, number(3), number(4)),
        number(5)
    )

    print("  Receiver sends:", show_expression(receiver_challenge))

    sender_decoded, _ = send_expression(
        CHALLENGE, 4, receiver_challenge
    )

    sender_answer = evaluate(
        sender_decoded, SENDER_OPERATIONS
    )

    response_expression = number(sender_answer)

    returned_response, _ = send_expression(
        RESPONSE, 5, response_expression
    )

    returned_answer = evaluate(
        returned_response, receiver_operations
    )

    expected_response = evaluate(
        receiver_challenge, SENDER_OPERATIONS
    )

    if returned_answer != expected_response:
        raise RuntimeError("Reverse exchange failed")

    print("  Sender's answer:", returned_answer)
    print("  Receiver verification: PASS")

    print("\n" + "=" * 58)
    print("HELIOS v0.3 TEST RESULTS")
    print("=" * 58)
    print("Symbol inference: PASS")
    print("Expression-tree encoding: PASS")
    print("Expression-tree decoding: PASS")
    print("Nested mathematical composition: PASS")
    print("Deeper expression composition: PASS")
    print("Reverse challenge-response: PASS")

    print("\nLIMITATIONS")
    print("- The expression-tree format is predefined.")
    print("- The receiver learns operation meanings,")
    print("  but does not invent its own grammar.")
    print("- Both sides share the structural encoding rules.")
    print("- This is not evidence of extraterrestrial contact.")

    print("\nPROJECT HELIOS v0.3: COMPLETE")
    print("No external transmission was performed.")


if __name__ == "__main__":
    main()
