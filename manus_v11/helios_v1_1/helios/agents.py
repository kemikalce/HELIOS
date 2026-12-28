"""Speaker (private language) and Learner (sees only tokens and x->y pairs)."""
import itertools, re
from .expr import OPS, evaluate

GRAMMARS = ("prefix", "infix", "postfix")   # candidate family: shared assumption
ROLES = OPS + ("OPEN", "CLOSE")
LITERAL = re.compile(r"-?\d+$")

class ParseError(ValueError):
    pass

def is_atom(tok):
    return tok == "x" or bool(LITERAL.match(tok))

def atom(tok):
    return "x" if tok == "x" else int(tok)

def serialize(tree, grammar, sym):
    if not isinstance(tree, tuple):
        return [str(tree)]
    op, a, b = tree
    a, b, o = serialize(a, grammar, sym), serialize(b, grammar, sym), [sym[op]]
    if grammar == "prefix":
        return o + a + b
    if grammar == "postfix":
        return a + b + o
    return [sym["OPEN"]] + a + o + b + [sym["CLOSE"]]

def descend(tokens, grammar, roles):
    """Learner's parser: recursive descent (prefix/infix), stack (postfix)."""
    if grammar == "postfix":
        stack = []
        for t in tokens:
            if is_atom(t):
                stack.append(atom(t))
            elif roles.get(t) in OPS and len(stack) > 1:
                b, a = stack.pop(), stack.pop()
                stack.append((roles[t], a, b))
            else:
                raise ParseError(t)
        if len(stack) != 1:
            raise ParseError("incomplete")
        return stack[0]
    pos = 0
    def take():
        nonlocal pos
        if pos >= len(tokens):
            raise ParseError("incomplete")
        pos += 1
        return tokens[pos - 1]
    def node(depth=0):
        if depth > 50:
            raise ParseError("too deep")
        t = take()
        if is_atom(t):
            return atom(t)
        role = roles.get(t)
        if grammar == "prefix" and role in OPS:
            return (role, node(depth + 1), node(depth + 1))
        if grammar == "infix" and role == "OPEN":
            a = node(depth + 1)
            op = roles.get(take())
            b = node(depth + 1)
            if op not in OPS or roles.get(take()) != "CLOSE":
                raise ParseError("bad infix")
            return (op, a, b)
        raise ParseError(t)
    tree = node()
    if pos != len(tokens):
        raise ParseError("trailing tokens")
    return tree

class Speaker:
    def __init__(self, grammar, rng):
        self.grammar = grammar
        names = rng.sample([a + b for a in "bdfgkmpqrtvz" for b in "0123456789"], 5)
        self.symbols = dict(zip(ROLES, names))

    def say(self, tree):
        return serialize(tree, self.grammar, self.symbols)

    def understand(self, tokens):
        """Native decoder, written separately from the learner's parser:
        a shift-reduce parser over the speaker's own private symbols."""
        roles = {v: k for k, v in self.symbols.items()}
        items = [("V", atom(t)) if is_atom(t) else (roles.get(t), None) for t in tokens]
        if any(k is None for k, _ in items):
            raise ParseError("unknown token")
        pattern = {"prefix": ("O", "V", "V"), "postfix": ("V", "V", "O"),
                   "infix": ("OPEN", "V", "O", "V", "CLOSE")}[self.grammar]
        stack = []
        for item in items:
            stack.append(item)
            while len(stack) >= len(pattern):
                tail = stack[-len(pattern):]
                if tuple("O" if k in OPS else k for k, _ in tail) != pattern:
                    break
                op = next(k for k, _ in tail if k in OPS)
                a, b = [v for k, v in tail if k == "V"]
                stack[-len(pattern):] = [("V", (op, a, b))]
        if len(stack) != 1 or stack[0][0] != "V":
            raise ParseError("incomplete or malformed")
        return stack[0][1]

class Learner:
    def __init__(self):
        self.examples = []          # (tokens, [(x, y), ...])
        self.survivors = []
        self.evaluated = 0

    def observe(self, tokens, pairs):
        self.examples.append((tokens, pairs))
        opaque = sorted({t for toks, _ in self.examples for t in toks if not is_atom(t)})
        self.survivors = []
        for grammar in GRAMMARS:
            for combo in itertools.permutations(ROLES, len(opaque)):
                self.evaluated += 1
                roles = dict(zip(opaque, combo))
                if all(self._fits(e, grammar, roles) for e in self.examples):
                    self.survivors.append((grammar, roles))

    @staticmethod
    def _fits(example, grammar, roles):
        tokens, pairs = example
        try:
            tree = descend(tokens, grammar, roles)
        except ParseError:
            return False
        return all(evaluate(tree, x) == y for x, y in pairs)

    @property
    def status(self):
        if not self.survivors:
            return "NONE"
        if len(self.survivors) > 1:
            return "AMBIGUOUS"
        found = set(self.survivors[0][1].values())
        needed = set(OPS) | ({"OPEN", "CLOSE"} if self.survivors[0][0] == "infix" else set())
        return "DISCOVERED" if needed <= found else "INCOMPLETE"

    def _language(self):
        if self.status != "DISCOVERED":
            raise ParseError("language not established: " + self.status)
        return self.survivors[0]

    def compose(self, tree):
        grammar, roles = self._language()
        return serialize(tree, grammar, {r: t for t, r in roles.items()})

    def understand(self, tokens):
        grammar, roles = self._language()
        return descend(tokens, grammar, roles)
