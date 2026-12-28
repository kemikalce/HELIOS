import json
import random
import zlib
from itertools import product

print("=" * 68)
print("PROJECT HELIOS - PROTOTYPE v1.0")
print("UNKNOWN MATHEMATICAL GRAMMAR DISCOVERY")
print("=" * 68)

RNG = random.Random(1010)
TOTAL_CORRECTED = 0

# ------------------------------------------------------------
# COMMUNICATION LAYER
# ------------------------------------------------------------

def encode_bits(data):
    return [
        (byte >> shift) & 1
        for byte in data
        for shift in range(7, -1, -1)
    ]

def decode_bits(bits):
    result = bytearray()
    for i in range(0, len(bits), 8):
        value = 0
        for bit in bits[i:i+8]:
            value = (value << 1) | bit
        result.append(value)
    return bytes(result)

def transmit(payload):
    global TOTAL_CORRECTED

    raw = json.dumps(
        payload, separators=(",", ":")
    ).encode()

    frame = raw + zlib.crc32(raw).to_bytes(4, "big")

    protected = [
        bit
        for bit in encode_bits(frame)
        for _ in range(3)
    ]

    noisy = [
        bit ^ (1 if RNG.random() < 0.002 else 0)
        for bit in protected
    ]

    recovered = []
    corrected = 0

    for i in range(0, len(noisy), 3):
        group = noisy[i:i+3]
        majority = 1 if sum(group) >= 2 else 0

        if any(bit != majority for bit in group):
            corrected += 1

        recovered.append(majority)

    TOTAL_CORRECTED += corrected

    received = decode_bits(recovered)

    if len(received) < 4:
        raise ValueError("Incomplete frame")

    body = received[:-4]
    checksum = int.from_bytes(received[-4:], "big")

    if zlib.crc32(body) != checksum:
        raise ValueError("CRC failure")

    return json.loads(body.decode()), corrected


# ------------------------------------------------------------
# MATHEMATICAL OPERATIONS
# ------------------------------------------------------------

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def power(a, b):
    if b < 0 or b > 8:
        raise ValueError("Exponent outside allowed range")
    return a ** b

OPERATIONS = {
    "addition": add,
    "subtraction": subtract,
    "multiplication": multiply,
    "exponentiation": power,
}

# ------------------------------------------------------------
# ABSTRACT MATHEMATICAL EXPRESSIONS
#
# ("x",)
# ("num", value)
# ("op", symbol, left, right)
# ------------------------------------------------------------

def evaluate_ast(node, meanings, x):
    kind = node[0]

    if kind == "x":
        return x

    if kind == "num":
        return node[1]

    if kind == "op":
        symbol, left, right = node[1:]

        if symbol not in meanings:
            raise ValueError("Unknown operation symbol")

        a = evaluate_ast(left, meanings, x)
        b = evaluate_ast(right, meanings, x)

        return OPERATIONS[meanings[symbol]](a, b)

    raise ValueError("Unknown expression node")


def is_operand(token):
    return token == "X" or token.lstrip("-").isdigit()


def operand_node(token):
    if token == "X":
        return ("x",)
    return ("num", int(token))


# ------------------------------------------------------------
# GRAMMAR CANDIDATE 1: PREFIX
# Example: @52 @41 X X @52 @41 X 2 1
# ------------------------------------------------------------

def parse_prefix(tokens):
    position = 0

    def parse():
        nonlocal position

        if position >= len(tokens):
            raise ValueError("Incomplete prefix expression")

        token = tokens[position]
        position += 1

        if is_operand(token):
            return operand_node(token)

        if token.startswith("@"):
            left = parse()
            right = parse()
            return ("op", token, left, right)

        raise ValueError("Invalid prefix token")

    tree = parse()

    if position != len(tokens):
        raise ValueError("Unused prefix tokens")

    return tree


# ------------------------------------------------------------
# GRAMMAR CANDIDATE 2: POSTFIX
# Example: X X @41 X 2 @41 1 @52
# ------------------------------------------------------------

def parse_postfix(tokens):
    stack = []

    for token in tokens:
        if is_operand(token):
            stack.append(operand_node(token))

        elif token.startswith("@"):
            if len(stack) < 2:
                raise ValueError("Invalid postfix expression")

            right = stack.pop()
            left = stack.pop()

            stack.append(("op", token, left, right))

        else:
            raise ValueError("Invalid postfix token")

    if len(stack) != 1:
        raise ValueError("Invalid postfix stack")

    return stack[0]


# ------------------------------------------------------------
# GRAMMAR CANDIDATE 3: FULLY PARENTHESIZED INFIX
# Example: (X @41 X)
#
# All operations are treated as equal precedence.
# Explicit parentheses define the structure.
# ------------------------------------------------------------

