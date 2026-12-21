# scripts

- `baseline.py` (sealed): re-scores Tables II to VIII and the Fig. 5 bins from the released outputs and writes `results/baseline/run-<time>/baseline.json`.
- `run_extension.py` (sealed): the registered analysis in PROTOCOL.md. `--label <name>` writes `results/extension/<name>/`; it refuses to start if any sealed file changed and refuses to write into an existing run folder.
- `run_with_receipt.py`: wraps `run_extension.py` and writes one gzip receipt per call to `results/extension/receipts/`. It is not sealed and does not change the analysis.
- `run_amendment_1.py` (sealed): the analysis in AMENDMENT-1.md, Parts A and B. `--run-id <id>` writes `results/amendment-1/<id>/`; it refuses to start unless both seals are intact and refuses to write into an existing run folder.
- `receipt_call.py`: runs one command and writes a gzip receipt (command, exit code, seconds, output, input hashes) that is never overwritten.
- `native/`: toolchain scripts for the unrun same-checkpoint rerun (Part C): the opam switch for Coq 8.18 and the resumable Zenodo download. They name local cache paths and stay private.

Run from the package folder with the environment's interpreter, for example `environment/.venv/bin/python -B scripts/baseline.py`. The scripts load `prt.integrity` from `../../toolkit`.
