# Sources

All sources were fetched on 2026-12-09 from public URLs. Shared downloads sit in the laptop's shared cache, outside this package.

## Paper

- Kyle Thompson, Nuno Saavedra, Pedro Carrott, Kevin Fisher, Alex Sanchez-Stern, Yuriy Brun, Joao F. Ferreira, Sorin Lerner, Emily First. "Rango: Adaptive Retrieval-Augmented Proving for Automated Software Verification." ICSE 2025, pages 347 to 359. DOI 10.1109/ICSE55347.2025.00161.
  - PDF: https://arxiv.org/pdf/2412.14063 (v3, submitted 28 Jan 2025), 13 pages, sha256 35de83a737f3caefbd5af8337993bd6b2340138e0f926a6b713437ae22d3e724. License: arXiv non-exclusive distribution license (read only, not redistributed). Used for: the full reading, every table and figure, the scoring rule and the reported numbers.
  - LaTeX source: https://arxiv.org/e-print/2412.14063, sha256 e0d80edc54321611e38e6202c2dd20502c7bb967b28f2b5d09ee097ccb64e05e. Used for: exact table values, author affiliations and the figure PDFs, which were rendered to images and inspected.

## Code and released outputs

- rkthomps/coq-modeling: https://github.com/rkthomps/coq-modeling, commit 0fd949a57e0770cb1b2f84ae13f687c2fc0bbd9b (23 Feb 2026), shallow clone. License: MIT (LICENSE file, "Copyright (c) 2025 Kyle Thompson"). Used for: `scripts/replicate.py` (the authors' scoring and table code), `ARTIFACT.md`, `MAP.md`, the proof retriever, BM-25 and rollout searcher sources, and the 28 released result files in `results/` (126 MB), which are the inputs for re-scoring.
- rkthomps/CoqStoq: https://github.com/rkthomps/CoqStoq, commit 5058862aa599fbfd61b77a6634700d31297c4c9f (27 Apr 2026). The coq-modeling repo pins the submodule at 523826026c99332127e3380b1e310a08fb922e74. No LICENSE file. Used for: reading the `Result` and `EvalResults` record format (`coqstoq/check.py`) and the theorem and project fields (`coqstoq/eval_thms.py`). Read only; nothing is copied into public files.
- Artifact archive: Zenodo record 10.5281/zenodo.14853833, "Artifact for Rango", 7.16 GB, license field "mit-license". Metadata read through the Zenodo API; the archive was not downloaded, because the released results in the repo are enough for re-scoring.

## Professor pages

- Homepage: https://people.cs.umass.edu/~brun/. Used for: title, department and news.
- CICS directory: https://www.cics.umass.edu/about/directory/yuriy-brun. Used for: title and email.
- CV: https://people.cs.umass.edu/~brun/BrunCV.pdf (dated 21 Oct 2026). Used for: the candidate list, venues, pages, DOIs and artifact badges.

## Other candidate papers (for SELECTION.md)

- QEDCartographer: https://arxiv.org/abs/2408.09237 (metadata only; the PDF request failed during the check).
- Cobblestone: https://arxiv.org/abs/2410.19940 (v4 PDF, sha256 3b72368656cfbd36aa3b80d79c299e423c15a01624242a95bb8feee2bec4eb2b); replication package DOI 10.5281/zenodo.17603489 (license not read, Zenodo returned HTTP 403).
- Passport: https://arxiv.org/abs/2204.10370 (v2 PDF, sha256 1fa352ff3ed1e7d611f0b1a038ca4786b3d8ed0cd3d0decea887ca711b0cbb71); code https://github.com/LASER-UMASS/Passport, LGPL 2.1.
- Baldur: https://arxiv.org/abs/2303.04910 (v2 PDF, sha256 c11a1101763796126666d529bf4cad55353230915e7a0f6bcd47c89524090d73).
- Proverbot9001: https://github.com/UCSD-PL/proverbot9001, LICENSE read: GPL-3.0. Used only for the QEDCartographer license note.

## Novelty search (16 Dec 2026, NOVELTY.md)

- Citing works of arXiv 2412.14063: Semantic Scholar Graph API citations endpoint (65 records) and OpenAlex `cites:W4411552191` (63 records), both fetched 16 Dec 2026 without an account. Used for: the list of 73 distinct citing works.
- Full texts: arXiv HTML pages (https://arxiv.org/html/<id>) of the 53 citing works with an arXiv id, fetched 16 Dec 2026; 50 rendered as full text. License: each paper's arXiv license; read only, not redistributed. Used for: the term screen described in NOVELTY.md.
- The ten closest works and the further ones are linked in NOVELTY.md. ProofFusion (doi 10.1145/3797139): abstract from the Semantic Scholar record only; the ACM full-text request returned a bot-check page.
