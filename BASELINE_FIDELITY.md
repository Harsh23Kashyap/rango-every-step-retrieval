# Baseline fidelity

Written 2026-12-09 before the baseline script ran. The Verdict section is filled after the run.

## Reported

All numbers are from arXiv 2412.14063v3 (the ICSE 2025 paper), proved counts out of the stated theorem totals, 10 minute timeout.

- Table II, CoqStoq benchmark, 12 projects, 10,396 theorems: Rango 3,325 (32.0%), Tactician 2,575 (24.8%), Proverbot 2,007 (19.3%); per-project counts as printed (CompCert 1,977 / 1,427 / 1,308 of 6,091 down to HoareTut 8 / 7 / 7 of 25). Combined rows: Rango + Tactician 3,866 (37.2%), Rango + Proverbot 3,724 (35.8%).
- Table II right, Coq 8.11 subset, 496 theorems: Rango* 276 (55.6%), Graph2Tac 265 (53.4%), combined 319 (64.3%).
- Table III, cutoff projects, 1,171 theorems: Rango 352 (30.1%), Tactician 331 (28.3%), Proverbot 217 (18.5%).
- Table IV, 500-theorem ablation set: Rango 150 (30.0%), without lemmas 145 (29.0%), without proofs 102 (20.4%), without retrieval 93 (18.6%).
- Table V, 500 theorems in both test sets: CoqStoq-split models Rango 160, no lemmas 159, no proofs 111, no retrieval 89; file-wise-split models 184, 177, 140, 127.
- Table VI, full benchmark: BM-25 3,325, TF-IDF 3,291 (31.7%), CodeBERT 2,283 (22.0%).
- Table VII: Rango 3,325, Rango-PRE 3,259 (31.3%), Hybrid 3,478 (33.5%); cutoff set 352, 350 (29.9%), 380 (32.5%).
- Table VIII, ablation set: rollout 150 (30.0%), best-first beam 142 (28.4%), best-first temperature 125 (25.0%).
- Fig. 5, success rate by length of the human proof (bins 1 to 4, 5 to 8, 9 to 12, 13 to 16, 17 to 20, 21+): bar chart only, read by eye as roughly 59%, 40%, 21%, 12%, 5%, 2% for Rango.

## Ours

- Route: released-output replay. The 28 JSON files in `results/` of github.com/rkthomps/coq-modeling at commit 0fd949a (MIT), sha256 pinned in `environment/inputs.sha256`. No proof search is rerun.
- Scoring rule copied from `scripts/replicate.py` (`results_to_df`, `create_joint_eval` with `normalize=False`, `proof_length`): a theorem counts as proved when the proof is not null, the time is not null and the time is under 600 s. A combined row takes an outer merge on (project, path, start line), time = Python `min(time_1, time_2)` and proved = (proved_1 or proved_2) and time < 600.
- Implementation: our own code in `src/rango_reanalysis.py`, not the authors' script. Their script imports the coqpyt submodule, which the shallow clone does not contain, so running it is recorded as unrun.
- Hardware and software differ from the paper's (Apple M4 Pro, Python 3.12.13, pandas 2.2.3), but no search runs here, so none of that can change a count.
- Development slice (the only per-theorem paired analysis before the seal): the 438 theorems of the Table V set that are not in the Table IV set. On it we compute the Table V ordering, the disagreement between two released runs of Rango configurations, and the projected interval width for the sealed design. The Table IV set itself is the evaluation cohort and receives only the published marginal counts.
- Fig. 5 numbers are computed exactly from `human.json` with the authors' tactic-count rule; the paper gives only bars.

## Tolerance

- Every table count above: exact match, tolerance 0 theorems. A replay of fixed outputs with a copied rule has no source of variation, so any difference is a scoring or data discrepancy that must be explained before the seal.
- Percentages: match to the printed one decimal place.
- Fig. 5: within 3 percentage points of the values read by eye from the bar chart, because those values are themselves approximate.
- If a count misses: check the NaN order of `min`, duplicate keys and the filter set, record the cause here, and do not proceed to the seal until it is explained.

## Verdict

Within tolerance. Run 2026-12-09 01:20, `results/baseline/run-20261209T012049/baseline.json`, log `results/baseline/logs/baseline-run1.log`, all 28 input hashes verified. Evidence label: released-output replay.

- Table II: all 36 per-project counts and the three totals match exactly (Rango 3,325, Tactician 2,575, Proverbot 2,007 of 10,396). Combined rows 3,866 (37.2%) and 3,724 (35.8%) match. Graph2Tac subset 276, 265 and 319 of 496 match.
- Table III: 352, 331, 217 of 1,171 match.
- Table IV: 150, 145, 102, 93 of 500 match.
- Table V: CoqStoq split 160, 159, 111, 89; file-wise split 184, 177, 140, 127; all match.
- Table VI: 3,325, 3,291, 2,283 match. Table VII: 3,325, 3,259, 3,478 and 352, 350, 380 match. Table VIII: 150, 142, 125 match.
- Fig. 5, exact from `human.json`: Rango 59.6% (1,911 of 3,204), 40.3% (984 of 2,441), 20.8% (262 of 1,259), 11.9% (96 of 807), 5.4% (31 of 574), 1.9% (41 of 2,111). Every bin is within 1 point of the by-eye reading, inside the 3 point tolerance.
- Not checked: Table IX (edit distance needs the `edist` package and the proof texts are not needed for this study) and Fig. 6 (needs the 7.16 GB dataset for dependency counts). Both are listed as unrun in FEASIBILITY.md.

Development slice (438 theorems, 46 files, 10 projects), used for the discriminating-power check:

| Rango compared with | Rango proved | Other proved | Rango only | Other only | Exact McNemar p | File-cluster 95% interval for the difference, points |
|---|---|---|---|---|---|---|
| second released Rango run (Table V file `intersect-final`) | 139 | 145 | 13 | 19 | 0.377 | -3.41 to 0.65 |
| no lemmas | 139 | 139 | 24 | 24 | 1.000 | -4.23 to 3.35 |
| no proofs | 139 | 93 | 59 | 13 | 3.8e-8 | 4.39 to 14.76 |
| no retrieval | 139 | 77 | 77 | 15 | 3.3e-11 | 6.11 to 19.09 |

Run 1 logged three NumPy floating-point warnings from the BLAS matrix product in the bootstrap. The bootstrap was switched to integer arithmetic and rerun with warnings as errors (`results/baseline/run-20261209T012532/`, log `baseline-run2.log`): every count and every interval is identical to run 1, so the warnings did not change any number. Both runs are kept.

The paper's ordering (Rango above no proofs above no retrieval) shows on the slice, and the no-proofs effect is resolved. Scaled to 500 theorems, the 95% half-width is about 3.6 points for a close variant and about 4.9 points for one as different as no proofs. Two runs labelled as the same configuration disagree on 32 of 438 theorems (7.3%). The decision this leads to is recorded in PROTOCOL.md under Analysis plan.

Clean-rerun baseline run (added 10 Dec). `results/baseline/run-20261209T023302/` is a third run of `scripts/baseline.py`, made during the v1 clean rerun in a fresh venv built with `uv sync --frozen` and UV_NO_CACHE=1. Its record is `results/rerun.v1.json`, which `results/rerun.json` embeds. Compared leaf by leaf with run-20261209T012532, all 301 values are identical (0 differences). All three runs are kept.
