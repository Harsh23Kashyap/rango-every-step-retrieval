# Exposure ledger for Amendment 1

What was seen before `results/freeze-amendment-1.json` was written, so a reader can judge whether the amendment was shaped by the data it tests.

| When (2026-12-10) | Data | What was computed or seen | Touches an Amendment 1 endpoint? |
|---|---|---|---|
| before writing | v1 results and the review of the public files | every v1 number, including the primary (150 against 111 of 500) and the human-length mechanism check | the v1 numbers bound D1 + D2 (it equals the v1 primary) but say nothing about how it splits |
| 01:30 | `rango.json` and `rango-abl-first-step.json`, restricted to the 500 cohort theorems | totals 150 and 111 (known from v1); the text of the first 4 proved rows of `rango.json` and the first 3 of `rango-abl-first-step.json` in file order, printed to learn the proof format (a newline between steps, an optional `Proof` opening line, a closing `Qed.`); whether any proof is present with a time of 600 s or more (none) | yes, for 7 theorems: their step counts were visible. No count of steps by system, no cell tabulation and no paired quantity was computed |
| 01:30 | the artifact's `scripts/run_thm.py` and `src/model_deployment/prove.py` | configurations of `rango` and `first-step` (different checkpoints, same retrievers), and a fixed `set_seed(0)` before each search | no |
| 01:31 | Zenodo record 10.5281/zenodo.14853833, file listing only | one file, `coq-modeling.tar.gz`, 7,159,808,737 bytes, md5 29607d3d2513dab2b1c080e5d16bf5ef | no |

Rule from here to the seal: the step-count rule is applied to the cohort only inside the sealed runner.
