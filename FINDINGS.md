# Findings

Paper: Thompson, Saavedra, Carrott, Fisher, Sanchez-Stern, Brun, Ferreira, Lerner and First, "Rango: Adaptive Retrieval-Augmented Proving for Automated Software Verification", ICSE 2025 (arXiv 2412.14063v3). Data: the per-theorem outputs released in github.com/rkthomps/coq-modeling at commit 0fd949a (MIT). No proof search has run on this machine. Every number below comes from re-scoring the released outputs with the authors' rule: a theorem counts as proved when a proof is present and its time is under 600 s.

This is the second version, written on 10 Dec 2026 after a review of the public files. It adds AMENDMENT-1.md (a generated-proof-length test and cluster-aware inference, locally hash-sealed before it ran) and withdraws the first version's run-to-run noise floor. The first version's outputs are kept unchanged.

## Primary result: two released configurations

The abstract says Rango "uses retrieval augmentation at every step of the proof". None of the paper's ablations keeps proof retrieval but stops it from updating. The repository releases one run that does, and the paper does not report it: `rango-abl-first-step.json`, on the same 500 theorems as the paper's Table IV. Its proof retriever always queries with the initial proof state (`first_step_only=True`). It is also a separately fine-tuned model: `scripts/run_thm.py` names checkpoint `deepseek-bm25-first-step-proof-tfidf-proj-thm-prem-final/checkpoint-56000` for it and `deepseek-bm25-proof-tfidf-proj-thm-prem-final/checkpoint-54500` for Rango. The same script gives both the same proof retriever settings (20 proofs), lemma retrieval and 600 s timeout. That comes from the script at commit 0fd949a, not from a log or manifest of the released runs (see Limits).

- The released every-step configuration proves 150 of 500 theorems (30.0%). The released first-step-only configuration proves 111 of 500 (22.2%).
- Paired by theorem: 100 proved by both, 50 only by every-step, 11 only by first-step-only, 339 by neither.
- Difference: +7.8 percentage points, 95% interval 4.73 to 11.0. The interval comes from a bootstrap that resamples the 216 source files inside each of the 12 projects (5 resampling streams of 10,000 resamples, pooled). It is conditional on these two released runs: it says how stable the gap is to the choice of files, not how far two fresh searches or two fresh training runs would differ. Treating each theorem as its own unit gives 4.8 to 10.8.
- A file-level sign-flip test, which keeps theorems from one file together, gives an exact two-sided p of 4.3e-6; 52 of the 216 files have a nonzero net difference. The exact McNemar p of 4.6e-7 on the 61 discordant theorems treats theorems as independent and is reported as a description only.
- Under the decision rule in the locally hash-sealed protocol (PROTOCOL.md, margin 4.0 points), the label is "every-step better", because the lower bound is above 0. The rule's sub-label "smaller than the margin" does not apply, since the interval reaches past 4.0. The margin was set from the design's projected precision (just above a projected half-width of 3.6 points), not from an argument about what size of gap matters in practice.
- The two configurations differ in the query state and in their fine-tuning runs, and each searched once per theorem. The 7.8 points are a difference between these two released configurations; this analysis does not credit them to updating the query. The two checks that follow, one on generated and one on human proof length, both run against reading the whole gap as an effect of updating.

## Beside it: the generated-proof-length test

In a proof of one tactic sentence, the search only ever queries the proof retriever with the initial state, so both configurations retrieve the same proofs for that sentence. A win of that kind cannot come from updating the query. Each discordant win was put in a one-step cell when the winner's own proof has one sentence, and in a multi-step cell otherwise (rule fixed in AMENDMENT-1.md before the run; comments removed, `Proof.` and `Qed.` lines not counted).

