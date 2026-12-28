import itertools
import struct
import zlib
import random

print("=" * 60)
print("PROJECT HELIOS - PROTOTYPE v0.7")
print("ADAPTIVE HYPOTHESIS DISCOVERY")
print("=" * 60)

# ---------------------------------------------------------
# 1. SENDER'S PRIVATE RULE
# ---------------------------------------------------------

def sender_rule(x):
    return x**2 + 3*x + 2


# ---------------------------------------------------------
# 2. COMMUNICATION CHANNEL
# ---------------------------------------------------------

def transmit(payload, seed=707):
    magic = b"HELIOS07"
    checksum = zlib.crc32(payload) & 0xffffffff

    packet = struct.pack(
        ">8sII", magic, len(payload), checksum
    ) + payload

    bits = [
        (byte >> shift) & 1
        for byte in packet
        for shift in range(7, -1, -1)
    ]

    protected = []
    for bit in bits:
        protected.extend([bit, bit, bit])

    rng = random.Random(seed)
    received = []

    for bit in protected:
        if rng.random() < 0.005:
            bit ^= 1
        received.append(bit)

    decoded_bits = []
    corrected = 0

    for i in range(0, len(received), 3):
        group = received[i:i+3]
        if len(group) != 3:
            continue

        if len(set(group)) > 1:
            corrected += 1

        decoded_bits.append(
            1 if sum(group) >= 2 else 0
        )

    decoded = bytearray()

    for i in range(0, len(decoded_bits), 8):
        value = 0
        for bit in decoded_bits[i:i+8]:
            value = (value << 1) | bit
        decoded.append(value)

    header_size = struct.calcsize(">8sII")

    if len(decoded) < header_size:
        raise ValueError("Incomplete packet")

    received_magic, length, received_crc = struct.unpack(
        ">8sII", decoded[:header_size]
    )

    recovered = bytes(decoded[header_size:header_size+length])

    valid = (
        received_magic == magic
        and len(recovered) == length
        and (zlib.crc32(recovered) & 0xffffffff) == received_crc
    )

    if not valid:
        raise ValueError("Packet integrity failure")

    return recovered, corrected


# ---------------------------------------------------------
# 3. INITIAL OBSERVATIONS
# ---------------------------------------------------------

observations = [
    (0, sender_rule(0)),
    (1, sender_rule(1)),
    (2, sender_rule(2)),
]

print("\n[1] INITIAL TEACHING DATA")

initial_payload = ";".join(
    f"{x},{y}" for x, y in observations
).encode()

recovered, corrected = transmit(initial_payload)

observations = [
    tuple(map(int, record.split(",")))
    for record in recovered.decode().split(";")
]

for x, y in observations:
    print(f"  Observation: f({x}) = {y}")

print("\n[2] BINARY TRANSMISSION")
print(f"  Recovered observations: {len(observations)}")
print(f"  Corrected bit groups: {corrected}")
print("  Packet integrity: PASS")


# ---------------------------------------------------------
# 4. INITIAL MODEL LIBRARY
# ---------------------------------------------------------

def evaluate(coefficients, x):
    a, b, c, d = coefficients
    return a + b*x + c*x**2 + d*x**3


def format_model(coefficients):
    labels = ["", "x", "x^2", "x^3"]
    parts = []

    for coefficient, label in zip(coefficients, labels):
        if coefficient == 0:
            continue

        if label == "":
            term = str(abs(coefficient))
        else:
            magnitude = "" if abs(coefficient) == 1 else str(abs(coefficient))
            term = magnitude + label

        if not parts:
            parts.append(
                ("-" if coefficient < 0 else "") + term
            )
        else:
            parts.append(
                (" - " if coefficient < 0 else " + ") + term
            )

    return "".join(parts) if parts else "0"


print("\n[3] INITIAL HYPOTHESIS SEARCH")

simple_models = []

for power in range(4):
    for coefficient in range(-5, 6):
        if coefficient == 0:
            continue

        model = tuple(
            coefficient if i == power else 0
            for i in range(4)
        )

        if all(
            evaluate(model, x) == y
            for x, y in observations
        ):
            simple_models.append(model)

print("  Initial model library: single-term polynomials")

if simple_models:
    print(f"  Matching models: {len(simple_models)}")
else:
    print("  Matching models: 0")
    print("  No existing model explains all observations.")
    print("  Receiver identifies a model-space limitation.")


# ---------------------------------------------------------
# 5. ADAPTIVE EXPANSION
# ---------------------------------------------------------

print("\n[4] EXPANDING THE HYPOTHESIS SPACE")

print("  Original search: one polynomial term")
print("  Expanded search: combinations of up to four terms")
print("  Coefficient range: -5 to +5")
print("  Polynomial basis: 1, x, x^2, x^3")

