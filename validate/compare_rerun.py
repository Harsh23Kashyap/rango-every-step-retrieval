"""Compare the clean rerun with the sealed primary run by PROTOCOL.md's rerun tolerance and write results/rerun.json once.

Rule (PROTOCOL.md, Rerun tolerance): every count exactly, every interval bound within 0.01 points.
Other numbers (rounded differences, ratios, p values) are deterministic given inputs and seeds, so
they are compared exactly. Excluded: label and seconds. The baseline replay is compared exactly
with the earlier baseline run, the tests by their pass count.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
CI_TOL = 0.01
EXCLUDED = {"label", "seconds"}


def leaves(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in EXCLUDED and path == "":
                continue
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list) and all(isinstance(x, (int, float)) for x in o) and len(o) == 2 and "ci95" in path.split(".")[-1]:
        yield path, o
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, o


def is_interval(path):
    return bool(re.search(r"ci95[^.]*(\[\d+\])?$", path))


def compare(ref, new, name):
    a, b = dict(leaves(ref)), dict(leaves(new))
    diffs, paths = [], sorted(set(a) | set(b))
    for p in paths:
        if p not in a or p not in b:
            diffs.append({"file": name, "path": p, "issue": "missing in one run"})
            continue
        x, y = a[p], b[p]
        if is_interval(p) and isinstance(x, list):
            if len(x) != len(y) or any(abs(u - v) > CI_TOL for u, v in zip(x, y)):
                diffs.append({"file": name, "path": p, "primary": x, "rerun": y})
        elif x != y and not (isinstance(x, float) and isinstance(y, float) and x != x and y != y):
            diffs.append({"file": name, "path": p, "primary": x, "rerun": y})
    return paths, diffs


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--primary", default="results/extension/primary/extension-results.json")
    ap.add_argument("--rerun", default="results/extension/clean-rerun/extension-results.json")
    ap.add_argument("--baseline-ref", required=True)
    ap.add_argument("--baseline-new", required=True)
    ap.add_argument("--pytest-log", default="private/rerun/pytest-clean.log")
    ap.add_argument("--uv-log", default="private/rerun/uv-sync.log")
    a = ap.parse_args()
    out = PKG / "results" / "rerun.json"
    if out.exists():
        raise SystemExit("refusing to overwrite results/rerun.json")

    p_paths, p_diffs = compare(json.loads((PKG / a.primary).read_text()), json.loads((PKG / a.rerun).read_text()), a.rerun)
    b_paths, b_diffs = compare(json.loads((PKG / a.baseline_ref).read_text()), json.loads((PKG / a.baseline_new).read_text()),
                               a.baseline_new)
    log = (PKG / a.pytest_log).read_text()
    m = re.search(r"(\d+) passed", log)
    tests_ok = bool(m) and int(m.group(1)) == 14 and "failed" not in log and log.strip().endswith("exit=0")
    uv = (PKG / a.uv_log).read_text()
    pkgs = re.findall(r"^ \+ (\S+)$", uv, flags=re.M)

    diffs = p_diffs + b_diffs + ([] if tests_ok else [{"file": a.pytest_log, "issue": "tests did not all pass"}])
    rec = {
        "label": "clean rerun",
        "environment": ("fresh venv environment/.venv-clean-rerun built by `uv sync --frozen` from environment/uv.lock with "
                        "UV_NO_CACHE=1 (every wheel downloaded again; " + ", ".join(pkgs) + "); runs under `env -i` with "
                        "only HOME and PATH=/usr/bin:/bin, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, python -B, "
                        "pytest -p no:cacheprovider; new run directories"),
        "commands": [
            "cd environment && env -i HOME=$HOME PATH=/opt/homebrew/bin:/usr/bin:/bin UV_NO_CACHE=1 "
            "UV_PROJECT_ENVIRONMENT=$PWD/.venv-clean-rerun uv sync --frozen",
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env -i HOME=$HOME PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 "
            "PYTHONNOUSERSITE=1 <pkg>/environment/.venv-clean-rerun/bin/python -B -m pytest -q -p no:cacheprovider <pkg>/tests",
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env -i (same) <pkg>/environment/.venv-clean-rerun/bin/python -B "
            "<pkg>/scripts/run_with_receipt.py --label clean-rerun",
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env -i (same) <pkg>/environment/.venv-clean-rerun/bin/python -B "
            "<pkg>/scripts/baseline.py",
            "environment/.venv-clean-rerun/bin/python -B validate/compare_rerun.py --baseline-ref " + a.baseline_ref
            + " --baseline-new " + a.baseline_new,
        ],
        "methods_rerun": ["primary: every-step vs first-step-only Rango, strata, interaction, length bins, per-project, sign test, LOPO",
                          "control: released first-step-only Rango (rango-abl-first-step.json)",
                          "secondary 1: Table II Rango vs Tactician and vs Proverbot", "secondary 2: cutoff set",
                          "secondary 3: noise floor (two released Rango runs)", "secondary 4: Tables IV, VI, VII paired gaps",
                          "baseline replay of Tables II to VIII and Fig. 5 plus the development slice", "14 sealed tests"],
        "compared": {"extension": {"file": a.rerun, "against": a.primary, "leaf_paths": len(p_paths)},
                     "baseline": {"file": a.baseline_new, "against": a.baseline_ref, "leaf_paths": len(b_paths)},
                     "tests": {"log": a.pytest_log, "passed": int(m.group(1)) if m else 0, "expected": 14}},
        "compared_paths_sample": p_paths[:5] + ["..."] + b_paths[:3],
        "excluded_fields": sorted(EXCLUDED),
        "tolerances": {"counts, rounded estimates, ratios, p values, decision": "exact",
                       "interval bounds (fields named ci95*)": f"absolute {CI_TOL} points"},
        "hashes": {a.primary: sha(PKG / a.primary), a.rerun: sha(PKG / a.rerun),
                   a.baseline_ref: sha(PKG / a.baseline_ref), a.baseline_new: sha(PKG / a.baseline_new),
                   "environment/uv.lock": sha(PKG / "environment/uv.lock")},
        "matched": not diffs,
        "differences": diffs,
    }
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("matched", "compared", "differences")}, indent=1))


if __name__ == "__main__":
    main()
