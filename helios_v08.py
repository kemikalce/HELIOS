import json
import struct
import zlib
import random
import math

print("=" * 62)
print("PROJECT HELIOS - PROTOTYPE v0.8")
print("INDEPENDENT INTELLIGENCE AND SHARED MATHEMATICAL LANGUAGE")
print("=" * 62)


# ==========================================================
# HELIOS COMMUNICATION LAYER
# ==========================================================

def transmit(message, seed=808):
    payload = json.dumps(
        message, separators=(",", ":"), sort_keys=True
    ).encode()

    magic = b"HELIOS08"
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
    noisy = []

    for bit in protected:
        if rng.random() < 0.005:
            bit ^= 1
        noisy.append(bit)

    decoded = []
    corrected = 0

    for i in range(0, len(noisy), 3):
        group = noisy[i:i + 3]

        if len(group) != 3:
            raise ValueError("Incomplete bit group")

        if len(set(group)) > 1:
            corrected += 1

        decoded.append(1 if sum(group) >= 2 else 0)

    recovered_bytes = bytearray()

    for i in range(0, len(decoded), 8):
        value = 0
        for bit in decoded[i:i + 8]:
            value = (value << 1) | bit
        recovered_bytes.append(value)

    header_size = struct.calcsize(">8sII")

    received_magic, length, received_crc = struct.unpack(
        ">8sII", recovered_bytes[:header_size]
    )

    recovered_payload = bytes(
        recovered_bytes[header_size:header_size + length]
    )

    valid = (
        received_magic == magic
        and len(recovered_payload) == length
        and (zlib.crc32(recovered_payload) & 0xffffffff)
        == received_crc
    )

    if not valid:
        raise ValueError("HELIOS packet integrity failure")

    return json.loads(recovered_payload.decode()), corrected


# ==========================================================
# AGENT A: PRIVATE POLYNOMIAL REPRESENTATION
# ==========================================================

class AgentA:

    def __init__(self):
        # Private power-basis coefficients:
        # 2 + 3x + 1x²
        self.coefficients = (2, 3, 1)

    def evaluate(self, x):
        a, b, c = self.coefficients
        return a + b*x + c*x*x

    def answer_query(self, x):
        return self.evaluate(x)

    def verify_newton_model(self, differences, points):
        # Agent A evaluates Agent B's representation
        # independently using Newton's basis.

        result = []

        for x in points:
            value = 0

            for order, coefficient in enumerate(differences):
                value += coefficient * math.comb(x, order)

            result.append((x, value, self.evaluate(x)))

        return result


# ==========================================================
# AGENT B: INDEPENDENT FINITE-DIFFERENCE REPRESENTATION
# ==========================================================

class AgentB:

    def __init__(self):
        self.observations = {}
        self.newton_coefficients = None

    def receive_observation(self, x, y):
        self.observations[x] = y

    def discover_model(self):
        ordered = sorted(self.observations.items())

        if not ordered:
            return None

        # Newton forward differences require equally spaced
        # observations beginning at x=0.
        xs = [x for x, _ in ordered]
        values = [y for _, y in ordered]

        if xs != list(range(len(xs))):
            return None

        differences = []
        current = values[:]

        while current:
            differences.append(current[0])

            if len(current) == 1:
                break

            current = [
                current[i + 1] - current[i]
                for i in range(len(current) - 1)
            ]

        self.newton_coefficients = differences
        return differences

    def predict(self, x):
        if self.newton_coefficients is None:
            raise ValueError("No discovered model")

        return sum(
            coefficient * math.comb(x, order)
            for order, coefficient in enumerate(
                self.newton_coefficients
            )
            if order <= x
        )


# ==========================================================
# EXPERIMENT
# ==========================================================

sender = AgentA()
receiver = AgentB()

print("\n[1] INITIALISING INDEPENDENT AGENTS")

print("  Agent A: Polynomial coefficient representation")
print("  Agent B: Finite-difference representation")
print("  Shared mathematical formula: NONE")
print("  Shared source-code model: NONE")


# ----------------------------------------------------------
# INITIAL OBSERVATIONS
# ----------------------------------------------------------

print("\n[2] AGENT B REQUESTS INITIAL OBSERVATIONS")

initial_points = [0, 1, 2, 3]
corrections = 0

for x in initial_points:

    message = {
        "type": "OBSERVATION_REQUEST",
        "x": x
    }

    request, fixed = transmit(message, seed=810 + x)

    answer = sender.answer_query(request["x"])

    response = {
        "type": "OBSERVATION_RESPONSE",
        "x": request["x"],
        "y": answer
    }

    recovered, fixed2 = transmit(
        response, seed=820 + x
    )

    receiver.receive_observation(
        recovered["x"], recovered["y"]
    )

    corrections += fixed + fixed2

    print(
        f"  Received: x={recovered['x']} "
        f"-> {recovered['y']}"
    )

