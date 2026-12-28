import hashlib, itertools, json, pathlib, platform, random, time
from helios.expr import random_tree, evaluate
from helios.agents import Speaker, Learner, ParseError, GRAMMARS
from helios import transport

XS = (-3, 2, 5, 11)

def teach(speaker, rng, limit=40):
    learner = Learner()
    for n in range(1, limit + 1):
        tree = random_tree(rng, rng.randint(1, 2), 0, 9)
        wire = transport.encode(speaker.say(tree))
        learner.observe(transport.decode(wire), [(x, evaluate(tree, x)) for x in XS])
        if learner.status == "DISCOVERED":
            break
    return learner, n

def send(tokens):
    return transport.decode(transport.encode(tokens))

def direction(speaker, rng):
    """One learner, one native speaker: teach, compose, comprehend."""
    start = time.perf_counter()
    learner, n = teach(speaker, rng)
    r = {"observations": n, "status": learner.status, "hypotheses": learner.evaluated,
         "grammar_ok": False, "symbols_ok": False, "compose_ok": False,
         "compose_value_ok": False, "comprehend_ok": False}
    if learner.status == "DISCOVERED":
        grammar, roles = learner.survivors[0]
        r["grammar_ok"] = grammar == speaker.grammar
        r["symbols_ok"] = all(speaker.symbols[role] == t for t, role in roles.items())
        # learner -> native: unseen depth, unseen constants
        tree = random_tree(rng, 4, 10, 99)
        got = speaker.understand(send(learner.compose(tree)))
        r["compose_ok"] = got == tree
        r["compose_value_ok"] = all(evaluate(got, x) == evaluate(tree, x) for x in (-17, 13, 101))
        # native -> learner challenge
        tree, q = random_tree(rng, 4, 10, 99), rng.randint(100, 999)
        got = learner.understand(send(speaker.say(tree)))
        r["comprehend_ok"] = got == tree and evaluate(got, q) == evaluate(tree, q)
    r["seconds"] = time.perf_counter() - start
    return r

def round_trips(seeds=200):
    out = {}
    for ga, gb in itertools.product(GRAMMARS, repeat=2):
        if ga == gb and ga != "prefix":
            continue
        rows = []
        for seed in range(seeds if (ga, gb) == ("prefix", "infix") else 30):
            rng = random.Random(f"{ga}-{gb}-{seed}")
            a, b = Speaker(ga, rng), Speaker(gb, rng)
            rows += [direction(a, rng), direction(b, rng)]
        n = len(rows)
        s = {"directions": n}
        for k in ("grammar_ok", "symbols_ok", "compose_ok", "compose_value_ok", "comprehend_ok"):
            s[k] = sum(r[k] for r in rows)
        s["inconclusive"] = sum(r["status"] != "DISCOVERED" for r in rows)
        for k in ("observations", "hypotheses"):
            v = sorted(r[k] for r in rows)
            s[k] = {"min": v[0], "median": v[n // 2], "max": v[-1]}
        s["total_seconds"] = round(sum(r["seconds"] for r in rows), 2)
        out[f"A={ga},B={gb}"] = s
    return out

def noise(trials=2000):
    out = {}
    for ber in (0.001, 0.01, 0.05, 0.1):
        rng = random.Random(f"noise-{ber}")
        c = {"trials": trials, "corrupted": 0, "recovered": 0, "rejected": 0, "silent_wrong": 0}
        for _ in range(trials):
            sp = Speaker(rng.choice(GRAMMARS), rng)
            msg = sp.say(random_tree(rng, 3, 0, 99))
            wire = transport.encode(msg)
            rx = transport.add_noise(wire, ber, rng)
            c["corrupted"] += rx != wire
            try:
                got = transport.decode(rx)
                if got != msg:
                    c["silent_wrong"] += 1
                elif rx != wire:
                    c["recovered"] += 1
            except (transport.TransportError, UnicodeDecodeError):
                c["rejected"] += 1
        out[str(ber)] = c
    return out

def controls(trials=100):
    """Negative controls: each should FAIL to succeed."""
    c = {"trials": trials, "wrong_labels_discovered": 0, "single_x2_example_not_ambiguous": 0,
         "tampered_token_accepted_as_original": 0, "truncated_tokens_accepted": 0}
    for seed in range(trials):
        rng = random.Random(f"control-{seed}")
        sp = Speaker(GRAMMARS[seed % 3], rng)
        # y values taken from unrelated expressions
        learner = Learner()
        for _ in range(12):
            learner.observe(sp.say(random_tree(rng, 2, 0, 9)),
                            [(x, rng.randint(-10**6, 10**6)) for x in XS])
        c["wrong_labels_discovered"] += learner.status == "DISCOVERED"
        # 2+2 == 2*2
        amb = Learner()
        amb.observe(sp.say(("ADD", "x", "x")), [(2, 4)])
        c["single_x2_example_not_ambiguous"] += amb.status != "AMBIGUOUS"
        # change one operator in the transmitted tokens, keeping a valid CRC
        tree = random_tree(rng, 3, 0, 9)
        msg = sp.say(tree)
        ops = [sp.symbols[o] for o in ("ADD", "SUB", "MUL")]
        i = next(i for i, t in enumerate(msg) if t in ops)
        msg[i] = ops[(ops.index(msg[i]) + 1) % 3]
        c["tampered_token_accepted_as_original"] += sp.understand(send(msg)) == tree
        try:
            sp.understand(send(sp.say(tree)[:-1]))
            c["truncated_tokens_accepted"] += 1
        except ParseError:
            pass
    return c

def source_hashes():
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(pathlib.Path(".").rglob("*.py"))}

if __name__ == "__main__":
    t0 = time.perf_counter()
    res = {"python": platform.python_version(), "source_sha256": source_hashes(),
           "round_trip": round_trips(), "noise": noise(), "controls": controls()}
    res["total_seconds"] = round(time.perf_counter() - t0, 2)
    pathlib.Path("results").mkdir(exist_ok=True)
    pathlib.Path("results/results.json").write_text(json.dumps(res, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k != "source_sha256"}, indent=1))
