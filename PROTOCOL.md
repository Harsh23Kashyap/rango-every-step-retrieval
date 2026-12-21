# Protocol: does Rango's retrieval need to update at every proof step?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-09 before the extension ran. The baseline (released-output replay of Tables II to VIII) is done and matched exactly. Exposure before the seal is listed in `results/exposure-ledger.md`: the first-step file was read for its theorem keys only, and no paired quantity on the evaluation cohort was computed.

## Question

Rango retrieves similar proofs "at every step of the proof". Does updating the proof retrieval at each step prove more theorems than retrieving once from the initial proof state, when both models are trained and run the same way otherwise?

## Hypothesis

H1: every-step Rango proves more theorems than first-step-only Rango on the 500 Table IV theorems. Mechanism: per-step BM-25 queries follow the changing goals, so the gain should be larger for theorems whose human proof has 5 or more tactics than for those with 1 to 4. The alternatives are a tie inside the margin (retrieving once explains the gain) and the reverse.

## Data

- Released per-theorem outputs from github.com/rkthomps/coq-modeling at commit 0fd949a (MIT): `rango.json` (every-step Rango, 10,396 theorems), `rango-abl-first-step.json` (model id `first-step` in `scripts/run_thm.py`: checkpoint `deepseek-bm25-first-step-proof-tfidf-proj-thm-prem-final/checkpoint-56000`, proof retriever with `first_step_only=True`, lemma retrieval as in Rango; 500 theorems), `human.json` for human proof lengths, and the files listed in the secondary measures. All sha256 values are in `environment/inputs.sha256`.
- Both systems ran with one RTX 2080 Ti GPU and one CPU, 10 minute timeout, temperature 1.0, one run per theorem (hardware strings in the files).
- Limits: one stochastic run per theorem per system, so per-theorem outcomes include search luck; the first-step model is a separate training run, as are the paper's Table IV ablations.

## Evaluation cohort

- Fixed rule: the 500 theorems of the paper's Table IV ablation set, defined as the key set (project, file, start line) of `rango-abl-no-lemmas.json`, which equals the key set of `rango-abl-first-step.json`. 12 projects, 216 files; 143 theorems with 1 to 4 human tactics and 357 with 5 or more.
- Development slice used before the seal: the 438 theorems of the Table V set outside the Table IV set (46 files). It is disjoint from the cohort and served only for the discriminating-power check.

## Methods

- Scoring rule copied from the authors' `replicate.py`: proved when the proof is present, the time is present and the time is under 600 s. Human tactic count as in their `proof_length`.
- For each theorem in the cohort, pair the every-step outcome (from `rango.json`, restricted to the cohort, as the paper does for Table IV) with the first-step-only outcome.
- Runner: `scripts/run_extension.py --label primary`, using `src/rango_reanalysis.py`. It checks the seal and the input hashes, refuses to overwrite a run directory, logs progress to JSONL and writes `results/extension/primary/extension-results.json`.

## Control

The strongest equally informed control is the released first-step-only Rango: same base model, same lemma retriever, same proof bank, same 20-proof budget, same searcher, same hardware and timeout; it differs only in which proof state queries the proof retriever (and in its own fine-tuning run). The paper's no-proofs ablation (102 of 500) serves as a reference effect size, not as the control.

## Primary endpoint

Difference in proved share, every-step minus first-step-only, on the 500 cohort theorems, in percentage points, with a 95% percentile interval from a project-stratified file-cluster bootstrap. Numerical targets, decided by the interval with equivalence margin M = 4.0 points:

- every-step better: lower bound above 0 (labelled "smaller than the margin" when the whole interval lies under 4.0);
- tie: interval inside [-4.0, +4.0] and containing 0;
- first-step-only better: upper bound below 0;
- inconclusive: interval contains 0 and extends past either margin.

## Analysis plan

