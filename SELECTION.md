# Paper selection

Professor: Yuriy Brun, Manning College of Information & Computer Sciences, University of Massachusetts Amherst. Candidates are papers from 2023 on that list him as an author, taken from his CV dated 21 October 2026 (https://people.cs.umass.edu/~brun/BrunCV.pdf). Checked 2026-12-09.

The study brief fixed the paper in advance: Rango (ICSE 2025), with QEDCartographer as the backup if Rango failed the feasibility gate. The other candidates are listed so the gate is applied to a real field, not to one paper.

Feasibility gate, applied to each candidate: authorship verified from the paper; open access; code or released outputs available with a license read from the LICENSE file or record; public data; the primary experiment fits a CPU-only Apple laptop with free tools; and the effect still shows at the scale the laptop allows.

Substance scores: scientific value (30), centrality to his work (25), headroom for one new result (20), scale invariance (15), application and fit (10). Total 100.

## 1. Rango: Adaptive Retrieval-Augmented Proving for Automated Software Verification (chosen)

- Venue and year: ICSE 2025, pages 347 to 359, ACM SIGSOFT Distinguished Paper Award. DOI 10.1109/ICSE55347.2025.00161.
- Authors: Kyle Thompson (UC San Diego), Nuno Saavedra (INESC-ID and IST, University of Lisbon), Pedro Carrott (Imperial College London), Kevin Fisher (UC San Diego), Alex Sanchez-Stern (UMass Amherst), Yuriy Brun (UMass Amherst, author 6 of 9), Joao F. Ferreira (INESC-ID and IST), Sorin Lerner (UC San Diego), Emily First (UC San Diego). Affiliations read from the arXiv v3 source author block.
- Open access: https://arxiv.org/abs/2412.14063 (v3, 28 Jan 2025).
- Code: https://github.com/rkthomps/coq-modeling, commit 0fd949a57e0770cb1b2f84ae13f687c2fc0bbd9b. LICENSE file read: MIT, "Copyright (c) 2025 Kyle Thompson".
- Released outputs: `results/` in that repo holds 28 JSON files with one record per theorem (theorem location, proof found or null, time in seconds) for Rango, Tactician, Proverbot9001, Graph2Tac, the human proofs, the post-cutoff projects and every ablation in Tables IV to VIII.
- Data: Zenodo record 10.5281/zenodo.14853833 (7.16 GB, license field "mit-license"). The benchmark definition lives in https://github.com/rkthomps/CoqStoq (commit 5058862aa599fbfd61b77a6634700d31297c4c9f), which has no LICENSE file; it stays in private/ and nothing from it is copied into public files.
- Gate: PASS. Re-scoring the released outputs is pure JSON work that runs in seconds on a CPU with Python. A preview count with the paper's rule (proof present and time under 600 s) gives 3,325 of 10,396 for Rango, 2,575 for Tactician and 2,007 for Proverbot, the Table II totals. The effect (Rango ahead of Tactician by about 29%) is measured on the paper's full benchmark, so there is no scale loss. A native rerun of a few theorems would need Coq 8.18 through opam and the 1.3B model on MPS; it is optional and is not needed for the headline reproduction.
- Scores: scientific value 26, centrality 22, headroom 17, scale invariance 15, application and fit 9. Total 89.
- Headroom: Table II reports pooled counts over 12 projects of very different size (CompCert alone has 6,091 of 10,396 theorems, 58.6%). The paper reports no per-project paired test, no interval and no clustering by project, so a within-project reanalysis of the released per-theorem outputs is new.

## 2. QEDCartographer: Automating Formal Verification Using Reward-Free Reinforcement Learning (backup)

- Venue and year: ICSE 2025, pages 307 to 320. DOI 10.1109/ICSE55347.2025.00033.
- Authors: Alex Sanchez-Stern, Abhishek Varghese, Zhanna Kaufman, Dylan Zhang, Talia Ringer, Yuriy Brun (author 6 of 6). Author list from arXiv 2408.09237 metadata and the CV; affiliations not read from the paper, because the arXiv PDF request returned an error page during this check.
- Open access: https://arxiv.org/abs/2408.09237.
- Code: the CV lists the "Artifact Available" badge. The repository location and license were not confirmed in this stage. The tool builds on Proverbot9001 (https://github.com/UCSD-PL/proverbot9001, LICENSE read: GPL-3.0).
- Gate: NOT CHECKED IN FULL. Artifact link and license unverified; a rerun needs a Coq toolchain plus the trained reward model.
- Scores: scientific value 24, centrality 25, headroom 14, scale invariance 9, application and fit 7. Total 79.

## 3. Cobblestone: A Divide-and-Conquer Approach for Automating Formal Verification

- Venue and year: ICSE 2026, pages 704 to 716. DOI 10.1145/3744916.3773178.
- Authors: Saketh Ram Kasibatla (UC San Diego), Arpan Agarwal (University of Illinois Urbana-Champaign), Yuriy Brun (author 3 of 6), Sorin Lerner (Cornell University), Talia Ringer (University of Illinois Urbana-Champaign), Emily First. Read from arXiv 2410.19940 v4; text extraction did not recover the affiliation blocks for Brun and First.
- Open access: https://arxiv.org/abs/2410.19940.
- Artifact: replication package at https://doi.org/10.5281/zenodo.17603489 (cited in the paper). Its license was not read: the Zenodo API answered HTTP 403 ("unusual traffic") during this check.
- Gate: FAIL for a rerun. The method calls GPT-4 and two other LLMs; GPT-4 is a paid API. Re-scoring released outputs may be possible but is unverified.
- Scores: scientific value 24, centrality 20, headroom 14, scale invariance 8, application and fit 7. Total 73.

## 4. ProofCoop: Collaborative Automated Formal Verification

- Venue and year: ICSE 2026, pages 1327 to 1340. DOI 10.1145/3744916.3787783.
- Authors: Zhanna Kaufman, Emily First, Alex Sanchez-Stern, Kyle Thompson, Sorin Lerner, Yuriy Brun (author 6 of 6), from the CV. No arXiv version is listed in the CV; affiliations not verified from the paper.
- Artifact: the CV lists "Artifact Available, Artifact Reusable"; location and license not found in this stage.
- Gate: NOT CHECKED. No open-access copy located.
- Scores: scientific value 22, centrality 22, headroom 12, scale invariance 8, application and fit 7. Total 71.

## 5. Passport: Improving Automated Formal Verification Using Identifiers

- Venue and year: ACM TOPLAS 45(2), June 2023; presented at PLDI 2023. DOI 10.1145/3593374.
- Authors: Alex Sanchez-Stern (UMass Amherst), Emily First (UMass Amherst), Timothy Zhou (UIUC), Zhanna Kaufman (UMass Amherst), Yuriy Brun (UMass Amherst, author 5 of 6), Talia Ringer (UIUC). Read from arXiv 2204.10370 v2.
- Code: https://github.com/LASER-UMASS/Passport. LICENSE read: GNU LGPL 2.1.
- Gate: FAIL on compute fit. The pipeline trains models over CoqGym, which needs an older Coq toolchain built from source; the evaluation is a full proof-search run.
- Scores: scientific value 20, centrality 20, headroom 10, scale invariance 6, application and fit 6. Total 62.

## 6. Baldur: Whole-Proof Generation and Repair with Large Language Models

- Venue and year: ESEC/FSE 2023, pages 1229 to 1241, ACM SIGSOFT Distinguished Paper Award. DOI 10.1145/3611643.3616243.
- Authors: Emily First (UMass Amherst), Markus N. Rabe (Google), Talia Ringer (UIUC), Yuriy Brun (UMass Amherst, author 4 of 4). Read from arXiv 2303.04910 v2.
- Code and data: the paper uses Google's Minerva 8B and 62B models. No code or output release is linked in the arXiv text.
- Gate: FAIL. The models are not public and no released outputs were found.
- Scores: scientific value 25, centrality 22, headroom 8, scale invariance 3, application and fit 7. Total 65.

## 7. Automated Program Repair, What Is It Good For? Not Absolutely Nothing!

- Venue and year: ICSE 2024, pages 1017 to 1029. DOI 10.1145/3597503.3639095.
- Authors: Hadeel Eladawy, Claire Le Goues, Yuriy Brun (author 3 of 3), from the CV; affiliations not verified from the paper.
- Artifact: the CV lists "Artifact Available, Artifact Reusable"; not located in this stage.
- Gate: NOT CHECKED. A human-subject study of developers; the reusable part would be the released study data, not a rerun.
- Scores: scientific value 18, centrality 15, headroom 10, scale invariance 10, application and fit 5. Total 58.

## 8. Beyond Prediction: Managing the Repercussions of Machine Learning Applications

- Venue and year: NeurIPS 2025, pages 11801 to 11835. DOI 10.52202/085713-0356.
- Authors: Aline Weber, Blossom Metevier, Yuriy Brun (author 3 of 5), Philip S. Thomas, Bruno Castro da Silva, from the CV; affiliations not verified from the paper.
- Artifact: not checked.
- Gate: NOT CHECKED. Outside the formal-verification line that the study brief targets.
- Scores: scientific value 20, centrality 12, headroom 10, scale invariance 8, application and fit 3. Total 53.

## Chosen paper

Chosen: Rango (candidate 1). It passes every gate item, it is the highest score (89 of 100), and it was fixed in advance by the study brief. The released per-theorem outputs make an exact re-scoring of Table II and Table IV possible on a CPU in seconds, and the per-project structure of the benchmark leaves room for one result the paper does not report: a within-project comparison with a project-clustered 95% interval. The backup, QEDCartographer, was not needed.
