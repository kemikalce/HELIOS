# HELIOS v1.1: Round-Trip Communication and Independent Decoding

A computational simulation. No extraterrestrial contact or external transmission.
Clean implementation from the research brief: the v1.0 source was not available.

## Run (Python 3 standard library only, no install)
    python -m unittest discover -s tests -t . -v
    python run_experiments.py      # writes results/results.json

## Layout
- helios/expr.py: expression trees, evaluation, seeded generator
- helios/transport.py: framing, CRC-32, triple repetition, noise
- helios/agents.py: Speaker (private language, native decoder), Learner
- docs/REPORT.md: audit, protocol, results, limitations, roadmap

Termux: `pkg install python`. Not yet tested on Termux.
