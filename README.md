# Rango re-scored: does retrieving proofs at every step matter?

[Open the website](https://harsh-rango-proof-retrieval.dhruv249983.chatgpt.site) · [Browse the source](https://github.com/Harsh23Kashyap/rango-every-step-retrieval)

**Project guide:** [Results and limitations](FINDINGS.md) · [Study plan](PROTOCOL.md) · [Website setup](website/README.md) · [Release notes](SOURCE_RELEASE_NOTES.md)

An independent study of "Rango: Adaptive Retrieval-Augmented Proving for Automated Software Verification" (Thompson, Saavedra, Carrott, Fisher, Sanchez-Stern, Brun, Ferreira, Lerner and First, ICSE 2025, arXiv 2412.14063, DOI 10.1109/ICSE55347.2025.00161); not affiliated with or endorsed by its authors.

Study and website by Harsh Kashyap.

## The question

Rango proves Coq theorems one tactic at a time and, in the paper's words, "uses retrieval augmentation at every step of the proof". The paper's ablations turn proof retrieval off, but none keeps it on while stopping it from updating. The authors' repository releases one run that does exactly that, `rango-abl-first-step.json`: its proof retriever always queries with the initial proof state. The paper does not report it. This study asks how many theorems the per-step updates add.

## The finding

On the paper's 500-theorem ablation set (Table IV):

- The released every-step configuration proves 150 of 500 (30.0%); the released first-step-only configuration proves 111 of 500 (22.2%).
- Paired by theorem: 100 proved by both, 50 only by every-step, 11 only by first-step-only, 339 by neither.
- Difference: +7.8 percentage points, 95% interval 4.73 to 11.0 (bootstrap over source files inside each of the 12 projects, 5 resampling streams of 10,000 resamples). The interval is conditional on these two released runs. Exact file sign-flip p = 4.3e-6.
- Control: the first-step-only configuration. Per the repository's `scripts/run_thm.py` at commit 0fd949a (a script, not a run log), it has the same proof retriever settings (20 proofs), lemma retrieval and 600 s timeout. It is a separate fine-tuning run (checkpoint-56000 against Rango's checkpoint-54500), and each configuration searched once per theorem, so the 7.8 points are a difference between two released configurations.
- Beside it, the generated-proof-length test (AMENDMENT-1.md): in a one-sentence proof both configurations query with the same initial state. Of the 50 every-step-only wins, 11 are one-sentence proofs, against 1 of the 11 first-step-only wins. The one-step component is +2.0 points (0.75 to 3.46), the multi-step component +5.8 (3.14 to 8.5), and the one-step share of the gap is 0.2564 (95% interval 0.1087 to 0.4286). Part of the gap sits where the query cannot differ; the released runs therefore cannot credit the whole gap to per-step updating.
- What failed: we expected a larger gap on long proofs and did not find one (5 or more human tactics 6.44 points, 1 to 4 tactics 11.19; long minus short -4.75, interval -12.87 to 3.17). The gap is concentrated: CompCert holds 278 of the 500 theorems and 28 of the 50 every-step-only wins; 7 projects favour every-step, 2 first-step-only, 3 tie (sign test p = 0.18, descriptive).
- Withdrawn: the first version used two released Rango files on the Table V set (160 and 170 of 500) as a run-to-run noise floor. The second file's configuration is known only from its name and 170 matches no Table V cell, so that comparison is no longer used.

The full write-up is FINDINGS.md; every number is listed with its evidence path in CLAIMS.md and claims.json.

## What was reproduced, extended and built

- Reproduced (released-output replay): re-scoring the released per-theorem outputs with the authors' rule (proved when a proof is present and its time is under 600 s) matches every count in the paper's Tables II to VIII exactly, including Rango 3,325, Tactician 2,575 and Proverbot 2,007 of 10,396 and the combined rows 3,866 and 3,724.
- Extended: the comparison above with its length decomposition, plus a within-project reanalysis of Table II (Rango against Tactician ratio 1.2913, 95% interval 1.2276 to 1.3641; 1.1742 without CompCert; ahead in 10 of 12 projects) and paired intervals for the smaller gaps the paper reports as counts (post-cutoff projects, Tables IV, VI, VII; all four intervals contain 0).
- Built: a static site with a theorem sheet. A reader picks any of the 500 theorems, sees what each configuration did with it, and downloads a case file that `website/tools/check_export.py` checks against the site's data. The site shows no proof text.

No proof search ran here. Every number comes from the released outputs. A same-checkpoint rerun with paired seeds (AMENDMENT-1.md, Part C) is designed and unrun: the Coq 8.18 build failed on this machine and the 7.16 GB model archive did not finish downloading.

## Layout

- `src/`: the analysis library (scoring rule, pairing, project-stratified file-cluster bootstrap, McNemar and sign tests) and the Amendment 1 analyses (proof-length decomposition, file-level sign-flip test).
- `scripts/`: the baseline replay, the sealed extension and Amendment 1 runners and the receipt wrappers.
- `tests/`: 23 test functions (29 collected cases), one end to end on synthetic files.
- `validate/`: two second implementations (first version and Amendment 1) and the two rerun comparisons.
- `results/`: run outputs, the seal record, the validation and rerun records.
- `environment/`: the lockfile and input hashes.
- `website/`: the site source and build checks.
- PROTOCOL.md and AMENDMENT-1.md (the sealed analyses), BASELINE_FIDELITY.md, FEASIBILITY.md, GAP.md, IDEAS.md, SELECTION.md, SOURCES.md, SUBSTANCE.md.