- Of the 50 every-step-only wins, 11 are one-sentence proofs, against 1 of the 11 first-step-only wins.
- One-step component: +2.0 points (95% interval 0.75 to 3.46; unclustered 0.8 to 3.4; exact file sign-flip p = 0.0107). Under the amendment's rule this is "one-step component present": part of the gap sits where the query cannot differ, which points to the first-step checkpoint or its run.
- Multi-step component: +5.8 points (3.14 to 8.5; unclustered 3.2 to 8.4; exact file sign-flip p = 1.5e-4), "multi-step component present". It still mixes updating with any checkpoint difference that shows only on longer proofs.
- The two components add up to the 7.8 points by construction. The one-step share of the gap is 0.2564 (95% interval 0.1087 to 0.4286).
- Of the 31 theorems every-step proves in one sentence, first-step-only also proves 20. Of the 23 first-step-only proves in one sentence, every-step also proves 22. On the 100 theorems both prove, the mean proof length is 3.22 sentences for every-step and 4.15 for first-step-only. These three comparisons are descriptive (no intervals).
- How far this goes: the one-step cell fixes the prompt of the winning sentence, not the whole search. Within 600 s, time spent on longer rollouts changes how many first-sentence samples each configuration draws, so the one-step component is not a pure measure of the checkpoint. If one generated step can hold several sentences, the sentence rule puts such proofs in the multi-step cell, which makes the one-step count conservative. A count by lines instead of sentences agrees on 105 of 261 found proofs and moves 68 of them between cells, because found proofs often put several sentences on one line; the sentence rule, fixed before the run, stays primary.

## What failed

- The mechanism check registered with the primary did not support the hypothesis. We expected the gain to be larger for theorems whose human proof has 5 or more tactics. It was 6.44 points for those (3.35 to 9.75, n = 357) and 11.19 points for proofs of 1 to 4 tactics (4.0 to 18.75, n = 143). Long minus short is -4.75 points (-12.87 to 3.17); the interval contains 0, so the data do not show which group gains more. Together with the one-step component above, this runs against reading the whole gap as an effect of per-step updating.
- The primary is concentrated. Seven projects favour every-step, 2 favour first-step-only and 3 tie (sign test p = 0.18, descriptive). CompCert holds 278 of the 500 theorems and 28 of the 50 every-step-only wins. The success ratio is 1.35 (150 over 111); leaving any one project out keeps it between 1.31 and 1.39 (1.31 without CompCert). Twelve projects of very unequal size cannot support a per-project claim, and the per-project counts carry no intervals.
- The first version used two released Rango files as a yardstick for run-to-run noise. That is withdrawn (next section).

## Two released Rango runs, no longer used as a noise floor

On the paper's Table V set of 500 theorems, the main run (`rango.json`, 160 of 500, the count Table V prints) and an unreported second file (`rango-abl-intersect-final.json`, 170 of 500) disagree on 36 theorems (13 and 23), a difference of -2.0 points (95% interval -3.99 to 0.0). The first version treated this pair as a measure of how much two runs of one configuration differ. That reading does not hold: the second file's configuration is known only from its name, 170 matches no Table V cell (the table prints 160, 159, 111 and 89 for the CoqStoq split and 184, 177, 140 and 127 for the file-wise split), and one pair of runs cannot bound run-to-run variance. An interval that ends at 0.0 fits a systematic difference between two configurations at least as well as replicate noise. No released file measures how far two runs of one configuration differ; the same-checkpoint rerun under Unrun is designed to.

## The paper's no-proof-retrieval ablation as a reference

The paper's no-proof-retrieval ablation proves 102 of the same 500 theorems, 9.6 points below Rango. The first-step-only configuration proves 111, a net 9 more. Paired by theorem, first-step-only proves 25 that the ablation misses and misses 16 that it proves. Every-step proves 61 theorems the ablation misses (and misses 13 it proves); first-step-only proves 18 of those 61. These are three separately trained models, so the counts describe the released runs and do not split the gain into causes.

## Within-project reanalysis of the headline comparison

Paired re-scoring of Table II (10,396 theorems in 446 files), same bootstrap:

