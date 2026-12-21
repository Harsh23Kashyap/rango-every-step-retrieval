# Data and licences

What this study reads, what it ships, and under which terms. Checked 2026-12-09.

## Inputs (read, not shipped)

| Input | Source | Licence | How it is used |
|---|---|---|---|
| Released per-theorem outputs, 28 JSON files (126 MB) | github.com/rkthomps/coq-modeling, commit 0fd949a57e0770cb1b2f84ae13f687c2fc0bbd9b, `results/` | MIT, "Copyright (c) 2025 Kyle Thompson" (LICENSE file read) | Re-scored for every count and statistic. Each file's sha256 is in `environment/inputs.sha256`; the scripts stop on any mismatch. Not copied into this repository. |
| The authors' scoring and table code, `scripts/replicate.py` | same repository and commit | MIT | Read to copy the scoring rule (proved when a proof is present and time is under 600 s) and the combined-tools rule. Reimplemented in `src/`; not copied. Not run (needs the coqpyt submodule). |
| CoqStoq benchmark definition | github.com/rkthomps/CoqStoq, commit 5058862aa599fbfd61b77a6634700d31297c4c9f | No licence file | Read only, for the record format and the project and theorem fields. Nothing copied. |
| Artifact archive (models and raw data, 7.16 GB) | Zenodo, doi 10.5281/zenodo.14853833 | Zenodo licence field "mit-license" | Needed only for the unrun same-checkpoint rerun (Part C). A download into the shared cache stopped at 98,795,300 of 7,159,808,737 bytes; nothing from it is used. |
| Paper PDF and LaTeX source | arxiv.org/abs/2412.14063 (v3) | arXiv non-exclusive distribution licence | Read in full. Not redistributed. |

## The benchmark projects

The released outputs embed proof text (human proofs and generated proofs) from the 12 CoqStoq projects, among them CompCert, FourColor and MathClasses. Those projects keep their own licences, which this study did not review one by one. For that reason nothing here carries proof text. The repository and the site carry only counts, theorem identifiers, project names, file paths, line numbers, proof lengths in tactics, times, and statistics derived from them.

## What this repository ships

- Our code, tests, validators, protocol, results and site source: MIT (LICENSE), copyright (c) 2026 Harsh Kashyap.
- `website/public/data.json` and `website/dist/data.json`: one record per theorem for the 500 Table IV theorems (our own identifier such as t057, project, file path, line, human proof length in tactics, whether each run and the two Table IV ablations proved it, and time and tactic count of each proof found), projected from the validated results; no proof text and no theorem statements.
- Results records under `results/`: counts and statistics only. Raw run receipts and one early log are kept out of the public copy because they name local paths.
- Third-party parts of the site (fonts, icons, one copied component): THIRD_PARTY_NOTICES.md, licence texts in `licenses/`.
