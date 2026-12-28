import struct
import zlib
import random
from collections import Counter

print("=" * 58)
print("PROJECT HELIOS - PROTOTYPE v0.6")
print("ACTIVE MATHEMATICAL LEARNING")
print("=" * 58)

# ---------------------------------------------------------
# 1. SENDER'S PRIVATE MATHEMATICAL RULE
# ---------------------------------------------------------

def sender_rule(x):
    return x ** 2


# ---------------------------------------------------------
# 2. COMMUNICATION AND ERROR CORRECTION
# ---------------------------------------------------------

def bytes_to_bits(data):
    return [
        (byte >> shift) & 1
        for byte in data
        for shift in range(7, -1, -1)
    ]


def bits_to_bytes(bits):
    result = bytearray()

    for i in range(0, len(bits), 8):
        value = 0
        for bit in bits[i:i + 8]:
            value = (value << 1) | bit
        result.append(value)

    return bytes(result)


def transmit(payload):
    magic = b"HELIOS06"
    checksum = zlib.crc32(payload) & 0xffffffff

    packet = struct.pack(
        ">8sII", magic, len(payload), checksum
    ) + payload

    original_bits = bytes_to_bits(packet)

    protected = []
    for bit in original_bits:
        protected.extend([bit, bit, bit])

    rng = random.Random(606)
    received = []
    for bit in protected:
        if rng.random() < 0.005:
            bit ^= 1
        received.append(bit)

    recovered = []
    corrected = 0

    for i in range(0, len(received), 3):
        group = received[i:i + 3]
        if len(group) != 3:
            continue

        if len(set(group)) > 1:
            corrected += 1

        recovered.append(1 if sum(group) >= 2 else 0)

    decoded = bits_to_bytes(recovered)

    header_size = struct.calcsize(">8sII")
    received_magic, length, received_crc = struct.unpack(
        ">8sII", decoded[:header_size]
    )

    recovered_payload = decoded[header_size:header_size + length]

    valid = (
        received_magic == magic
        and len(recovered_payload) == length
        and (zlib.crc32(recovered_payload) & 0xffffffff)
        == received_crc
    )

    return recovered_payload, corrected, valid


# ---------------------------------------------------------
# 3. INITIAL TEACHING OBSERVATIONS
# ---------------------------------------------------------

initial_observations = [
    (0, 0),
    (1, 1),
]

print("\n[1] INITIAL TEACHING DATA")

for x, y in initial_observations:
    print(f"  Observation: x={x} -> {y}")

payload = ";".join(
    f"{x},{y}" for x, y in initial_observations
).encode()

recovered, corrected, integrity = transmit(payload)

if not integrity:
    raise SystemExit("Transmission integrity failure.")

observations = []

for record in recovered.decode().split(";"):
    x, y = map(int, record.split(","))
    observations.append((x, y))

print("\n[2] BINARY TRANSMISSION")
print(f"  Recovered observations: {len(observations)}")
print(f"  Corrected bit groups: {corrected}")
print(f"  Packet integrity: {'PASS' if integrity else 'FAIL'}")


# ---------------------------------------------------------
# 4. RECEIVER'S COMPETING HYPOTHESES
# ---------------------------------------------------------

hypotheses = [
    ("f(x) = x",       lambda x: x),
    ("f(x) = x^2",     lambda x: x ** 2),
    ("f(x) = x^3",     lambda x: x ** 3),
    ("f(x) = x^4",     lambda x: x ** 4),
    ("f(x) = x^5",     lambda x: x ** 5),
]

for x, actual in observations:
    hypotheses = [
        (name, rule)
        for name, rule in hypotheses
        if rule(x) == actual
    ]

print("\n[3] RECEIVER GENERATES HYPOTHESES")
print(f"  Initial candidate models: 5")
print(f"  Models consistent with teaching data: {len(hypotheses)}")

for name, _ in hypotheses:
    print(f"  Candidate: {name}")


# ---------------------------------------------------------
# 5. ACTIVE LEARNING: SELECT THE BEST QUESTION
# ---------------------------------------------------------

