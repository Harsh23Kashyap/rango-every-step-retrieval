# Substance

## What an expert learns

On the paper's 500-theorem ablation set, Rango's released every-step configuration proves 150 theorems against 111 for a released but unreported configuration that queries its proof retriever only with the initial proof state (+7.8 points, 95% file-cluster interval 4.73 to 11.0), yet 0.2564 of that gap (95% interval 0.1087 to 0.4286) sits in one-sentence proofs, where both configurations query with the same proof state, so the released runs cannot credit the whole gap to updating retrieval at every step.

## Strongest objection

The one-step cell is fixed by the length of the winning proof, not by a search trace. Within 600 s, a configuration that spends time on long rollouts draws fewer first-sentence samples, so a one-step win can still depend on how the rest of the search behaves, and the one-step component is not a pure measure of the checkpoint. The other side of the confound stays open too: the two configurations are separate fine-tuning runs (checkpoint-54500 and checkpoint-56000), each searched once per theorem, so nothing released says how far two runs of one configuration differ. Only the same-checkpoint rerun with paired seeds (AMENDMENT-1.md, Part C) separates the two readings, and it has not run: the Coq 8.18 build has failed twice and the 7.16 GB model archive is still downloading.

## Auditor verdict

Accept, 16 Dec 2026 (fix round 1 re-check), as a released-output audit. The sentence above traces to validated, rerun records (amendment-1-validation passed, rerun matched) and to the page, and its counts (150, 111, paired 100, 50, 11 and 339; 11 and 1 one-sentence wins) recount exactly from the raw released files without the package's code. The 7.8-point gap and the 0.2564 one-step share are stated as a difference between two separately fine-tuned configurations, each searched once, with the objection above beside them. Not thin. The ten-paper novelty search is now done (NOVELTY.md, 0 of 50 citing full texts mention the released run). One depth item stays open and is stated: the same-checkpoint repeated-seed run (Part C) is unrun, so there are no more search seeds than the paper. Earlier verdicts are kept in `private/v1-docs/SUBSTANCE.md` and `private/v1-docs/fix2-before/SUBSTANCE.md`.
