# Feasibility

Checked 2026-12-09 on an Apple M4 Pro (14 cores, 48 GB), macOS 26.7.3, 37 GB free disk.

## Tools and versions

| Tool | Version | How installed |
|---|---|---|
| uv | 0.11.31 | Homebrew, already present |
| CPython (analysis venv) | 3.12.13 | fetched by uv |
| numpy, pandas, scipy, pytest | 2.2.6, 2.2.3, 1.15.3, 8.3.5 | `uv lock` then `uv sync` in `environment/`; 12 packages in `environment/uv.lock` (sha256 210dac3d...8cb5) |
| opam, Coq 8.18 | not installed | needed only for the native rerun, which is unrun |
| ollama | present | not used; the Rango checkpoint is a fine-tuned DeepSeek-Coder 1.3B, not an ollama model |

Install commands actually run:

```
cd environment && uv lock && uv sync
```

## Pinned inputs

- Code and outputs: github.com/rkthomps/coq-modeling at commit 0fd949a57e0770cb1b2f84ae13f687c2fc0bbd9b (MIT), shallow clone in the shared cache under `src/coq-modeling`. The 28 released result files, 1 to 18 MB each, are pinned by sha256 in `environment/inputs.sha256` and checked by both scripts before they read anything.
- CoqStoq (github.com/rkthomps/CoqStoq at 5058862, no license file): read for the record format only and never copied into the package.
- The Zenodo archive 10.5281/zenodo.14853833 (7.16 GB) is not downloaded; the replay does not need it.

## Preflight results

- Released-output replay: all Table II to VIII counts match exactly (BASELINE_FIDELITY.md). Runtime was not timed.
- Tests: 14 of 14 pass, including an end-to-end runner pass on synthetic files (`environment/.venv/bin/python -m pytest -q tests`), with RuntimeWarning turned into an error.
- NumPy BLAS matrix products on this machine raise floating-point warnings even on exact small integers; the bootstrap uses integer arithmetic instead (checked identical to the float result on the development slice).
- The authors' `scripts/replicate.py` cannot import here: it needs the `coqpyt` submodule (empty in the clone), `hypothesis`, `ipdb`, GitPython and `edist`.

## Cost estimate for the sealed run

Bootstrap of 5 seeds by 10,000 file-level resamples for 8 comparisons, largest 10,396 theorems in 446 files. Expected under 5 minutes of CPU, no GPU, no network.

## Unrun, with exact commands

- Authors' replay script: `git -C <cache>/src/coq-modeling submodule update --init coqpyt && uv pip install hypothesis ipdb gitpython edist seaborn tqdm pyyaml requests && cd <cache>/src/coq-modeling && PYTHONPATH=src:coqpyt:../CoqStoq python scripts/replicate.py --tab2` (not run: time box, and the submodule fetch is a further network clone).
- Table IX and Fig. 6: Table IX needs `edist` over the proof texts; Fig. 6 needs per-file dependency counts from the 7.16 GB dataset (`https://zenodo.org/records/14853833`). Not run.
- Native rerun of about 20 theorems: `brew install opam && opam init --bare -y && opam switch create coqstoq 4.14.1 && opam install coq.8.18.0 coq-lsp` then compile the CoqStoq test projects, download the Rango checkpoint named in `scripts/run_thm.py` (`models/deepseek-bm25-proof-tfidf-proj-thm-prem-final/checkpoint-54500`, from the Zenodo record) and run `python3 scripts/run_thm.py run rango test <index>` per theorem. Not run: no opam or Coq here, the run needs a CUDA-oriented stack that would have to be ported to MPS, and it does not fit this stage's time box. The commands are taken from ARTIFACT.md and have not been tried.
