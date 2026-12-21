# Novelty search: the ten closest works

Run on 16 Dec 2026, after the hypothesis was chosen and sealed. IDEAS.md keeps its first novelty check (five works, 9 Dec) as written. This search tests one claim made in REVIEW.md and FINDINGS.md: that no published work reports Rango's released first-step-only run, a same-system contrast of when the proof retriever is queried, the one-sentence decomposition of that gap, or file-clustered intervals for Rango's comparisons. It came after the choice, so it could not have shaped it.

## How the search was done

- Citing works, two indexes, both fetched on 16 Dec 2026 without an account: the Semantic Scholar citations endpoint for arXiv 2412.14063 (65 records) and OpenAlex `cites:W4411552191` (63 records, 10 not in the Semantic Scholar list; one of the 10 repeats a Semantic Scholar paper under a LaTeX title and one is a proceedings volume). That gives 73 distinct citing works.
- Full text: arXiv HTML for the 53 citing works with an arXiv id; 50 rendered as full text. Each was searched for the released run (`rango-abl`, "first-step-only"), for a query held at the first or initial proof state, for retrieval timing ("when to retrieve", "re-retrieve", "retrieve at each step"), for a rerun or replication of Rango, and for clustered bootstrap intervals. The 20 citing works without an arXiv id were screened by title and abstract.
- Works that do not cite Rango but sit next to the question were found by topic: per-step premise retrieval in Lean, context ablations, and interval methods for model evaluations.

Result of the full-text screen: 0 of 50 mention the released first-step-only run. The hits for the other terms were read in context; the ones that bear on the question are in the list below.

## The ten closest works

1. Thompson et al., Rango, ICSE 2025 ([arXiv 2412.14063](https://arxiv.org/abs/2412.14063)). The ablations remove proof or lemma retrieval (Tables IV and V), swap the retriever (Table VI) and change the search (Table VIII). The run whose proof retriever keeps the first proof state is in the released `results/` folder but in no table or figure. Read in full at the reading stage (READ_COVERAGE.json).
2. PROMISE ([arXiv 2604.05399](https://arxiv.org/abs/2604.05399)). Contrasts "single-shot" with "iterative mining" retrieval by comparing two different systems (Selene against Rango) on seL4 in Isabelle. No same-system toggle of retrieval timing and no intervals.
3. ReCent-Prover ([arXiv 2604.19558](https://arxiv.org/abs/2604.19558)). Changes what the retrieval query is, a model-written proof plan instead of subgoal similarity with BM25, inside its own agent on 200 sampled CoqStoq theorems (Table 2: 128 against 118 proved without reflection) and reports p values per configuration. It does not vary when the query is updated, and its tests do not cluster by project or file.
4. ProofFusion, Proc. ACM Softw. Eng. 2026 ([doi 10.1145/3797139](https://doi.org/10.1145/3797139)). Adds a "capability-adaptive retrieval mechanism that dynamically determines when retrieval should be applied" to four other neural provers, on 10,782 theorems from 26 Coq projects. Abstract only: the ACM full text returned a bot-check page, so whether it reports a fixed-query arm is not checked here.
5. RocqStar ([arXiv 2505.22846](https://arxiv.org/abs/2505.22846)). Ranks earlier theorems with a statement embedding trained to predict proof similarity, and argues that Rango's assumption that textually similar statements have related proofs "oversimplifies". It compares retrieval engines, not when the retriever is queried.
6. LeanDojo and ReProver ([arXiv 2306.15626](https://arxiv.org/abs/2306.15626)). Dense premise retrieval with the current proof state as the query at every step in Lean, compared with generation without retrieval (51.2% against 47.6%). No arm keeps the query fixed.
7. LeanContext ([arXiv 2611.08277](https://arxiv.org/abs/2611.08277)). Crossed training and inference views that hold "checkpoints, EC, and inference budgets constant" while the supplied context changes. This is the design that would separate the checkpoint from the query state in this study; it is Lean whole-proof generation, not Rango.
8. A pilot study of open-weight models on CoqStoq ([arXiv 2608.05420](https://arxiv.org/abs/2608.05420)). 100 CoqStoq theorems, a project-clustered bootstrap of 10,000 resamples beside Wilson intervals, and a breakdown by reference-proof length. It evaluates chat models with one attempt each and does not analyse Rango's released runs.
9. ProofCoder ([arXiv 2611.14106](https://arxiv.org/abs/2611.14106)) and AutoRocq ([arXiv 2511.17330](https://arxiv.org/abs/2511.17330)). Agentic Rocq provers; ProofCoder lets the model decide "when to gather additional information" instead of a fixed loop such as Rango's. Both use Rango as a baseline and neither ablates it.
10. Miller, Adding Error Bars to Evals ([arXiv 2411.00640](https://arxiv.org/abs/2411.00640)). Clustered standard errors and paired analysis for comparing two models on one benchmark: the practice this study applies, not applied to Rango.

Also checked, further from the question: Bowyer et al., small-benchmark intervals ([arXiv 2503.01747](https://arxiv.org/abs/2503.01747)); miniCTX, context components in Lean ([arXiv 2408.03350](https://arxiv.org/abs/2408.03350)); Cobblestone ([arXiv 2410.19940](https://arxiv.org/abs/2410.19940)); Quarry ([arXiv 2606.17981](https://arxiv.org/abs/2606.17981)); Adapt, which compares with Rango on 1,171 CoqStoq theorems ([arXiv 2510.25103](https://arxiv.org/abs/2510.25103)); RAIN ([arXiv 2610.30759](https://arxiv.org/abs/2610.30759)); CoqPilot ([arXiv 2410.19605](https://arxiv.org/abs/2410.19605)); and a reproducibility survey of LLM-for-SE papers that lists Rango among the papers it surveys ([arXiv 2512.00651](https://arxiv.org/abs/2512.00651)).

## What this changes

- Of 73 citing works and the ten closest works, none reports the first-step-only run, a same-system contrast of retrieval timing in Coq, the one-sentence decomposition (0.2564 of the 7.8-point gap) or file-clustered intervals for Rango's comparisons. "New as a reported result" now rests on this search, not on five works.
- The nearest work on retrieval timing (ProofFusion, item 4) was read at abstract level only. Work that neither index listed on 16 Dec is not covered.
- LeanContext (item 7) shows a crossed design that holds the checkpoint fixed. It supports the unrun same-checkpoint rerun (Part C of AMENDMENT-1.md) as the experiment that would turn the 7.8-point difference between two released configurations into a measured effect of the query state.

The raw index responses, the 53 fetched pages and the screening script are kept with the package's private notes.