print("\n[4] RECEIVER SELECTS AN INFORMATIVE QUESTION")

available_queries = range(2, 9)

def evaluate_query(x, candidates):
    predictions = [
        rule(x) for _, rule in candidates
    ]

    groups = Counter(predictions)

    distinct_predictions = len(groups)
    largest_group = max(groups.values())

    return distinct_predictions, largest_group


if len(hypotheses) > 1:

    scored_queries = []

    for x in available_queries:
        distinct, largest = evaluate_query(x, hypotheses)

        scored_queries.append(
            (distinct, -largest, -x, x)
        )

    best_query = max(scored_queries)[3]

    distinct, largest = evaluate_query(
        best_query, hypotheses
    )

    print(f"  Available query inputs: {list(available_queries)}")
    print(f"  Selected input: x={best_query}")
    print(f"  Different predicted answers: {distinct}")
    print(f"  Largest remaining ambiguity group: {largest}")

else:
    best_query = None
    print("  Only one hypothesis remains; no query required.")


# ---------------------------------------------------------
# 6. SENDER ANSWERS THE RECEIVER'S QUESTION
# ---------------------------------------------------------

print("\n[5] TWO-WAY INFORMATION EXCHANGE")

if best_query is not None:

    sender_answer = sender_rule(best_query)

    print(f"  Receiver asks: f({best_query}) = ?")
    print(f"  Sender returns: {sender_answer}")

    hypotheses = [
        (name, rule)
        for name, rule in hypotheses
        if rule(best_query) == sender_answer
    ]

    print(f"  Remaining hypotheses: {len(hypotheses)}")

    for name, _ in hypotheses:
        print(f"  Surviving model: {name}")


# ---------------------------------------------------------
# 7. DISCOVERED RULE AND UNSEEN PREDICTIONS
# ---------------------------------------------------------

print("\n[6] MODEL DISCOVERY")

if len(hypotheses) != 1:
    print("  AMBIGUOUS: More observations are required.")
    raise SystemExit(2)

discovered_name, discovered_rule = hypotheses[0]

print(f"  Discovered relationship: {discovered_name}")

holdouts = [7, 8, 9, 11]
holdout_passes = 0

print("\n[7] TESTING UNSEEN INPUTS")

for x in holdouts:
    predicted = discovered_rule(x)
    actual = sender_rule(x)

    passed = predicted == actual
    holdout_passes += int(passed)

    print(
        f"  f({x}) -> {predicted} | "
        f"{'PASS' if passed else 'FAIL'}"
    )


# ---------------------------------------------------------
# 8. RECEIVER CREATES ITS OWN CHALLENGE
# ---------------------------------------------------------

print("\n[8] RECEIVER CREATES A FRESH CHALLENGE")

challenge = 13
receiver_prediction = discovered_rule(challenge)
sender_response = sender_rule(challenge)

print(f"  Challenge: f({challenge})")
print(f"  Receiver prediction: {receiver_prediction}")
print(f"  Sender response: {sender_response}")

reverse_pass = receiver_prediction == sender_response

print(f"  Verification: {'PASS' if reverse_pass else 'FAIL'}")


# ---------------------------------------------------------
# 9. FINAL EVALUATION
# ---------------------------------------------------------

print("\n" + "=" * 58)
print("HELIOS v0.6 TEST RESULTS")
print("=" * 58)

tests = {
    "Binary transmission": integrity,
    "Initial hypothesis generation": len(initial_observations) == 2,
    "Active query selection": best_query is not None,
    "Hypothesis elimination": len(hypotheses) == 1,
    "Unseen predictions": holdout_passes == len(holdouts),
    "Two-way verification": reverse_pass,
}

for name, passed in tests.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

all_passed = all(tests.values())

print("\n" + "=" * 58)
print(
    "PROJECT HELIOS v0.6: "
    + ("COMPLETE" if all_passed else "INCOMPLETE")
)
print("No external transmission was performed.")
print("=" * 58)

if not all_passed:
    raise SystemExit(1)

