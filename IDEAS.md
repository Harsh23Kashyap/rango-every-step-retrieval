# Ideas

> **Historical study plan.** This document records the original question and planned interpretations. Read [FINDINGS.md](FINDINGS.md) and [AMENDMENT-1.md](AMENDMENT-1.md) for the current conclusions. The 150-versus-111 result compares separately fine-tuned checkpoints; its interval does not isolate the effect of updating retrieval. The proposed “noise floor” interpretation of two released files was withdrawn because the second configuration could not be established. No same-checkpoint proof-search experiment has been completed. The original plan is retained below for provenance.

## Candidates

1. Per-step retrieval against first-step-only retrieval. Paired, file-clustered comparison of Rango with the released but unreported `first-step` run on the 500 Table IV theorems, with a length stratum to test the mechanism. Cost: minutes, released outputs only.
2. Within-project reanalysis of Table II. Per-project paired McNemar tests of Rango against Tactician and Proverbot, file-cluster bootstrap intervals for the success ratio, leave-one-project-out ratios, a sign test across the 12 projects, the ratio on theorems whose human proof has 10 or more tactics, and the share of each tool's exclusive wins that are 1 to 2 tactic proofs. Cost: minutes.
3. Run-to-run noise floor. Compare the two released runs labelled as CoqStoq-split Rango on the Table V set and set the paper's small gaps (lemmas 150 against 145, TF-IDF 3,291 against 3,325, PRE 3,259) against the disagreement between runs. Cost: minutes; caveat: the configuration identity of the second run is inferred from its file name.
4. Native rerun of about 20 theorems with Coq 8.18 through opam and the released 1.3B checkpoint on the MPS GPU, to check that released proofs re-verify and that a local search finds proofs at a similar rate. Cost: several hours of setup, plus model download; no opam or Coq on this laptop now.
5. Post-cutoff margin test. Paired test and interval for Rango against Tactician on the 1,171 cutoff theorems (352 against 331), to ask whether the contamination-free margin is distinguishable from zero. Cost: minutes.
6. Time-to-proof curves with intervals. Bootstrap bands for Fig. 4 style curves to see whether the no-lemmas curve is separable from Rango at any budget. Cost: minutes.

## Novelty check

About 10 minutes of searching, five closest works:

- Rango itself (https://arxiv.org/abs/2412.14063): ablates what is retrieved, not when; reports no intervals.
- LeanDojo / ReProver (https://arxiv.org/abs/2306.15626): per-step premise retrieval in Lean, ablated only against no retrieval.
- RocqStar (https://arxiv.org/abs/2505.22846): statement-level proof selection once per theorem in Rocq, three-run standard deviations, no per-step comparison.
- Cobblestone (https://arxiv.org/abs/2410.19940): subgoal decomposition, no retrieval-timing ablation.
- Miller, Adding Error Bars to Evals (https://arxiv.org/abs/2411.00640) and Suda, Vampire Getting Noisy (https://doi.org/10.1007/978-3-031-10769-6_38): the statistical practice we apply, not applied to Rango.

None reports the first-step-only Rango run or paired, clustered intervals for Rango's comparisons. The released first-step file is public, so the authors could have run this analysis; it is new as a reported result, not as data.

## Chosen hypothesis

Candidate 1 is the primary study; candidates 2, 3 and 5 are secondary measures in the same sealed run. Candidate 4 is unrun.

Mechanism: Rango's proof retriever scores the proof bank against the current proof state. When the proof advances, the goals change, so per-step retrieval can bring in proofs that match the later goals. A first-step-only retriever keeps the proofs that matched the initial goal for the whole search. The mechanism therefore predicts:

- H1 (per-step updating helps): every-step Rango proves more of the 500 theorems than first-step-only, with the paired file-clustered 95% interval for the difference above zero.
- H1 mechanism check: the gain is larger on theorems whose human proof has 5 or more tactics (357 of 500) than on those with 1 to 4 (143 of 500), because short proofs give the goal little room to drift.
- H0 tie (retrieving once explains the gain): the interval lies inside the equivalence margin set in PROTOCOL.md; then the evidence for "at every step" in particular is no stronger than for retrieval at the start.
- Reverse: first-step-only proves more, with the interval below zero.

These outcomes are distinguishable at 500 theorems for differences of about 4 points or more (development slice projection, BASELINE_FIDELITY.md); smaller differences come out inconclusive, and the protocol says so in advance.
