# Environment

Setup on a fresh macOS or Linux machine with uv installed.

1. Get the released outputs (the shallow clone is 179 MB, of which the results directory is 126 MB):

   ```
   git clone --depth 1 https://github.com/rkthomps/coq-modeling <cache>/src/coq-modeling
   git -C <cache>/src/coq-modeling checkout 0fd949a57e0770cb1b2f84ae13f687c2fc0bbd9b
   ```

   The scripts look for the results directory at `../../cache/src/coq-modeling/results` relative to this package. Set `RANGO_RESULTS_DIR` to point elsewhere.

2. Check the inputs: `shasum -a 256 -c inputs.sha256` from the directory that contains `cache/`. The scripts repeat this check and stop on any mismatch.

3. Build the analysis environment:

   ```
   cd environment
   uv sync --frozen
   ```

   This installs Python 3.12 with numpy 2.2.6, pandas 2.2.3, scipy 1.15.3 and pytest 8.3.5 from `uv.lock`.

4. Run the tests and the baseline:

   ```
   environment/.venv/bin/python -m pytest -q tests
   environment/.venv/bin/python scripts/baseline.py
   ```

5. The sealed extension (`scripts/run_extension.py --label <name>`) refuses to start unless `results/freeze.json` exists and every sealed file still matches its hash, and refuses to write into an existing run directory.

The toolkit path `../../toolkit` provides `prt.integrity` (seal checks, write-once files). No credentials, GPU or network are needed after step 1.
