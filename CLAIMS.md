# Claims

Every sentence and number that may appear on the site or in the email, with its evidence label and source. `claims.json` holds the same list in machine-readable form, with the exact display values. Evidence paths are relative to the package root; `#/...` is a JSON pointer into that file.

This is the second version (10 Dec 2026, fix round). C1 to C21 keep their first-version ids; C3, C4, C5, C6, C17 and C19 are rewritten, and C22 to C30 come from AMENDMENT-1.md. The first version's files are kept byte for byte under `private/v1-docs/`.

## C1

The released every-step configuration proves 150 of 500 theorems (30.0%); the released first-step-only configuration, whose proof retriever always queries with the initial proof state, proves 111 of 500 (22.2%).

- Label: released-output replay
- Evidence: `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/diff/a_proved`; `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/diff/b_proved`; `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/diff/n`; `results/rerun.v1.json#/matched`

## C2

Paired by theorem, 100 are proved by both, 50 only by every-step, 11 only by first-step-only and 339 by neither; the exact McNemar p of 4.6e-7 on the 61 discordant theorems treats theorems as independent and is a description only.

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/diff/paired`; `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/diff/mcnemar_p`; `results/rerun.v1.json#/matched`

## C3

The released every-step configuration proves 7.8 percentage points more of the 500 theorems than the released first-step-only configuration (95% interval 4.73 to 11.0, file-cluster bootstrap inside each of 12 projects, 5 resampling streams of 10,000 resamples). The interval is conditional on these two released runs, which differ in their fine-tuning runs as well as in the query state, so the gap is not credited to updating the query.

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/diff/diff_pp`; `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/diff/ci95_pp`; `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/diff/ci95_pp_per_seed`; `results/extension-validation.json#/passed`; `results/rerun.v1.json#/matched`

## C4

Under the decision rule in the locally hash-sealed protocol (margin 4.0 points), the label is every-step better, because the interval's lower bound is above 0; the margin was set from the design's projected precision, not from an argument about what size of gap matters.

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/decision`; `results/extension/primary/extension-results.json#/margin_pp`; `results/freeze.json`

## C5

The paper's no-proof-retrieval ablation proves 102 of the same 500 theorems, 9.6 points below Rango. The first-step-only configuration proves a net 9 more: 25 that the ablation misses, against 16 the ablation proves and it misses. Of the 61 theorems every-step proves and the ablation misses, first-step-only proves 18. These are three separately trained models, so the counts do not split the gain into causes.

- Label: released-output replay
- Evidence: `results/baseline/run-20261209T023302/baseline.json#/tables/IV`; `results/amendment-1/a1/amendment-1-results.json#/part_b_three_way/first_step_vs_no_proofs`; `results/amendment-1/a1/amendment-1-results.json#/part_b_three_way/every_step_vs_no_proofs`; `results/amendment-1/a1/amendment-1-results.json#/part_b_three_way/cells/es1_fs1_np0`

## C6

Two released Rango files on the paper's Table V set (160 and 170 of 500) disagree on 36 theorems (13 and 23), a difference of -2.0 points (95% interval -3.99 to 0.0). The second file's configuration is known only from its name and 170 matches no Table V cell, so this pair is not used as a measure of run-to-run noise.

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/noise_rango_vs_second_run_table5_set/diff`; `results/rerun.v1.json#/matched`

## C7

The mechanism check failed: the gap was 6.44 points for theorems with 5 or more human tactics (3.35 to 9.75, n = 357) and 11.19 points for 1 to 4 tactics (4.0 to 18.75, n = 143); long minus short is -4.75 points (-12.87 to 3.17), so the data do not show which group gains more.

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/stratum_long5plus`; `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/stratum_short1to4`; `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/interaction_long_minus_short_pp`

## C8

Across projects, 7 favour every-step, 2 favour first-step-only and 3 tie (sign test p = 0.18, descriptive); CompCert holds 278 of the 500 theorems and 28 of the 50 every-step-only wins; the success ratio is 1.35 (150 over 111) and stays between 1.31 and 1.39 when any one project is left out.

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/sign_test`; `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/by_project/compcert`; `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/leave_one_project_out_ratio`

## C9

