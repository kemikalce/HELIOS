"""Expression trees: the shared numerical substrate (an explicit assumption).
A tree is 'x', an int, or (op, left, right)."""
import random

OPS = ("ADD", "SUB", "MUL")

def evaluate(t, x):
    if t == "x":
        return x
    if isinstance(t, int):
        return t
    op, a, b = t
    a, b = evaluate(a, x), evaluate(b, x)
    return a + b if op == "ADD" else a - b if op == "SUB" else a * b

def random_tree(rng, depth, lo, hi):
    if depth == 0:
        return "x" if rng.random() < 0.5 else rng.randint(lo, hi)
    deep, other = depth - 1, rng.randint(0, depth - 1)
    kids = [random_tree(rng, deep, lo, hi), random_tree(rng, other, lo, hi)]
    rng.shuffle(kids)
    return (rng.choice(OPS), kids[0], kids[1])
