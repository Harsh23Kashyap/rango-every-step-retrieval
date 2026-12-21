# tests

29 collected test cases. Sealed with the first analysis: `test_rango_reanalysis.py` (13 functions) covers the scoring rule at its boundaries, the combined-tools rule and its NaN order, proof length, pairing, McNemar and sign tests, the seeded stratified bootstrap, the decision rule, and the runner's refusals (no seal, broken seal, existing run folder); `test_runner_smoke.py` runs the sealed runner end to end on synthetic files. Sealed with Amendment 1: `test_amendment1.py` (9 functions) covers the sentence step count, the line-count diagnostic, the one-step and multi-step split, the sign-flip p value, theorem-level units, the decision label, the runner's refusals and one end-to-end run.

Run from the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (expected: 29 passed).