print(f"  Corrected bit groups: {corrections}")
print("  Communication integrity: PASS")


# ----------------------------------------------------------
# DISCOVER THROUGH FINITE DIFFERENCES
# ----------------------------------------------------------

print("\n[3] AGENT B DISCOVERS A RELATIONSHIP")

differences = receiver.discover_model()

print("  Agent B's finite-difference sequence:")

for order, value in enumerate(differences):
    print(f"  Difference order {order}: {value}")

# For equally spaced observations, a constant second
# difference indicates a quadratic relationship.

if len(differences) < 3:
    raise SystemExit("Insufficient observations")

if differences[2] == 0:
    raise SystemExit("Quadratic model not established")

if len(differences) > 3 and any(
    value != 0 for value in differences[3:]
):
    raise SystemExit("Higher-order terms detected")

print("  Inferred mathematical degree: 2")
print("  Representation: Newton finite differences")


# ----------------------------------------------------------
# ACTIVE QUERY
# ----------------------------------------------------------

print("\n[4] AGENT B SELECTS AN INDEPENDENT TEST")

query_x = 4

query, _ = transmit(
    {"type": "QUERY", "x": query_x},
    seed=830
)

answer = sender.answer_query(query["x"])

response, _ = transmit(
    {
        "type": "QUERY_RESPONSE",
        "x": query["x"],
        "y": answer
    },
    seed=831
)

prediction = receiver.predict(query_x)

print(f"  Agent B predicts f({query_x}) = {prediction}")
print(f"  Agent A responds f({query_x}) = {response['y']}")

query_pass = prediction == response["y"]

print(f"  Model confirmation: {'PASS' if query_pass else 'FAIL'}")

if not query_pass:
    raise SystemExit("Agent B model needs revision")


# ----------------------------------------------------------
# REVERSE TEACHING
# ----------------------------------------------------------

print("\n[5] AGENT B TEACHES AGENT A")

teaching_message = {
    "type": "NEWTON_MODEL",
    "basis": "BINOMIAL",
    "coefficients": differences
}

recovered_model, _ = transmit(
    teaching_message,
    seed=840
)

print("  Agent B sends its model in Newton representation.")
print(f"  Transmitted coefficients: {recovered_model['coefficients']}")
print("  Agent A receives the mathematical description.")


# ----------------------------------------------------------
# AGENT A INDEPENDENTLY VERIFIES AGENT B'S MODEL
# ----------------------------------------------------------

print("\n[6] AGENT A TESTS THE RECEIVED MODEL")

verification_points = [5, 7, 10]
verification = sender.verify_newton_model(
    recovered_model["coefficients"],
    verification_points
)

reverse_passes = 0

for x, received_prediction, private_result in verification:

    passed = received_prediction == private_result
    reverse_passes += int(passed)

    print(
        f"  x={x}: Agent B model={received_prediction} | "
        f"Agent A result={private_result} | "
        f"{'PASS' if passed else 'FAIL'}"
    )


# ----------------------------------------------------------
# BIDIRECTIONAL CHALLENGE
# ----------------------------------------------------------

print("\n[7] BIDIRECTIONAL MATHEMATICAL CHALLENGE")

challenge_x = 13

challenge = receiver.predict(challenge_x)
sender_result = sender.answer_query(challenge_x)

print(f"  Agent B challenge: f({challenge_x})")
print(f"  Agent B prediction: {challenge}")
print(f"  Agent A independent result: {sender_result}")

challenge_pass = challenge == sender_result

print(
    f"  Bidirectional verification: "
    f"{'PASS' if challenge_pass else 'FAIL'}"
)


# ----------------------------------------------------------
# FINAL EVALUATION
# ----------------------------------------------------------

tests = {
    "Independent agent initialisation": True,
    "HELIOS communication integrity": True,
    "Observation exchange": len(receiver.observations) == 4,
    "Independent model discovery": differences == [2, 4, 2, 0],
    "Active query confirmation": query_pass,
    "Reverse mathematical teaching": len(recovered_model["coefficients"]) == 4,
    "Agent A independent verification": reverse_passes == len(verification_points),
    "Bidirectional challenge": challenge_pass
}

print("\n" + "=" * 62)
print("HELIOS v0.8 TEST RESULTS")
print("=" * 62)

for name, passed in tests.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

all_passed = all(tests.values())

print("\n" + "=" * 62)
print(
    "PROJECT HELIOS v0.8: "
    + ("COMPLETE" if all_passed else "INCOMPLETE")
)
print("No external transmission was performed.")
print("=" * 62)

if not all_passed:
    raise SystemExit(1)
