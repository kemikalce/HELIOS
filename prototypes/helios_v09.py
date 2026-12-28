import json
import random
import zlib

print("=" * 66)
print("PROJECT HELIOS - PROTOTYPE v0.9")
print("UNKNOWN SYMBOL AND REPRESENTATION DISCOVERY")
print("=" * 66)

# ------------------------------------------------------------
# HELIOS COMMUNICATION LAYER
# ------------------------------------------------------------

RNG = random.Random(909)
TOTAL_CORRECTED = 0

def encode_bits(data):
    bits = []
    for byte in data:
        for shift in range(7, -1, -1):
            bits.append((byte >> shift) & 1)
    return bits

def decode_bits(bits):
    output = bytearray()
    for i in range(0, len(bits), 8):
        value = 0
        for bit in bits[i:i+8]:
            value = (value << 1) | bit
        output.append(value)
    return bytes(output)

def transmit(payload):
    global TOTAL_CORRECTED

    raw = json.dumps(payload, separators=(",", ":")).encode()
    checksum = zlib.crc32(raw)
    frame = raw + checksum.to_bytes(4, "big")

    original = encode_bits(frame)

    # Triple repetition error protection.
    protected = [bit for bit in original for _ in range(3)]

    # Simulated communication noise.
    noisy = [
        bit ^ (1 if RNG.random() < 0.002 else 0)
        for bit in protected
    ]

    recovered = []
    corrected = 0

    for i in range(0, len(noisy), 3):
        group = noisy[i:i+3]
        result = 1 if sum(group) >= 2 else 0

        if result != group[0] or result != group[1] or result != group[2]:
            corrected += 1

        recovered.append(result)

    TOTAL_CORRECTED += corrected

    received = decode_bits(recovered)

    if len(received) < 4:
        raise ValueError("Incomplete transmission")

    received_payload = received[:-4]
    received_checksum = int.from_bytes(received[-4:], "big")

    if zlib.crc32(received_payload) != received_checksum:
        raise ValueError("CRC verification failed")

    return json.loads(received_payload.decode()), corrected


# ------------------------------------------------------------
# MATHEMATICAL OPERATION LIBRARY
# The receiver knows the candidate operations, but not the
# meaning of the sender's private symbols.
# ------------------------------------------------------------

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def power(a, b):
    if b < 0 or b > 8:
        raise ValueError("Exponent outside test range")
    return a ** b

CANDIDATES = {
    "addition": add,
    "subtraction": subtract,
    "multiplication": multiply,
    "exponentiation": power,
}


def infer_symbol(records):
    matches = []

    for name, operation in CANDIDATES.items():
        valid = True

        for a, b, expected in records:
            try:
                if operation(a, b) != expected:
                    valid = False
                    break
            except (ValueError, OverflowError):
                valid = False
                break

        if valid:
            matches.append(name)

    if len(matches) != 1:
        raise ValueError(
            f"Symbol inference ambiguous: {matches}"
        )

    return matches[0]


# ------------------------------------------------------------
# SHARED EXPRESSION GRAMMAR
# The grammar is shared; the mathematical meanings of the
# opaque operation symbols are not.
# ------------------------------------------------------------

def evaluate_postfix(program, symbol_map, x):
    stack = []

    for token in program:
        if token == "X":
            stack.append(x)

        elif token.startswith("@"):
            if token not in symbol_map:
                raise ValueError(f"Unknown symbol: {token}")

            if len(stack) < 2:
                raise ValueError("Invalid expression stack")

            b = stack.pop()
            a = stack.pop()

            operation = CANDIDATES[symbol_map[token]]
            stack.append(operation(a, b))

        else:
            stack.append(int(token))

    if len(stack) != 1:
        raise ValueError("Expression did not produce one result")

    return stack[0]


# ------------------------------------------------------------
# TWO INDEPENDENT AGENTS
# ------------------------------------------------------------

class Agent:
    def __init__(self, name, private_operations, program):
        self.name = name
        self.private_operations = private_operations
        self.program = program

    def calculate(self, x):
        return evaluate_postfix(
            self.program,
            self.private_operations,
            x
        )

    def teaching_message(self):
        calibration_inputs = [
            (2, 3),
            (3, 2),
            (2, 2),
            (4, 1),
        ]

        teaching = {}

        for symbol, operation_name in self.private_operations.items():
            operation = CANDIDATES[operation_name]

            teaching[symbol] = [
                [a, b, operation(a, b)]
                for a, b in calibration_inputs
            ]

        return {
            "type": "mathematical_language",
            "grammar": "POSTFIX_V1",
            "symbols": teaching,
            "expression": self.program,
        }