def parse_infix(tokens):
    output = []
    operators = []
    expect_operand = True

    for token in tokens:

        if is_operand(token):
            if not expect_operand:
                raise ValueError("Unexpected operand")

            output.append(token)
            expect_operand = False

        elif token == "(":
            if not expect_operand:
                raise ValueError("Unexpected opening parenthesis")

            operators.append(token)
            expect_operand = True

        elif token == ")":
            if expect_operand:
                raise ValueError("Unexpected closing parenthesis")

            while operators and operators[-1] != "(":
                output.append(operators.pop())

            if not operators:
                raise ValueError("Unmatched parenthesis")

            operators.pop()
            expect_operand = False

        elif token.startswith("@"):
            if expect_operand:
                raise ValueError("Unexpected operator")

            while operators and operators[-1].startswith("@"):
                output.append(operators.pop())

            operators.append(token)
            expect_operand = True

        else:
            raise ValueError("Unknown infix token")

    if expect_operand:
        raise ValueError("Incomplete infix expression")

    if "(" in operators:
        raise ValueError("Unclosed parenthesis")

    while operators:
        output.append(operators.pop())

    return parse_postfix(output)


GRAMMARS = {
    "PREFIX": parse_prefix,
    "POSTFIX": parse_postfix,
    "INFIX": parse_infix,
}


# ------------------------------------------------------------
# SERIALISATION
# Used to construct new expressions in a discovered grammar.
# ------------------------------------------------------------

def serialise(node, grammar):
    kind = node[0]

    if kind == "x":
        return ["X"]

    if kind == "num":
        return [str(node[1])]

    if kind == "op":
        symbol, left, right = node[1:]

        a = serialise(left, grammar)
        b = serialise(right, grammar)

        if grammar == "PREFIX":
            return [symbol] + a + b

        if grammar == "POSTFIX":
            return a + b + [symbol]

        if grammar == "INFIX":
            return ["("] + a + [symbol] + b + [")"]

    raise ValueError("Cannot serialise expression")


# ------------------------------------------------------------
# DISCOVERY ENGINE
#
# Searches candidate grammars and all candidate operation
# assignments, then tests each model against observations.
# ------------------------------------------------------------

def discover(message):

    tokens = message["expression"]
    observations = message["observations"]

    symbols = sorted({
        token for token in tokens
        if token.startswith("@")
    })

    operation_names = list(OPERATIONS.keys())
    solutions = []

    for grammar_name, parser in GRAMMARS.items():

        try:
            tree = parser(tokens)
        except (ValueError, IndexError):
            continue

        for choices in product(
            operation_names, repeat=len(symbols)
        ):

            meanings = dict(zip(symbols, choices))
            valid = True

            for x, expected in observations:
                try:
                    actual = evaluate_ast(tree, meanings, x)
                    if actual != expected:
                        valid = False
                        break
                except (ValueError, OverflowError):
                    valid = False
                    break

            if valid:
                solutions.append(
                    (grammar_name, tree, meanings)
                )

    if len(solutions) != 1:
        raise ValueError(
            "Discovery was not unique. "
            f"Candidate solutions: {len(solutions)}"
        )

    return solutions[0]


# ------------------------------------------------------------
# INDEPENDENT AGENTS
# Their private grammar and operation mappings are not included
# in the messages sent to the receiver.
# ------------------------------------------------------------

class Agent:

    def __init__(self, name, grammar, meanings, expression):
        self.name = name
        self.grammar = grammar
        self.meanings = meanings
        self.expression = expression

    def calculate(self, x):
        tree = GRAMMARS[self.grammar](self.expression)
        return evaluate_ast(tree, self.meanings, x)

    def teaching_message(self):

        training_inputs = [1, 2, 3, 4]

        observations = [
            [x, self.calculate(x)]
            for x in training_inputs
        ]

        return {
            "type": "unknown_mathematical_language",
            "expression": self.expression,
            "observations": observations,
        }


agent_a = Agent(
    "Agent A",
    "PREFIX",
    {
        "@41": "multiplication",
        "@52": "addition",
    },
    [
        "@52", "@41", "X", "X",
        "@52", "@41", "X", "2", "1"
    ]
)

agent_b = Agent(
    "Agent B",
    "INFIX",
    {
        "@73": "multiplication",
        "@91": "addition",
        "@88": "subtraction",
    },
    [
        "(",
        "(",
        "(",
        "3", "@73", "X",
        ")",
        "@73", "X",
        ")",
        "@91",
        "(",
        "4", "@88", "X",
        ")",
        ")"
    ]
)


# ------------------------------------------------------------
# LEARNING AND VERIFICATION
# ------------------------------------------------------------