On the full benchmark, Rango proves 3,325 and Tactician 2,575 of 10,396 theorems, a ratio of 1.2913 (95% interval 1.2276 to 1.3641) and a difference of +7.21 points (5.8 to 8.71; unclustered 6.43 to 8.0; exact file sign-flip p = 6.1e-21); Rango proves more in 10 of 12 projects, Tactician in 1, with 1 tie (sign test p = 0.012, descriptive).

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/table2_rango_vs_tactician/diff`; `results/extension/primary/extension-results.json#/table2_rango_vs_tactician/ratio`; `results/extension/primary/extension-results.json#/table2_rango_vs_tactician/sign_test`; `results/amendment-1/a1/amendment-1-results.json#/part_b_inference/table2_rango_vs_tactician/unclustered_ci95_pp`; `results/amendment-1-validation.json#/recomputed/part_b/table2_rango_vs_tactician/p_exact`; `results/rerun.json#/matched`

## C10

CompCert holds 6,091 of the 10,396 theorems (58.6%); without it the Rango to Tactician ratio is 1.1742 (1.1039 to 1.2599) and the difference +4.65 points (2.9 to 6.53; unclustered 3.46 to 5.83; exact file sign-flip p = 3.7e-7 over 290 files), and leaving out any other single project keeps the ratio between 1.2864 and 1.3179.

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/table2_rango_vs_tactician/stratum_no_compcert`; `results/extension/primary/extension-results.json#/table2_rango_vs_tactician/leave_one_project_out_ratio`; `results/extension/primary/extension-results.json#/table2_rango_vs_tactician/by_project/compcert/n`; `results/amendment-1/a1/amendment-1-results.json#/part_b_inference/table2_rango_vs_tactician_no_compcert`; `results/amendment-1-validation.json#/recomputed/part_b/table2_rango_vs_tactician_no_compcert/p_exact`; `results/rerun.json#/matched`

## C11

For the 4,389 theorems whose human proof has 10 or more tactics, the ratio is 1.4364 (1.2066 to 1.7202), with 339 and 236 proved.

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/table2_rango_vs_tactician/stratum_long10plus`

## C12

225 of Rango's 1,291 exclusive wins (17.4%) have human proofs of 1 or 2 tactics, against 87 of Tactician's 541 (16.1%); this comparison is descriptive.

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/table2_rango_vs_tactician/exclusive_win_short_share`

## C13

Against Proverbot (2,007 of 10,396), the ratio is 1.6567 (1.552 to 1.7769), and Rango proves more in all 12 projects.

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/table2_rango_vs_proverbot/ratio`; `results/extension/primary/extension-results.json#/table2_rango_vs_proverbot/sign_test`

## C14

On the two projects created after the model's training cutoff, Rango proves 352 and Tactician 331 of 1,171, a ratio of 1.0634 (0.9015 to 1.3046) and a difference of +1.79 points (-2.9 to 7.99; unclustered -0.6 to 4.18; exact file sign-flip p = 0.53). The set has 2 projects (bb5 with 24 files, pnvrocqlib with 21), so the lead over Tactician there is not resolved.

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/cutoff_rango_vs_tactician`; `results/amendment-1/a1/amendment-1-results.json#/part_b_inference/cutoff_rango_vs_tactician`; `results/amendment-1-validation.json#/recomputed/part_b/cutoff_rango_vs_tactician/p_exact`; `results/rerun.json#/matched`

## C15

Three smaller gaps the paper reports have paired intervals that contain 0: no lemma retrieval 150 against 145 of 500, +1.0 point (-1.21 to 3.19); BM-25 against TF-IDF 3,325 against 3,291, +0.33 (-0.3 to 0.96); Rango against Rango-PRE 3,325 against 3,259, +0.63 (-0.2 to 1.43).

- Label: clean rerun
- Evidence: `results/extension/primary/extension-results.json#/table4_rango_vs_no_lemmas/diff`; `results/extension/primary/extension-results.json#/table6_bm25_vs_tfidf/diff`; `results/extension/primary/extension-results.json#/table7_rango_vs_pre/diff`

## C16

Re-scoring the released outputs matches every count in the paper's Tables II to VIII exactly, including Rango 3,325 (32.0%), Tactician 2,575 (24.8%) and Proverbot 2,007 (19.3%) of 10,396 and the combined rows 3,866 and 3,724; the Fig. 5 bins match the bars within 1 point.

- Label: released-output replay
- Evidence: `results/baseline/run-20261209T023302/baseline.json#/tables`; `BASELINE_FIDELITY.md`

## C17