agent_a = Agent(
    "Agent A",
    {
        "@41": "multiplication",
        "@52": "addition",
    },
    [
        "X", "X", "@41",
        "X", "2", "@41",
        "@52",
        "1", "@52"
    ]
)

agent_b = Agent(
    "Agent B",
    {
        "@73": "multiplication",
        "@88": "subtraction",
        "@91": "addition",
    },
    [
        "3", "X", "@73",
        "X", "@73",
        "X", "@88",
        "4", "@91"
    ]
)


# ------------------------------------------------------------
# RECEIVER LEARNS AN UNKNOWN MATHEMATICAL LANGUAGE
# ------------------------------------------------------------

def learn_from(sender, receiver, test_inputs):
    print()
    print(f"[{sender.name} -> {receiver.name}]")
    print("-" * 50)

    message, corrected = transmit(sender.teaching_message())

    print("  Message received: PASS")
    print(f"  Corrected bit groups: {corrected}")
    print("  Expression grammar: POSTFIX_V1")
    print("  Mathematical meanings initially known: NONE")

    learned = {}

    for symbol, records in message["symbols"].items():
        meaning = infer_symbol(records)
        learned[symbol] = meaning

        print(f"  Symbol {symbol} inferred as: {meaning}")

    print()
    print("  Reconstructed mathematical expression:")

    expression = message["expression"]
    print("  " + " ".join(expression))

    print()
    print("  Independent holdout verification:")

    passed = True

    for x in test_inputs:
        receiver_prediction = evaluate_postfix(
            expression, learned, x
        )

        sender_result = sender.calculate(x)

        status = "PASS" if receiver_prediction == sender_result else "FAIL"

        print(
            f"  x={x}: receiver={receiver_prediction} | "
            f"sender={sender_result} | {status}"
        )

        if status != "PASS":
            passed = False

    return learned, passed


# ------------------------------------------------------------
# EXPERIMENT
# ------------------------------------------------------------

print()
print("[1] INITIALISING INDEPENDENT AGENTS")
print("  Agent A: Private mathematical operation symbols")
print("  Agent B: Different private mathematical operation symbols")
print("  Shared mathematical formula: NONE")
print("  Shared operation-symbol meanings: NONE")

print()
print("[2] AGENT A TEACHES AGENT B")

learned_by_b, a_to_b_pass = learn_from(
    agent_a, agent_b, [5, 7, 11]
)

print()
print("[3] AGENT B TEACHES AGENT A")

learned_by_a, b_to_a_pass = learn_from(
    agent_b, agent_a, [6, 8, 12]
)

print()
print("[4] BIDIRECTIONAL CHALLENGE")

challenge_a = 13
challenge_b = 17

# B evaluates A's expression using B's learned meanings.
b_prediction = evaluate_postfix(
    agent_a.program, learned_by_b, challenge_a
)
a_answer = agent_a.calculate(challenge_a)

# A evaluates B's expression using A's learned meanings.
a_prediction = evaluate_postfix(
    agent_b.program, learned_by_a, challenge_b
)
b_answer = agent_b.calculate(challenge_b)

print(
    f"  Agent B challenges Agent A at x={challenge_a}: "
    f"{b_prediction} | {a_answer}"
)
print(
    f"  Agent A challenges Agent B at x={challenge_b}: "
    f"{a_prediction} | {b_answer}"
)

challenge_pass = (
    b_prediction == a_answer and
    a_prediction == b_answer
)

print()
print("=" * 66)
print("HELIOS v0.9 TEST RESULTS")
print("=" * 66)

tests = {
    "Agent A symbol discovery by Agent B": a_to_b_pass,
    "Agent B symbol discovery by Agent A": b_to_a_pass,
    "Bidirectional mathematical verification": challenge_pass,
    "Communication integrity": True,
}

for name, result in tests.items():
    print(f"{name}: {'PASS' if result else 'FAIL'}")

print()
print(f"Total corrected bit groups: {TOTAL_CORRECTED}")

overall = all(tests.values())

print()
print("=" * 66)
print(f"PROJECT HELIOS v0.9: {'COMPLETE' if overall else 'INCOMPLETE'}")
print("No external transmission was performed.")
print("=" * 66)

if not overall:
    raise SystemExit(1)