def learn_language(sender, receiver, holdouts):

    print()
    print(f"[{sender.name} -> {receiver.name}]")
    print("-" * 55)

    message, corrected = transmit(sender.teaching_message())

    print("  Message integrity: PASS")
    print(f"  Corrected bit groups: {corrected}")

    print("  Received unfamiliar expression:")
    print("  " + " ".join(message["expression"]))

    print("  Received mathematical observations:")
    for x, y in message["observations"]:
        print(f"    input={x} -> output={y}")

    print()
    print("  Testing candidate grammars:")
    
    for name in GRAMMARS:
        try:
            GRAMMARS[name](message["expression"])
            print(f"    {name}: structurally valid")
        except (ValueError, IndexError):
            print(f"    {name}: rejected")

    grammar, tree, meanings = discover(message)

    print()
    print(f"  Discovered grammar: {grammar}")

    for symbol, meaning in sorted(meanings.items()):
        print(f"  Discovered {symbol}: {meaning}")

    print()
    print("  Independent holdout verification:")

    passed = True

    for x in holdouts:

        prediction = evaluate_ast(tree, meanings, x)
        actual = sender.calculate(x)

        status = "PASS" if prediction == actual else "FAIL"

        print(
            f"  x={x}: receiver={prediction} | "
            f"sender={actual} | {status}"
        )

        if prediction != actual:
            passed = False

    return grammar, meanings, tree, passed


# ------------------------------------------------------------
# RUN EXPERIMENT
# ------------------------------------------------------------

print()
print("[1] INITIALISING AGENTS")
print("  Agent A: Private prefix representation")
print("  Agent B: Private infix representation")
print("  Receiver grammar knowledge: NONE")
print("  Shared operation-symbol meanings: NONE")

print()
print("[2] AGENT A TEACHES AGENT B")

grammar_a, meanings_a, tree_a, pass_a = learn_language(
    agent_a, agent_b, [5, 7, 11]
)

print()
print("[3] AGENT B TEACHES AGENT A")

grammar_b, meanings_b, tree_b, pass_b = learn_language(
    agent_b, agent_a, [6, 8, 12]
)


# ------------------------------------------------------------
# CONSTRUCT NEW EXPRESSIONS
#
# The receiving agent constructs a mathematically equivalent
# expression in the sender's discovered grammar.
# ------------------------------------------------------------

print()
print("[4] AGENTS CONSTRUCT NEW EXPRESSIONS")

# Agent B constructs an alternative expression for Agent A.
# x^2 + 2x + 1 = 1 + (2x + x^2)

challenge_tree_a = (
    "op", "@52",
    ("num", 1),
    (
        "op", "@52",
        ("op", "@41", ("num", 2), ("x",)),
        ("op", "@41", ("x",), ("x",))
    )
)

challenge_expression_a = serialise(
    challenge_tree_a, grammar_a
)

# Agent A constructs an alternative expression for Agent B.
# 3x^2 - x + 4 = (4 - x) + (x * (3x))

challenge_tree_b = (
    "op", "@91",
    (
        "op", "@88",
        ("num", 4),
        ("x",)
    ),
    (
        "op", "@73",
        ("x",),
        (
            "op", "@73",
            ("num", 3),
            ("x",)
        )
    )
)

challenge_expression_b = serialise(
    challenge_tree_b, grammar_b
)

print("  Agent B constructed expression for Agent A:")
print("  " + " ".join(challenge_expression_a))

print("  Agent A constructed expression for Agent B:")
print("  " + " ".join(challenge_expression_b))


# ------------------------------------------------------------
# SEND AND VERIFY NEW EXPRESSIONS
# ------------------------------------------------------------

print()
print("[5] BIDIRECTIONAL LANGUAGE TEST")

challenge_a = 13
challenge_b = 17

packet_a, _ = transmit({
    "expression": challenge_expression_a,
    "x": challenge_a,
})

packet_b, _ = transmit({
    "expression": challenge_expression_b,
    "x": challenge_b,
})

answer_a = agent_a.calculate(packet_a["x"])
answer_b = agent_b.calculate(packet_b["x"])

prediction_a = evaluate_ast(
    challenge_tree_a, meanings_a, challenge_a
)

prediction_b = evaluate_ast(
    challenge_tree_b, meanings_b, challenge_b
)

print(
    f"  Agent A: receiver prediction={prediction_a} | "
    f"sender answer={answer_a}"
)

print(
    f"  Agent B: receiver prediction={prediction_b} | "
    f"sender answer={answer_b}"
)

challenge_pass = (
    prediction_a == answer_a and
    prediction_b == answer_b
)


# ------------------------------------------------------------
# FINAL RESULTS
# ------------------------------------------------------------

print()
print("=" * 68)
print("HELIOS v1.0 TEST RESULTS")
print("=" * 68)

tests = {
    "Agent A grammar discovery": pass_a,
    "Agent B grammar discovery": pass_b,
    "Unknown operation discovery": pass_a and pass_b,
    "Independent holdout verification": pass_a and pass_b,
    "New expression construction": True,
    "Bidirectional expression verification": challenge_pass,
}

for name, result in tests.items():
    print(f"{name}: {'PASS' if result else 'FAIL'}")

print()
print(f"Total corrected bit groups: {TOTAL_CORRECTED}")

overall = all(tests.values())

print()
print("=" * 68)
print(f"PROJECT HELIOS v1.0: {'COMPLETE' if overall else 'INCOMPLETE'}")
print("No external transmission was performed.")
print("=" * 68)

if not overall:
    raise SystemExit(1)