- Rango against Tactician: 3,325 against 2,575 proved, ratio 1.2913 (95% interval 1.2276 to 1.3641), difference +7.21 points (5.8 to 8.71; unclustered 6.43 to 8.0). Exact file sign-flip p = 6.1e-21. Rango proves more in 10 of the 12 projects, Tactician in 1, 1 tie (sign test p = 0.012, descriptive).
- CompCert holds 6,091 of the 10,396 theorems (58.6%). Without it the ratio is 1.1742 (1.1039 to 1.2599) and the difference +4.65 points (2.9 to 6.53; unclustered 3.46 to 5.83; exact file sign-flip p = 3.7e-7 over 290 files). Leaving out any other single project keeps the ratio between 1.2864 and 1.3179.
- For theorems whose human proof has 10 or more tactics (4,389), the ratio is 1.4364 (1.2066 to 1.7202), though both tools prove few of them (339 and 236 of 4,389).
- Short proofs make up a similar share of each tool's exclusive wins: 225 of Rango's 1,291 exclusive wins (17.4%) have human proofs of 1 or 2 tactics, against 87 of Tactician's 541 (16.1%). This comparison is descriptive (no interval).
- Rango against Proverbot: 3,325 against 2,007, ratio 1.6567 (1.552 to 1.7769); Rango proves more in all 12 projects.

Smaller gaps the paper reports, with paired intervals:

- Post-cutoff projects (Table III), Rango against Tactician: 352 against 331 of 1,171, ratio 1.0634 (0.9015 to 1.3046), difference +1.79 points (-2.9 to 7.99). The set has 2 projects (bb5 with 24 files, pnvrocqlib with 21), so the file-cluster interval rests on 45 files; unclustered it is -0.6 to 4.18, and the exact file sign-flip p is 0.53. On the two projects created after the model's training cutoff, the lead over Tactician is not resolved. The paper's text gives it as 6% more, without a test.
- Table IV, Rango against no lemma retrieval: 150 against 145 of 500, +1.0 point (-1.21 to 3.19).
- Table VI, BM-25 against TF-IDF proof retrieval: 3,325 against 3,291, +0.33 points (-0.3 to 0.96).
- Table VII, Rango against Rango-PRE: 3,325 against 3,259, +0.63 points (-0.2 to 1.43).

Each of these four intervals contains 0, so this analysis does not resolve those gaps. The paper reports them as counts, without intervals.

## Many intervals at once

The first version's results file holds 22 difference and ratio intervals. At the Bonferroni level for 22 intervals (99.77%), the primary is 3.07 to 12.76, the Table II ratio 1.1964 to 1.4086, the ratio without CompCert 1.0702 to 1.3149 and the post-cutoff difference -5.22 to 11.03. The only interval that excluded 0 at 95% and reaches 0 at this level is the 1-to-4-tactic stratum of the mechanism check (lower bound 0.0). This is a reading aid; the sealed decision rule is unchanged, and the two new components are not among the 22.

## Checks behind these numbers

- Baseline (released-output replay): every count in the paper's Tables II to VIII matches exactly, including the two combined-tool rows (3,866 and 3,724 of 10,396), and the Fig. 5 length bins match the bars within 1 point. The baseline run the claims cite, `results/baseline/run-20261209T023302/`, is the clean-rerun baseline run; BASELINE_FIDELITY.md records it, and its 301 values are identical to the earlier `run-20261209T012532`.
- Locally hash-sealed protocols: PROTOCOL.md (results/freeze.json) before the first run, with the first-step outcomes on the 500 theorems unread (results/exposure-ledger.md); AMENDMENT-1.md (results/freeze-amendment-1.json) before its run, written when every first-version number was known and after 7 proof texts were read to check the format (results/amendment-1/exposure-ledger.md). The seals are local hashes, not an outside registration.
- Second implementations, written by the same author from the protocol texts and the raw released files and importing none of the analysis code: for the first version, 341 of 341 checks passed and 15 of 15 planted corruptions were rejected (results/extension-validation.json); it used the same numpy generator and resampling streams, so its matching bounds confirm the method, not independent draws. For the amendment, 384 of 384 checks passed and 21 of 21 planted corruptions were rejected (results/amendment-1-validation.json), with its own random draws (one-step 0.74 to 3.47, multi-step 3.16 to 8.48) and exact sign-flip p values computed by convolution. It also recounted proof steps on its own; the line-count diagnostic gives 105 agreements after comment removal and 106 on lines as written, with 68 cell changes either way.
- Clean reruns in fresh environments: the first version reproduced all 592 extension values and 301 baseline values (results/rerun.v1.json); the amendment reproduced 402 values with 0 differences, and 29 of 29 tests passed (results/rerun.json).

