# Amendment 1: generated-proof-length test, cluster-aware inference, and a same-checkpoint rerun design

## Status at registration

UNRUN; locally frozen with `python3 -m prt seal ... --out results/freeze-amendment-1.json --label amendment-1`. Written 2026-12-10, after the sealed v1 run and after a ten-model review of the public files. PROTOCOL.md, `results/freeze.json` and every v1 output stay as they are; this amendment adds analyses and never edits a sealed file or an earlier result. New outputs go to `results/amendment-1/<run-id>/`, which the runner refuses to overwrite.

What was known when this was written: every v1 number (primary 150 against 111 of 500, +7.8 points, 4.73 to 11.0; the human-length mechanism check, -4.75 points, -12.87 to 3.17; all secondary measures). What was not computed: any tabulation of generated proof length by system on the 500 theorems. Before writing the step-count rule, the text of 7 found proofs (the first 4 proved rows of `rango.json` and the first 3 of `rango-abl-first-step.json` in the cohort, in file order) was printed to check the format. The record is in `results/amendment-1/exposure-ledger.md`.

## Why

The review found that the v1 primary compares two released configurations, each its own fine-tuning run with one stochastic search per theorem, so the 7.8 points cannot be credited to updating the retrieval query alone. It also found that the exact McNemar test treats theorems as independent, against the file clustering the analysis itself uses, and that two control sentences rest on an invalid one-pair noise floor. This amendment adds three things: (A) analyses of the released outputs that can separate part of the checkpoint difference from the query difference, (B) cluster-aware and unclustered inference beside the v1 intervals, and (C) the design of a native rerun that holds the checkpoint fixed and toggles only the query state. The noise-floor comparison (PROTOCOL.md, secondary measure 3) is not rerun and is no longer used as a yardstick.

## Part A: generated-proof-length test

### Question

In a proof of one tactic sentence, the only proof state the search ever queries the proof retriever with is the initial state, so every-step and first-step-only retrieval prompt the model identically for that sentence. A theorem won by one system with a one-sentence proof therefore cannot be a win from retrieval updating. Does the every-step advantage appear among such wins?

### Step count

For a found proof string: remove comments `(* ... *)`, split into sentences at whitespace that follows a period, drop an opening sentence that starts with `Proof` (`Proof.`, `Proof with ...`, `Proof using ...`) and a closing `Qed.`, `Defined.`, `Admitted.` or `Abort.`. The step count L is the number of sentences left. A diagnostic count uses non-empty lines with the same opening and closing lines dropped; the runner reports how often the two counts agree and whether any theorem changes cell between them.

### Endpoint

For each of the 500 cohort theorems, a discordant win is assigned to the one-step cell when the winning system's own proof has L of 1 or less, and to the multi-step cell otherwise. With a1 and b1 the every-step-only and first-step-only wins in the one-step cell, and a2 and b2 in the multi-step cell:

- one-step component D1 = 100 (a1 - b1) / 500 points; multi-step component D2 = 100 (a2 - b2) / 500 points; D1 + D2 equals the v1 primary difference exactly.
- Intervals: the v1 project-stratified file-cluster bootstrap, 5 bootstrap streams (seeds 11, 23, 37, 53, 71) of 10,000 resamples, pooled. These seeds are random-number streams for resampling, not search or training seeds; every interval is conditional on the released runs.
- Decision for D1, fixed now: "one-step component present" when the D1 interval lies above 0 (part of the gap cannot come from updating the query); "reverse one-step component" when it lies below 0; "no one-step component resolved" otherwise. The same three labels apply to D2 with "multi-step component".
- Also reported: a1, b1, a2, b2 with exact two-sided binomial p values (descriptive); the share D1 / (D1 + D2) with its bootstrap interval; for theorems both systems prove, the L of each proof and the counts with L of 1 or less; among theorems one system proves in at most one step, the share the other system also proves, for each direction; the L distribution of each system's proofs in bins 1, 2, 3 to 4, 5 or more.

### What the result can and cannot say

A one-step component above 0 shows that the first-step-only configuration is weaker even where the query cannot differ, which points to its checkpoint or run. A one-step component near 0 shows no such weakness on one-step proofs and is consistent with updating, without proving it: the multi-step component still mixes updating with any checkpoint difference that only shows on longer proofs. Part C is the test that separates them.

## Part B: inference beside the v1 intervals

1. Cluster-aware paired test: a file-level sign-flip randomization test. Under the null that the two systems' outcomes are exchangeable within each file, each file's net difference (proved by A minus proved by B) keeps or flips its sign with probability one half. Statistic: the total net difference; 200,000 random sign assignments (seed 20261210); two-sided p = (1 + count of resampled totals at least as large in absolute value as the observed) / (1 + 200,000). Run for the primary, D1, D2, Table II Rango against Tactician (all theorems and without CompCert) and the cutoff set. The exact McNemar p values of v1 are kept as descriptive counts.
2. Unclustered interval: the same bootstrap with each theorem as its own unit inside project strata, for the primary, D1, D2, Table II Rango against Tactician and the cutoff set, printed beside the file-cluster interval.
3. Files per stratum: files and theorems per project for the 500-theorem cohort, the cutoff set and the full benchmark, and the number of projects with a single file (those strata add no variance to a file-cluster bootstrap).
4. Three-way table on the 500 theorems for every-step Rango, first-step-only and the paper's no-proof-retrieval ablation (the 8 cells), to state the 111 against 102 comparison as a net count with its paired counts.
5. Multiplicity: the k difference and ratio intervals in the v1 results file are recomputed with the sealed v1 functions and the same streams, and each is reported at the Bonferroni level 1 - 0.05/k beside its 95% interval, with k stated. This is a reading aid; the v1 decision rule is unchanged.

