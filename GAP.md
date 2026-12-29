# Gap

> **Historical study plan.** This document records the original question and planned interpretations. Read [FINDINGS.md](FINDINGS.md) and [AMENDMENT-1.md](AMENDMENT-1.md) for the current conclusions. The 150-versus-111 result compares separately fine-tuned checkpoints; its interval does not isolate the effect of updating retrieval. The proposed “noise floor” interpretation of two released files was withdrawn because the second configuration could not be established. No same-checkpoint proof-search experiment has been completed. The original plan is retained below for provenance.

## Demonstrated

- Rango, a Coq proof synthesizer, retrieves similar proofs (BM-25 over proof-state identifiers) and lemmas (TF-IDF) from the current project at each proof step and feeds them to a fine-tuned DeepSeek-Coder 1.3B model inside a rollout search with a 10 minute timeout.
- On the CoqStoq benchmark (12 projects, 10,396 theorems) it proves 3,325 (32.0%), against 2,575 (24.8%) for Tactician and 2,007 (19.3%) for Proverbot (Table II). On two projects created after the model's training cutoff it proves 352 of 1,171 (30.1%) against Tactician's 331 (28.3%) (Table III).
- On a 500-theorem ablation set, removing proof retrieval drops the count from 150 to 102 and removing all retrieval drops it to 93; removing lemma retrieval drops it to 145 (Table IV).
- Assumptions: one run per theorem per system, Coq 8.18, a GPU for Rango and a CPU for Tactician and Proverbot, pooled counts with no interval and no paired test.
- Baseline in this package: every count in Tables II to VIII matches exactly from the released per-theorem outputs (BASELINE_FIDELITY.md).

## Reproducible here

- Exactly, by released-output replay: every count in Tables II to VIII and the Fig. 5 bins, from 28 released JSON files of 1 to 18 MB each (done).
- Paired, per-theorem and per-file analysis of any two released runs on the same theorems: the released files keep project, file, line, proof and time for each theorem.
- Not here in this stage: running Rango's search. It needs Coq 8.18 with the 12 compiled projects through opam, the 1.3B checkpoint and a GPU-scale budget; the authors note a full evaluation takes "weeks to months" without a cluster. A native rerun of about 20 theorems is listed as unrun.

## Weakness

- The paper's central idea is retrieval "at every step of the proof" (abstract; Section III). The ablations in Table IV remove retrieval entirely or remove one retrieved source; none of them keeps retrieval while turning off the per-step updating. The repository contains a released run, `rango-abl-first-step.json`, of a model trained and run with proof retrieval that always queries with the initial proof state (`first_step_only=True`, `scripts/run_thm.py`, model id `first-step`), on the same 500 theorems as Table IV. The paper does not report it.
- No reported comparison carries an interval or a paired test. The development slice shows why that matters: two released runs labelled as the same Rango configuration disagree on 32 of 438 theorems (7.3%) and differ by 1.4 points.
- Clustering: CompCert holds 6,091 of 10,396 benchmark theorems (58.6%), and theorems in one file share definitions and retrieved proofs. Pooled ratios weight one project heavily, and a theorem-level interval would be too narrow.

## Prior work

- The paper itself: Table IV and Table V ablate what is retrieved (no lemmas, no proofs, no retrieval); Table VI compares retrievers; Table VIII compares searchers. None isolates per-step updating.
- LeanDojo / ReProver (Yang et al., NeurIPS 2023, https://arxiv.org/abs/2306.15626) retrieves premises from the current proof state at each step and ablates retrieval against no retrieval; it does not test fixed first-step retrieval.
- RocqStar (Kozyrev et al., https://arxiv.org/abs/2505.22846) selects proofs by theorem statement once per theorem and reports standard deviations over three runs; it does not compare against per-step retrieval.
- Cobblestone (Kasibatla et al., ICSE 2026, https://arxiv.org/abs/2410.19940), from an overlapping author group, decomposes proofs into subgoals; it does not test retrieval timing.
- On statistics: Miller, "Adding Error Bars to Evals" (https://arxiv.org/abs/2411.00640), argues for paired and clustered standard errors in model evaluation; Suda, "Vampire Getting Noisy" (IJCAR 2022, https://doi.org/10.1007/978-3-031-10769-6_38), shows run-to-run variation in prover evaluations. Neither touches Rango or Coq LLM provers.
- In 10 minutes of searching (queries on Rango follow-ups, per-step retrieval ablations, and variance in theorem-prover evaluation) we found no paper that reports the first-step-only Rango run or gives paired, clustered intervals for Rango's ablations.

## Outcomes

- Useful: a paired, file-clustered 95% interval for every-step minus first-step-only retrieval on the 500 Table IV theorems. Either it excludes zero (the per-step claim has direct support) or it lies inside the equivalence margin (retrieving once from the initial state explains the gain).
- Also useful: per-project paired tests, leave-one-project-out ratios and length strata for the Table II comparison with Tactician, and the run-to-run disagreement figure as a noise floor for the paper's small ablation gaps.
- Tie: interval inside plus or minus the margin fixed in PROTOCOL.md.
- Failure: an interval wider than the margin on both sides of zero (inconclusive), or any input hash mismatch or key mismatch, which stops the run.
