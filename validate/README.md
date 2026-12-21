# validate

- `validate_extension.py`: a second implementation written from PROTOCOL.md, the authors' scoring rule and the raw released files. It imports nothing from `src/` or `scripts/`, recomputes every count, test, interval and decision in the extension results, and plants 15 corruptions that it must reject. Default output `results/extension-validation.json`; pass `--out "$(mktemp -d)/validation.json"` to leave the kept record untouched. About 90 s.
- `compare_rerun.py`: compares a clean-rerun output with the first run, leaf by leaf, and wrote the v1 `results/rerun.json` (kept as `results/rerun.v1.json`).
- `validate_amendment_1.py`: a second implementation of AMENDMENT-1.md Parts A and B. It recodes the step count from the amendment text, draws its own bootstrap resamples (Philox streams), checks every sign-flip p value against the exact sign-flip distribution, reruns the amendment's own streams as a replica, and plants 21 corruptions that it must reject. Default output `results/amendment-1-validation.json` (written once). About 90 s.
- `compare_rerun_amendment_1.py`: compares the clean rerun of run a1 (`results/amendment-1/a1-clean-rerun/`) with a1 by the amendment's rerun tolerance and writes `results/rerun.json`, which embeds the v1 record.

Run from the package folder with `environment/.venv/bin/python -B`. The validator reads the released files from `../../cache/src/coq-modeling/results`.