## Part C: same-checkpoint native rerun (design sealed here, runner sealed later)

### Question

With one checkpoint, does toggling only the proof retriever's query state (`first_step_only` False against True) change how often a theorem is proved?

### Design

- Checkpoint: Rango's `models/deepseek-bm25-proof-tfidf-proj-thm-prem-final/checkpoint-54500` from Zenodo record 10.5281/zenodo.14853833 (`coq-modeling.tar.gz`, 7,159,808,737 bytes, md5 29607d3d2513dab2b1c080e5d16bf5ef), weights converted once to safetensors if released only as a torch pickle, per the package standard.
- Arms: the artifact's `rango` configuration (TF-IDF lemma retrieval with 50 premises, BM-25 proof retrieval with 20 proofs, rollout searcher, 600 s timeout) with `first_step_only=False`, and the same configuration with `first_step_only=True`. Nothing else differs.
- Theorems: 20 from the 61 theorems the released configurations disagree on, 16 drawn from the 50 every-step-only and 4 from the 11 first-step-only (proportional allocation, rounded). Each group's keys are sorted by (project, path, line) and permuted with `numpy.random.default_rng(20261210)`; the first 16 and the first 4 are taken. If a theorem's project cannot be built or the theorem cannot be located in the CoqStoq test list, the next key in the same group's order replaces it, and every replacement is reported. Under the null of no toggle effect the two arms have the same success probability on every theorem, so selecting on released outcomes does not bias the paired test; the estimate applies to these 20 theorems only.
- Seeds: 1 to 5 through the tactic generator's `set_seed`, the same seed in both arms of a pair (the artifact fixes seed 0 for every search). 200 searches in all. Arm order within each (theorem, seed) pair and the order of pairs are randomized with `default_rng(20261211)` so machine load does not line up with an arm.
- Machine: Apple M4 Pro, model on the MPS GPU in bfloat16, Coq 8.18 through opam, no Docker, no CUDA. The model process holds at most about 8 GB.
- Primary endpoint: D_native = mean over the 20 theorems of the per-theorem success-rate difference over the 5 seeds, every-step minus first-step-only, in points. Interval: theorem-level bootstrap, 5 streams of 10,000 resamples. Exact randomization p value by flipping the sign of each theorem's difference (all 2^20 assignments).
- Decision: "same-checkpoint updating effect" when the interval lies above 0; "reverse effect" when it lies below 0; "not resolved" otherwise. With 20 theorems no tie can be declared, and none will be.
- Secondary: D_native in each selection group; success counts by arm and seed; search time to success; the share of every-step successes whose proof has L of 1 or less.

### Runner and sealing order

The runner, the MPS device patch and the seed patch depend on a toolchain that is not yet built here. They are written after the build, smoke-tested on two theorems outside the 500-theorem cohort, and sealed in AMENDMENT-2.md before the first cohort search. Any change to this design after that point needs a further amendment.

## Costs

Parts A and B: CPU only, about 2 minutes, no network. Part C: a 7.16 GB download, an opam switch with Coq 8.18 and the CoqStoq test projects (about 1 to 3 hours to build), and at most 200 searches of 600 s (33.3 hours) plus model loading.

## Rerun tolerance

Parts A and B are deterministic given inputs and seeds: a clean rerun must match every count exactly and every interval bound and p value within 0.01 (points, ratio units or probability). Part C is stochastic on MPS; its rerun check is a repeat of 2 recorded pairs, reported as agreement counts, not as a match.

## Failure handling

Seal or input hash mismatch: the runner stops before reading outputs. A crash keeps its run directory and progress log; the rerun takes a new run id. If the step-count rule fails on any found proof (L below 0 or a parse exception), the runner stops and the rule is fixed in a further amendment with a new run id. For Part C, a toolchain step that cannot be done free and without Docker is recorded with its exact command and error, and the released-output audit stays the deliverable.

## Validation scope

Validated here: the step-count rule, the decomposition identity D1 + D2 = primary, the sign-flip test and the overwrite and seal refusals, by tests on synthetic data (`tests/test_amendment1.py`). A second implementation of Parts A and B is for the validation stage. Not validated: that a one-sentence proof was produced in a single search step (the released files hold proof text, not search traces).

## Unrun

Parts A and B until the run below; Part C until AMENDMENT-2.md is sealed. Commands: from the toolkit, `environment/.venv/bin/python scripts/receipt_call.py --receipt results/amendment-1/receipts/<run-id>.json.gz -- environment/.venv/bin/python scripts/run_amendment_1.py --run-id <run-id>` with absolute paths.