A second implementation of the first version, written by the same author from the protocol and the raw released files and importing none of the analysis code, passed 341 of 341 checks and rejected 15 of 15 planted corruptions; it used the same numpy generator and resampling streams, so matching bounds confirm the method, not independent draws.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/n_checks`; `results/extension-validation.json#/corruption_tests`

## C18

A clean rerun of the first version in a fresh environment reproduced all 592 extension values and 301 baseline values, counts exactly and interval bounds within 0.01.

- Label: clean rerun
- Evidence: `results/rerun.v1.json#/compared`; `results/rerun.v1.json#/tolerances`

## C19

A same-checkpoint rerun (Rango's checkpoint-54500 with only the query state toggled, 20 of the 61 discordant theorems, seeds 1 to 5 in both arms, 200 searches) is designed but has not run; no proof search ran on this machine.

- Label: unrun
- Evidence: `AMENDMENT-1.md`; `FEASIBILITY.md`

## C20

By project on the 500-theorem set, every-step and first-step-only prove: CompCert 86 and 62 of 278; FourColor 15 and 9 of 66; BuchBerger 7 and 8 of 46; MathClasses 8 and 4 of 29; Huffman 7 and 7 of 14; RegLang 0 and 1 of 14; Zfc 4 and 2 of 14; DBLib 6 and 4 of 11; PolTac 8 and 6 of 11; ExtLib 5 and 5 of 9; ZornsLemma 4 and 3 of 7; HoareTut 0 and 0 of 1.

- Label: released-output replay
- Evidence: `results/extension/primary/extension-results.json#/primary_every_step_vs_first_step/by_project`

## C21

By project on the full benchmark, Rango and Tactician prove: CompCert 1,977 and 1,427 of 6,091; FourColor 212 and 155 of 1,341; MathClasses 303 and 242 of 763; BuchBerger 180 and 150 of 658; RegLang 42 and 38 of 318; PolTac 216 and 216 of 259; Huffman 82 and 57 of 256; Zfc 75 and 78 of 207; ZornsLemma 51 and 36 of 175; ExtLib 105 and 102 of 165; DBLib 74 and 67 of 138; HoareTut 8 and 7 of 25.

- Label: released-output replay
- Evidence: `results/extension/primary/extension-results.json#/table2_rango_vs_tactician/by_project`

## C22

Of the 50 every-step-only wins, 11 are one-sentence proofs, against 1 of the 11 first-step-only wins: a one-step component of +2.0 points (95% interval 0.75 to 3.46; exact file sign-flip p = 0.0107), in proofs where the two configurations query with the same proof state. Part of the gap therefore sits where updating the query cannot act.

- Label: clean rerun
- Evidence: `results/amendment-1/a1/amendment-1-results.json#/part_a_generated_length/one_step_cell`; `results/amendment-1-validation.json#/recomputed/part_b/one_step_cell/p_exact`; `results/rerun.json#/matched`

## C23

The multi-step component is +5.8 points (39 against 10 wins; 95% interval 3.14 to 8.5; exact file sign-flip p = 1.5e-4); it still mixes updating with any checkpoint difference that shows only on longer proofs.

- Label: clean rerun
- Evidence: `results/amendment-1/a1/amendment-1-results.json#/part_a_generated_length/multi_step_cell`; `results/amendment-1-validation.json#/recomputed/part_b/multi_step_cell/p_exact`; `results/rerun.json#/matched`

## C24

The one-step share of the 7.8-point gap is 0.2564 (95% interval 0.1087 to 0.4286).

- Label: clean rerun
- Evidence: `results/amendment-1/a1/amendment-1-results.json#/part_a_generated_length/one_step_share_of_gap`; `results/rerun.json#/matched`

## C25

Of the 31 theorems every-step proves in one sentence, first-step-only also proves 20; of the 23 first-step-only proves in one sentence, every-step also proves 22; on the 100 theorems both prove, the mean proof length is 3.22 sentences for every-step and 4.15 for first-step-only.

- Label: clean rerun
- Evidence: `results/amendment-1/a1/amendment-1-results.json#/part_a_generated_length/cross_recovery`; `results/amendment-1/a1/amendment-1-results.json#/part_a_generated_length/both_proved`; `results/rerun.json#/matched`

## C26

A file-level sign-flip test, which keeps theorems from one file together, gives an exact two-sided p of 4.3e-6 for the primary, with 52 of the 216 files showing a nonzero net difference; treating each theorem as its own unit gives an interval of 4.8 to 10.8.

- Label: separately implemented local validation
- Evidence: `results/amendment-1-validation.json#/recomputed/part_b/primary/p_exact`; `results/amendment-1/a1/amendment-1-results.json#/part_b_inference/primary/file_sign_flip/nonzero_files`; `results/amendment-1/a1/amendment-1-results.json#/part_b_inference/primary/unclustered_ci95_pp`; `results/amendment-1/a1/amendment-1-results.json#/part_b_inference/primary/strata/files`

## C27

At the Bonferroni level for the first version's 22 intervals (99.77%), the primary is 3.07 to 12.76, the Table II ratio 1.1964 to 1.4086, the ratio without CompCert 1.0702 to 1.3149 and the post-cutoff difference -5.22 to 11.03; the only interval that excluded 0 at 95% and reaches 0 at this level is the 1-to-4-tactic stratum of the mechanism check.

- Label: clean rerun
- Evidence: `results/amendment-1/a1/amendment-1-results.json#/part_b_multiplicity/intervals`; `results/amendment-1/a1/amendment-1-results.json#/part_b_multiplicity/bonferroni_level`; `results/rerun.json#/matched`

## C28

A second implementation of the amendment, with its own random draws and exact sign-flip p values, passed 384 of 384 checks and rejected 21 of 21 planted corruptions; its own draws give 0.74 to 3.47 for the one-step component and 3.16 to 8.48 for the multi-step component.

- Label: separately implemented local validation
- Evidence: `results/amendment-1-validation.json#/n_checks`; `results/amendment-1-validation.json#/corruption_tests`; `results/amendment-1-validation.json#/recomputed/primary_endpoint`

## C29

A clean rerun of the amendment in a fresh environment reproduced 402 values with 0 differences, and 29 of 29 tests passed.

- Label: clean rerun
- Evidence: `results/rerun.json#/compared`; `results/rerun.json#/matched`

## C30

Counting proof steps by lines instead of sentences agrees on 105 of 261 found proofs and moves 68 of them between cells, because found proofs often put several sentences on one line; the sentence rule, fixed before the run, stays primary.

- Label: clean rerun
- Evidence: `results/amendment-1/a1/amendment-1-results.json#/step_count_diagnostic`; `results/amendment-1-validation.json#/recomputed/part_a_counts/step_count_diagnostic`; `results/rerun.json#/matched`

## Notes

- C1 to C16, C20 and C21 are computed from the released per-theorem outputs (github.com/rkthomps/coq-modeling, commit 0fd949a, MIT) with the authors' scoring rule. No proof search ran here. Counts are a released-output replay; the statistics around them come from the locally hash-sealed analysis, which matched in the first version's clean rerun (C18, `results/rerun.v1.json`).
- C22 to C30 come from run a1 under AMENDMENT-1.md (`results/freeze-amendment-1.json`), checked by a second implementation (C28) and a clean rerun with a new run id (C29, `results/rerun.json`, which also embeds the first version's rerun record).
- C3, C4, C8 and C22 to C25 rest on one fine-tuning run per configuration and one stochastic search per theorem per system. The 5 resampling streams are draws over fixed outcomes, not search or training seeds.
- C26 and the exact p values in C9, C10, C14, C22 and C23 are computed by convolution in the second implementation (`results/amendment-1-validation.json#/recomputed/part_b`); the amendment run's Monte Carlo values (200,000 flips) agree within the validator's tolerance.
- C6 replaces the first version's noise-floor claim ("3.9 times"), which is withdrawn; the two files are reported as two released configurations only.
- C5 replaces "recovers 9 of those 48" with the net count and the paired three-way counts.
- C16 cites `results/baseline/run-20261209T023302/`, the first version's clean-rerun baseline run; BASELINE_FIDELITY.md records it, and its 301 values are identical to `run-20261209T012532`.
- C19 status at 04:10 on 10 Dec: the Coq 8.18 opam switch has failed twice (a network outage, then a segmentation fault in the `./configure` step of coq-core 8.18.0), and the model archive download holds 175,691,112 of 7,159,808,737 bytes (FINDINGS.md, Unrun).
- The ratio 1.35 in C8 is 150 divided by 111, from the counts at the cited pointers.
- C20 and C21 were added at the site stage: the per-project counts the site's theorem sheet and project rows show. C21 matches the paper's Table II project rows.
