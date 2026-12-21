"""Compare the clean rerun of AMENDMENT-1 run a1 with a1 by the amendment's rerun tolerance; write results/rerun.json.

Rule (AMENDMENT-1.md, Rerun tolerance): every count exactly, every interval bound and p value within 0.01
(points, ratio units or probability). Other values (rounded differences, shares, means, labels, the
Bonferroni level) are deterministic given inputs and streams and are compared exactly. Excluded: run_id
and seconds.

The v1 record at results/rerun.json is first copied byte for byte to results/rerun.v1.json and embedded
in the new record; the script refuses to replace results/rerun.json unless it is still that v1 record.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
TOL = 0.01
EXCLUDED = {"run_id", "seconds"}
TOLERANT = re.compile(r"(ci95|bonferroni|unclustered)[^.]*(\[\d+\])*$|(^|\.)p$|_p_descriptive$")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def leaves(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if path == "" and k in EXCLUDED:
                continue
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, o


def compare(ref, new):
    a, b = dict(leaves(ref)), dict(leaves(new))
    diffs = []
    for p in sorted(set(a) | set(b)):
        if p not in a or p not in b:
            diffs.append({"path": p, "reference": a.get(p, "(missing)"), "rerun": b.get(p, "(missing)")})
            continue
        x, y = a[p], b[p]
        numeric = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (x, y))
        if numeric and TOLERANT.search(p):
            ok = abs(x - y) <= TOL + 1e-12
        else:
            ok = x == y and type(x) is type(y)
        if not ok:
            diffs.append({"path": p, "reference": x, "rerun": y})
    n_tol = sum(1 for p in a if TOLERANT.search(p))
    return diffs, len(a), n_tol


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference", default="results/amendment-1/a1/amendment-1-results.json")
    ap.add_argument("--rerun", default="results/amendment-1/a1-clean-rerun/amendment-1-results.json")
    ap.add_argument("--tests-log", default="private/rerun-a1/pytest-clean.log")
    args = ap.parse_args()
    out, v1_copy = PKG / "results/rerun.json", PKG / "results/rerun.v1.json"
    current = json.loads(out.read_text())
    if not v1_copy.exists():
        if "amendment_1" in current.get("compared", {}):
            raise SystemExit("results/rerun.json is not the v1 record; refusing")
        v1_copy.write_bytes(out.read_bytes())
    if out.read_bytes() != v1_copy.read_bytes():
        raise SystemExit("results/rerun.json differs from results/rerun.v1.json; refusing to replace it")
    v1 = json.loads(v1_copy.read_text())
    ref, new = json.loads((PKG / args.reference).read_text()), json.loads((PKG / args.rerun).read_text())
    diffs, n_leaves, n_tol = compare(ref, new)
    tests = (PKG / args.tests_log).read_text()
    m = re.search(r"(\d+) passed", tests)
    n_pass = int(m.group(1)) if m else 0
    failed = re.search(r"\d+ failed", tests)
    a1_ok = not diffs and n_pass == 29 and not failed
    venv = "environment/.venv-clean-rerun-a1"
    record = {
        "label": "clean rerun",
        "environment": f"fresh venv {venv} built by `uv sync --frozen` from environment/uv.lock with UV_NO_CACHE=1 "
                       "(numpy, pandas and scipy wheels downloaded again; iniconfig==2.3.1, numpy==2.2.6, packaging==26.4, "
                       "pandas==2.2.3, pluggy==1.7.0, pytest==8.3.5, python-dateutil==4.0.0, pytz==2026.6, scipy==1.15.3, "
                       "tzdata==2026.6); runs under `env -i` with only HOME, PATH=/usr/bin:/bin, PYTHONDONTWRITEBYTECODE=1 and "
                       "an empty PYTHONPYCACHEPREFIX, so no bytecode is read or written; python -B; pytest -p no:cacheprovider; "
                       "new run id a1-clean-rerun",
        "commands": [
            "cd toolkit && PRT_HEAVY_GB=1 python3 -m prt heavy -- /usr/bin/env -i HOME=$HOME PATH=/opt/homebrew/bin:/usr/bin:/bin "
            f"UV_NO_CACHE=1 UV_PROJECT_ENVIRONMENT=<pkg>/{venv} /opt/homebrew/bin/uv sync --frozen --project <pkg>/environment",
            "private/rerun-a1/run_clean_rerun.sh (env -i as above): <venv>/bin/python -B -m pytest -q -p no:cacheprovider tests; "
            "<venv>/bin/python -B scripts/receipt_call.py --receipt results/amendment-1/receipts/a1-clean-rerun.json.gz -- "
            "<venv>/bin/python -B scripts/run_amendment_1.py --run-id a1-clean-rerun",
            "environment/.venv/bin/python -B validate/compare_rerun_amendment_1.py",
        ],
        "methods_rerun": [
            "Part A: step counts, one-step and multi-step components with intervals, share of the gap, both-proved, "
            "cross recovery, length bins, step-count diagnostic",
            "Part B: file sign-flip tests, unclustered intervals and strata for 6 comparisons; three-way table with the "
            "no-proofs ablation; the 22 v1 intervals at 95% and Bonferroni levels (every v1 comparison and control rerun "
            "through the sealed v1 functions)",
            "29 sealed tests (14 v1, 15 amendment)",
        ],
        "compared": {
            "amendment_1": {"file": args.rerun, "against": args.reference, "leaf_paths": n_leaves,
                            "leaf_paths_with_tolerance": n_tol, "differences": len(diffs)},
            "tests": {"log": args.tests_log, "passed": n_pass, "expected": 29},
            "v1": {"record": "results/rerun.v1.json", "matched": v1.get("matched")},
        },
        "excluded_fields": sorted(EXCLUDED),
        "tolerances": {"counts, rounded estimates, shares, means, labels, decisions": "exact",
                       "interval bounds (ci95*, bonferroni, unclustered*) and p values": f"absolute {TOL}"},
        "hashes": {p: sha(PKG / p) for p in (args.reference, args.rerun, "results/rerun.v1.json")},
        "matched": bool(a1_ok and v1.get("matched") is True),
        "differences": diffs,
        "v1_record": v1,
    }
    out.write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps({"matched": record["matched"], "leaf_paths": n_leaves, "with_tolerance": n_tol,
                      "differences": len(diffs), "tests_passed": n_pass, "v1_matched": v1.get("matched")}, indent=1))
    for d in diffs[:20]:
        print("DIFF", d)


if __name__ == "__main__":
    main()
