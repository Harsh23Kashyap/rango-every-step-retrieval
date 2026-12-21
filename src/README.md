# src

`rango_reanalysis.py`: the analysis library, sealed in `results/freeze.json`. It loads the released per-theorem files (checking each against `environment/inputs.sha256`), applies the authors' scoring rule (proved when a proof is present and its time is under 600 s), pairs two systems by theorem, and computes counts, exact McNemar and sign tests, leave-one-project-out ratios and a bootstrap that resamples source files within each project.

The released files are read from `../../cache/src/coq-modeling/results`, or from `RANGO_RESULTS_DIR`. `amendment1.py`: the Amendment 1 analyses, sealed in `results/freeze-amendment-1.json`: the generated-proof-length split of the discordant wins into one-step and multi-step cells, the exact file-level sign-flip test and the unclustered intervals.

Tests: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` from the package folder.
