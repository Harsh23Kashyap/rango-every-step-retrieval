# Exposure ledger

What has been looked at before the protocol seal, so a reader can judge whether the sealed analysis was shaped by the data it tests.

| When (2026-12-09) | Data | What was computed or seen | Touches the evaluation cohort's primary endpoint? |
|---|---|---|---|
| stage 1 to 3 | rango.json, tactician.json, proverbot.json (10,396 theorems) | marginal totals 3,325, 2,575, 2,007 and the two combined rows 3,866 and 3,724; all are printed in Table II of the paper | no |
| stage 1 to 3 | ablation files no-lemmas, no-proofs, no-retrieval (500 theorems) | totals 145, 102, 93; printed in Table IV | no |
| stage 1 to 3 | cutoff files (1,171 theorems) | totals 352, 331, 217; printed in Table III | no |
| stage 1 to 3 | ratios derived from published marginals | pooled Rango/Tactician 1.291, 1.174 without CompCert, 1.063 on the cutoff set; each is arithmetic on published per-project counts | no |
| stage 4, 01:10 | rango-abl-first-step.json | only the hardware string and the theorem keys: 500 unique keys, the same set as the Table IV ablation files. Proofs, times and success counts were not read. | no |
| stage 4, 01:12 | rango-abl-intersect-final.json and the Table V set | theorem keys only: 500 keys, 62 shared with the Table IV set | no |

Rule from here to the seal: the first-step file is opened only by the sealed extension runner. The baseline script reads it for nothing but its key set. Paired per-theorem quantities on the 500-theorem Table IV set (the evaluation cohort) are not computed before the seal.

Baseline stage entries:

| When (2026-12-09) | Data | What was computed or seen | Touches the evaluation cohort's primary endpoint? |
|---|---|---|---|
| stage 4, 01:20 | baseline run on all released files | published marginal counts of Tables II to VIII and exact Fig. 5 bins, all matching the paper | no |
| stage 4, 01:20 | development slice, 438 theorems of the Table V set outside the Table IV set | paired counts for Rango against a second Rango run and the three Table V ablations; file-cluster intervals | no (disjoint from the evaluation cohort) |
| stage 4, 01:23 | Table IV key set with human proof lengths | 216 files; 143 theorems with 1 to 4 human tactics, 357 with 5 or more, 222 with 10 or more, 58 with 1 or 2. No system outcome read | no |