## How to run

Requirements: git, uv, Python 3.12 (uv installs it), and for the site Node 20.19, or 22.12 and later (Vite 7; built here with Node 24.18.0). No GPU, credentials or network after step 1.

1. Get the released outputs (126 MB of results in a 179 MB repository) into a `cache/` folder two levels above this one, at the commit the hashes were taken from:

   ```
   mkdir -p ../../cache/src
   git clone --filter=blob:none --no-checkout https://github.com/rkthomps/coq-modeling ../../cache/src/coq-modeling
   git -C ../../cache/src/coq-modeling checkout 0fd949a57e0770cb1b2f84ae13f687c2fc0bbd9b
   shasum -a 256 -c <(sed 's#  cache/#  ../../cache/#' environment/inputs.sha256)
   ```

   `RANGO_RESULTS_DIR` points the analysis scripts elsewhere; the validator reads `../../cache` only.

2. Build the environment and run the tests:

   ```
   (cd environment && uv sync --frozen)
   environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
   ```

   Expected: 29 passed.

3. Baseline replay, the sealed extension and Amendment 1 (each writes a new run folder and refuses to overwrite one):

   ```
   environment/.venv/bin/python -B scripts/baseline.py
   environment/.venv/bin/python -B scripts/run_with_receipt.py --label <new-label>
   environment/.venv/bin/python -B scripts/run_amendment_1.py --run-id <new-id>
   ```

4. Validators on the saved results (about 90 s each), writing to scratch files so the kept records stay as they are:

   ```
   environment/.venv/bin/python -B validate/validate_extension.py --out "$(mktemp -d)/validation.json"
   ```

   Expected: passed, 341 checks, 15 corruption tests rejected. The Amendment 1 validator (`validate/validate_amendment_1.py`) wrote `results/amendment-1-validation.json` once: 384 of 384 checks, 21 of 21 corruptions rejected.

5. Site:

   ```
   cd website
   npm ci
   npm run build     # writes public/data.json from the validated results, then dist/
   npm run check     # every field of dist/data.json against claims.json and the results
   npm run preview   # serves dist/ on 127.0.0.1
   ```

   `SITE_BASE` sets the base path (default `./`), `SITE_URL` the canonical address. The build writes no sitemap, and the page carries `noindex`.

The scripts check the seal (`results/freeze.json`) through a small integrity helper, `prt.integrity`, which they load from `../../toolkit`. The public copy of this repository carries that module in `vendor/prt/`, with a note at the end of this file.

## Evidence labels

Counts are a `released-output replay`. The statistics come from the sealed analyses and are labelled `clean rerun`: the first version reproduced all 592 extension values and 301 baseline values in a fresh environment (counts exactly, interval bounds within 0.01), and Amendment 1 reproduced 402 values with 0 differences, with 29 of 29 tests passing. The validators are a `separately implemented local validation`, written by the same author and importing none of the analysis code: 341 of 341 checks and 15 of 15 planted corruptions rejected for the first version (same numpy generator and resampling streams, so matching bounds confirm the method, not independent draws), and 384 of 384 checks and 21 of 21 corruptions for the amendment, with its own random draws and exact sign-flip p values. The seals are local hashes, not an outside registration. The same-checkpoint rerun is `unrun`.

## Limits

- One fine-tuning run per configuration and one stochastic search per theorem per system. Nothing released measures how far two runs of one configuration differ, so no part of the 7.8 points can be credited to updating the query. The 5 resampling streams are draws over fixed outcomes, not search or training seeds.
- The one-step cell is fixed by the winning proof's length, not by a search trace; within 600 s, time spent on longer rollouts changes how many first-sentence samples each configuration draws.
- The control's settings come from `scripts/run_thm.py` at commit 0fd949a, not from a log or manifest of the released runs.
- Intervals are conditional on these 12 projects, which are very unequal in size.
- Released-output replay checks the scoring and the statistics, not that a fresh search would give the same outputs.
- Not run: the same-checkpoint rerun (AMENDMENT-1.md, Part C), the authors' own `replicate.py`, Table IX and Fig. 6. Commands are in FINDINGS.md (Unrun).

## Licences and credits

- Our code and text: MIT (LICENSE).
- Released Rango outputs: github.com/rkthomps/coq-modeling, MIT, copyright (c) 2025 Kyle Thompson. They are read from the clone, not copied here.
- The benchmark projects keep their own licences. The released files embed proof text from them; this repository and the site carry only counts, theorem identifiers, file paths, line numbers and statistics.
- Fonts, icons and the one copied site component: THIRD_PARTY_NOTICES.md, with the licence texts in `licenses/`. Data sources: DATA_AND_LICENSES.md and SOURCES.md.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