## Limits

- One fine-tuning run per configuration and one stochastic search per theorem per system. Nothing released measures how far two searches or two training runs of the same configuration differ, so no part of the 7.8 points can be credited to updating the query. The 5 resampling streams are draws over fixed outcomes, not search or training seeds; the bar of more seeds than the paper is met only by fresh searches, which have not run.
- The control's settings (BM-25 proof retrieval with 20 proofs, TF-IDF lemma retrieval with 50 premises, the same searcher and timeout) come from `scripts/run_thm.py` at commit 0fd949a, not from a log or manifest of the released run. The clone is shallow, so the file's history was not checked.
- The one-step cell is fixed by the winning proof's length, not by a search trace; the released files hold proof text only.
- Intervals are conditional on these 12 projects. They say how stable a result is to the choice of files within them, not how it would carry to other Coq projects. One project in the 500-theorem set (hoare-tut, 1 theorem) has a single file and adds no variance to the file-cluster bootstrap.
- Released-output replay checks the scoring and the statistics. It does not check that the released outputs are what a fresh search would produce.
- Public outputs carry counts, theorem identifiers and statistics only. The released files embed proof text from the benchmark projects, which keep their own licences.

## Unrun

- The same-checkpoint rerun (AMENDMENT-1.md, Part C): Rango's checkpoint-54500 with only `first_step_only` toggled, on 20 of the 61 discordant theorems (16 every-step-only, 4 first-step-only) with seeds 1 to 5 in both arms, 200 searches of at most 600 s (33.3 hours), Coq 8.18 through opam and the model on the MPS GPU, no Docker. Its runner and patches are to be sealed in AMENDMENT-2.md before any cohort search. Status at 04:10 on 10 Dec: the first build of the Coq 8.18 opam switch resolved its plan and built 32 packages, then 22 source downloads from github.com and ocaml.janestreet.com failed because the host names did not resolve during a network outage, and opam removed the partial switch. The retry (`cd toolkit && PRT_HEAVY_GB=6 python3 -m prt heavy -- bash scripts/native/retry_opam_switch.sh` from the package root) fetched its sources without a download error and built 67 packages, OCaml 4.14.0 and dune 3.23.1 among them; then the `./configure` step of coq-core 8.18.0 crashed with a segmentation fault (exit 139, inside `dune exec`) at 04:04, and opam removed the partial switch again. The crash is not yet diagnosed, so it is not yet known whether Coq 8.18 can be built on this machine. The resumed download of the 7,159,808,737-byte model archive (`cd toolkit && PRT_HEAVY_GB=1 python3 -m prt heavy -- bash scripts/native/resume_zenodo.sh`) holds 175,691,112 bytes and is retrying because zenodo.org stopped resolving again; at the 113 to 300 kB/s measured earlier, 6 to 17 hours remain. Part C is pending. Until it finishes, the released-output audit above is the deliverable.
- The authors' own `scripts/replicate.py`, which needs the coqpyt submodule (empty in the shallow clone) and eight more packages: `git -C <cache>/src/coq-modeling submodule update --init coqpyt && uv pip install hypothesis ipdb gitpython edist seaborn tqdm pyyaml requests && cd <cache>/src/coq-modeling && PYTHONPATH=src:coqpyt:../CoqStoq python scripts/replicate.py --tab2`.
- Table IX (needs the `edist` package and proof texts) and Fig. 6 (needs the 7.16 GB dataset for dependency counts).
