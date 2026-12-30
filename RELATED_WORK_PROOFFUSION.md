# Related work update: ProofFusion

This update follows the abstract-only entry in the historical novelty search. The full author-hosted paper is now available and changes how broadly the comparison should be framed.

Zhang, Dong, Zhou, Xiao and Liu, [ProofFusion: Improving Neural Theorem Proving via Adaptive Retrieval-Augmented Reasoning](https://doi.org/10.1145/3797139), ACM FSE 2026. [Author-hosted full text](https://manqing-zhang.github.io/publications/fse26.pdf).

## What the paper tests

Sections 3.2 and 4.5 describe a classifier applied at the beginning of a theorem search. It chooses whether retrieval is disabled throughout that search or used at every proof step. The paper compares the adaptive module with its removal across four provers. Its Table 4 compares classifier choices. The decision to enable retrieval and the decision to refresh the query are different interventions.

## What this means for the Rango comparison

The released Rango every-step and first-step-only outputs compare two separately fine-tuned configurations. They do not isolate the effect of refreshing the query. ProofFusion provides a related example of deciding when to use retrieval, but its adaptive-module ablation is not a fixed-initial-query versus refreshed-query comparison on the same Rango checkpoint.

The historical statement that ProofFusion was screened at abstract level is superseded by this full-text check. The broader literature search remains bounded by its original indexes and dates. No priority claim is made. A paired same-checkpoint experiment is still needed to estimate the effect of query refresh alone. It has not been run in this project.

The saved Rango scores and uncertainty intervals remain unchanged. See [FINDINGS.md](FINDINGS.md) and [AMENDMENT-1.md](AMENDMENT-1.md) for the released-output comparison and proposed experiment.
