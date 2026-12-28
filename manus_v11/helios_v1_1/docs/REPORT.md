# HELIOS v1.1 report

## Audit of v1.0 (from the brief only; source not inspected)
- Reported: grammar and symbol inference, prediction of unseen inputs, six PASS. Not re-verified here.
- Gap: final round trip evaluated local trees, so actual-token decoding was not shown.
- Fix: decoders here take only received tokens; the harness alone holds the intended tree.

## Protocol
Tokens: integers and x are literal; operators (and infix brackets) are random opaque names.
Frame: length(2), space-joined ASCII tokens, CRC-32(4); each byte sent 3 times, bitwise majority.
Learning: the learner gets tokens plus (x, value) pairs at x = -3, 2, 5, 11, enumerates
grammar x role assignments, and accepts only a single survivor (else AMBIGUOUS/INCOMPLETE/NONE).

## Shared assumptions
Integer and x tokens; token boundaries; ASCII and the frame format; exactly ADD/SUB/MUL, binary;
three candidate grammars; two bracket roles for infix; numeric values as ground truth; same codebase.

## Limitations
- 100% success is expected: small hypothesis space, exact noise-free teaching data. It verifies the
  pipeline; it says little about open-ended language discovery.
- The learner is taught through the transport on a clean channel; noise is measured separately.
- No retransmission. Teaching is random, not adaptive.
- Native and learner decoders are separate code by one author in one process: no true isolation.
- "Discovered" means unique within the assumed hypothesis space.

## Next (v1.2 / v1.3)
Run agents as separate processes exchanging bytes only; add an unlisted operation and require the
learner to report NONE, then infer it; add adaptive teaching and compare examples needed.

Licence: not chosen (MIT suggested). Numbers: results/results.json.
