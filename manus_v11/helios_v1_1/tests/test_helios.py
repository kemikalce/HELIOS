import random, unittest
from helios import transport
from helios.agents import Speaker, Learner, ParseError, GRAMMARS, descend
from helios.expr import random_tree
from run_experiments import teach, send

class Tests(unittest.TestCase):
    def test_both_parsers_roundtrip(self):
        rng = random.Random(1)
        for g in GRAMMARS:
            sp = Speaker(g, rng)
            roles = {t: r for r, t in sp.symbols.items()}
            for _ in range(300):
                tree = random_tree(rng, rng.randint(0, 4), -9, 99)
                self.assertEqual(sp.understand(sp.say(tree)), tree)
                self.assertEqual(descend(sp.say(tree), g, roles), tree)

    def test_single_bit_errors_corrected(self):
        wire = transport.encode(["b1", "x", "42"])
        for i in range(len(wire)):
            for bit in range(8):
                bad = bytearray(wire)
                bad[i] ^= 1 << bit
                self.assertEqual(transport.decode(bytes(bad)), ["b1", "x", "42"])

    def test_truncated_frames_rejected(self):
        wire = transport.encode(["b1", "x", "42"])
        for n in range(len(wire)):
            with self.assertRaises(transport.TransportError):
                transport.decode(wire[:n])

    def test_malformed_rejected(self):
        rng = random.Random(2)
        for g in GRAMMARS:
            sp = Speaker(g, rng)
            msg = sp.say(("ADD", "x", 1))
            for bad in ([], msg[:-1], msg + ["1"], msg + ["??"]):
                with self.assertRaises(ParseError):
                    sp.understand(bad)

    def test_ambiguity_blocks_composing(self):
        sp = Speaker("prefix", random.Random(3))
        lr = Learner()
        lr.observe(sp.say(("ADD", "x", "x")), [(2, 4)])
        self.assertEqual(lr.status, "AMBIGUOUS")
        with self.assertRaises(ParseError):
            lr.compose(("ADD", 1, 2))

    def test_grammar_ambiguity_reported(self):
        lr = Learner()
        lr.observe(["7"], [(2, 7)])
        self.assertEqual({g for g, _ in lr.survivors}, set(GRAMMARS))
        self.assertEqual(lr.status, "AMBIGUOUS")

    def test_end_to_end_and_determinism(self):
        for g in GRAMMARS:
            runs = []
            for _ in range(2):
                rng = random.Random(7)
                sp = Speaker(g, rng)
                lr, n = teach(sp, rng)
                self.assertEqual(lr.status, "DISCOVERED")
                tree = random_tree(rng, 4, 10, 99)
                self.assertEqual(sp.understand(send(lr.compose(tree))), tree)
                runs.append((n, lr.survivors))
            self.assertEqual(*runs)

if __name__ == "__main__":
    unittest.main()