- Independent unit: the source file. Theorems in one file share definitions and the same retrievable proofs, so files are resampled with replacement inside each project; projects are fixed strata (12 projects, one of which holds 278 of 500 cohort theorems, are too few and too unequal for a project-level bootstrap). The interval is conditional on these projects.
- Resamples: seeds 11, 23, 37, 53 and 71, 10,000 resamples each; the reported interval pools all 50,000; per-seed intervals are reported to show stability.
- Also reported: exact two-sided McNemar test on the discordant pairs, per-project paired counts, a sign test across projects, and Fig. 5 length bins for both systems.
- Mechanism check: difference for 5 or more human tactics minus difference for 1 to 4, with its pooled bootstrap interval. Supported when the interval is above 0. It is secondary and expected to be underpowered.
- Minimum detectable effect and sample size: the development slice projects a 95% half-width of about 3.6 points at 500 theorems for a close variant (no lemmas) and about 4.9 points for a distant one (no proofs). The unclustered 80% power minimum detectable effect is 4.2 points at the no-lemmas discordance rate (11.0%). The cohort spreads over 216 files against 46 in the slice, so its clustering penalty should be no larger. The margin of 4.0 points is set just above the projected close-variant half-width, so a tie can be declared only when the observed difference is near 0. It is 42% of the paper's no-proofs effect (9.6 points).
- Discordant-pair floor: if fewer than 20 theorems are discordant, report the counts and the exact McNemar p value only, and call the interval unreliable.
- Discriminating-power check (done before the seal on the development slice): the paper's Table V ordering appears (Rango 139, no proofs 93, no retrieval 77 of 438) and the no-proofs effect is resolved (interval 4.39 to 14.76 points). The design can therefore show an effect of the no-proofs size and cannot resolve one of 1 to 3 points; that limit is stated here rather than corrected after the fact. Design changes made because of this check: file-level instead of project-level clustering, and a tie requires the interval inside plus or minus 4.0 points.
- Inconclusive is defined in the Primary endpoint section; it is a reportable result, not a failure.

## Secondary measures

All with the same bootstrap (5 seeds by 10,000), exact McNemar and per-project counts:

1. Table II reanalysis, Rango against Tactician and against Proverbot on 10,396 theorems: difference and success ratio with intervals; the same for theorems with 10 or more human tactics and without CompCert; per-project McNemar; sign test across the 12 projects; leave-one-project-out ratios; share of each tool's exclusive wins whose human proof has 1 to 2 tactics.
2. Cutoff set, Rango against Tactician on 1,171 theorems: difference, ratio, McNemar, per-project counts.
3. Noise floor: Rango (`rango.json`) against the second released run labelled CoqStoq-split Rango on the Table V set (`rango-abl-intersect-final.json`, 500 theorems). The configuration identity of the second run is inferred from its file name and the Table V layout, and is reported as such.
4. Paired intervals for three small gaps the paper reports: Table IV Rango against no lemmas (150 against 145 of 500), Table VI BM-25 against TF-IDF (3,325 against 3,291), Table VII Rango against Rango-PRE (3,325 against 3,259).

## Costs

CPU only, expected under 5 minutes, no network, no GPU, no model inference, no paid service.

## Rerun tolerance

The analysis is deterministic given the inputs and seeds. A clean rerun from a fresh run label must reproduce every count exactly and every interval bound to within 0.01 points (rounding). Anything else is a discrepancy to investigate before any claim is made.

## Failure handling

- Seal or input hash mismatch, or a cohort key mismatch: the runner stops; the failure is kept with its log, and any correction goes in `AMENDMENT-<n>.md` and a new run label.
- A crash midway leaves its run directory and progress log in place; the rerun uses a new label.
- No result is edited after the run. If an analysis error is found, the original output stays and the corrected one is a new, labelled run under an amendment.

## Validation scope

- Validated: the scoring rule against every published count of Tables II to VIII (exact), the combined-row rule against Table II's combined rows, the tactic count against Fig. 5, and the statistics functions and the runner by 14 tests on synthetic data (exact McNemar against SciPy's binomial test, seal and overwrite refusals, and one end-to-end runner pass over synthetic result files).
- Not validated: whether the released first-step run used the same proof bank and budget as Rango beyond what `scripts/run_thm.py` shows; whether the second Table V run is the same configuration; anything about a fresh search on this machine.

## Unrun

- The extension itself (this protocol), until the next stage. From the package root, with the shared toolkit two levels up: `python3 -m prt heavy -- environment/.venv/bin/python scripts/run_extension.py --label primary` (run from `../../toolkit` with absolute paths to these two files), then a clean rerun with `--label rerun`.
- The authors' `replicate.py`, Table IX, Fig. 6 and the native rerun of about 20 theorems; exact commands in FEASIBILITY.md.