candidate_models = []

for coefficients in itertools.product(range(-5, 6), repeat=4):
    if coefficients == (0, 0, 0, 0):
        continue

    if all(
        evaluate(coefficients, x) == y
        for x, y in observations
    ):
        candidate_models.append(coefficients)

print(f"  Expanded candidate models: {len(candidate_models)}")

if not candidate_models:
    raise SystemExit("No model found in expanded search space.")


# ---------------------------------------------------------
# 6. ACTIVE QUERY SELECTION
# ---------------------------------------------------------

print("\n[5] RECEIVER SELECTS INFORMATIVE QUESTIONS")

used_inputs = {x for x, _ in observations}
query_budget = 5
query_count = 0

while len(candidate_models) > 1 and query_count < query_budget:

    available = [
        x for x in range(3, 13)
        if x not in used_inputs
    ]

    scored = []

    for x in available:
        groups = {}

        for model in candidate_models:
            prediction = evaluate(model, x)
            groups.setdefault(prediction, 0)
            groups[prediction] += 1

        distinct = len(groups)
        largest_group = max(groups.values())

        # Prefer more distinct predictions and smaller
        # worst-case remaining ambiguity.
        scored.append(
            (distinct, -largest_group, -x, x)
        )

    if not scored:
        break

    selected_x = max(scored)[3]

    predictions = {
        evaluate(model, selected_x)
        for model in candidate_models
    }

    print(f"\n  Query {query_count + 1}:")
    print(f"  Receiver selects x={selected_x}")
    print(f"  Distinct candidate predictions: {len(predictions)}")

    # Sender transmits the requested observation.
    sender_answer = sender_rule(selected_x)

    response_payload = f"{selected_x},{sender_answer}".encode()

    recovered, corrected = transmit(
        response_payload,
        seed=708 + query_count
    )

    received_x, received_answer = map(
        int, recovered.decode().split(",")
    )

    print(f"  Sender response: f({received_x}) = {received_answer}")
    print(f"  Corrected bit groups: {corrected}")

    candidate_models = [
        model for model in candidate_models
        if evaluate(model, received_x) == received_answer
    ]

    observations.append((received_x, received_answer))
    used_inputs.add(received_x)
    query_count += 1

    print(f"  Remaining candidate models: {len(candidate_models)}")


# ---------------------------------------------------------
# 7. DISCOVERED MODEL
# ---------------------------------------------------------

print("\n[6] MODEL DISCOVERY")

if len(candidate_models) != 1:
    print("  Unique model not established.")
    print(f"  Remaining candidates: {len(candidate_models)}")
    raise SystemExit(2)

discovered = candidate_models[0]
print(f"  Discovered relationship:")
print(f"  f(x) = {format_model(discovered)}")


# ---------------------------------------------------------
# 8. INDEPENDENT HOLDOUT TESTS
# ---------------------------------------------------------

print("\n[7] TESTING UNSEEN INPUTS")

holdouts = [8, 9, 10, 15]
holdout_passes = 0

for x in holdouts:
    predicted = evaluate(discovered, x)
    actual = sender_rule(x)

    passed = predicted == actual
    holdout_passes += int(passed)

    print(
        f"  f({x}) -> {predicted} | "
        f"{'PASS' if passed else 'FAIL'}"
    )


# ---------------------------------------------------------
# 9. REVERSE CHALLENGE
# ---------------------------------------------------------

print("\n[8] RECEIVER CREATES A FRESH CHALLENGE")

challenge = 17
receiver_answer = evaluate(discovered, challenge)
sender_answer = sender_rule(challenge)

print(f"  Challenge: f({challenge})")
print(f"  Receiver prediction: {receiver_answer}")
print(f"  Sender response: {sender_answer}")

reverse_pass = receiver_answer == sender_answer

print(f"  Verification: {'PASS' if reverse_pass else 'FAIL'}")


# ---------------------------------------------------------
# 10. FINAL EVALUATION
# ---------------------------------------------------------

tests = {
    "Binary transmission": True,
    "Initial model limitation detected": len(simple_models) == 0,
    "Hypothesis-space expansion": len(candidate_models) == 1,
    "Active query selection": query_count > 0,
    "Unique model discovery": len(candidate_models) == 1,
    "Unseen predictions": holdout_passes == len(holdouts),
    "Reverse verification": reverse_pass,
}

print("\n" + "=" * 60)
print("HELIOS v0.7 TEST RESULTS")
print("=" * 60)

for name, passed in tests.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

all_passed = all(tests.values())

print("\n" + "=" * 60)
print(
    "PROJECT HELIOS v0.7: "
    + ("COMPLETE" if all_passed else "INCOMPLETE")
)
print("No external transmission was performed.")
print("=" * 60)

if not all_passed:
    raise SystemExit(1)
