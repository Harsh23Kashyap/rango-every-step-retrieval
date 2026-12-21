"""Check a case file downloaded from the site against the site's own data.json.

Usage: python3 website/tools/check_export.py <case-file.json> [--data <data.json>]
Exit 0 when the file's provenance (data hash, package version, claim ids) matches and every theorem and
project tally in it equals the record in data.json; exit 1 with the first differences otherwise.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
KIND = "rango-every-step-case-file"
OUTCOMES = {"both", "every", "first", "neither"}
FILTERS = OUTCOMES | {"all", "short"}  # short: the one-sentence wins (discordant theorems in the one-step cell)


def in_filter(case, flt):
    outcome = flt.get("outcome", "all")
    if outcome == "short":
        hit = case.get("cell") == "one-step"
    else:
        hit = outcome in ("all", case["outcome"])
    return hit and flt.get("project", "all") in ("all", case["project"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--data")
    a = ap.parse_args()
    data_path = a.data or next((p for p in DEFAULT_DATA if os.path.exists(p)), None)
    if not data_path:
        sys.exit("no data.json found; build the site first or pass --data")
    with open(data_path) as f:
        data = json.load(f)
    try:
        with open(a.file) as f:
            exp = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"FAIL cannot read {a.file}: {e}")

    problems = []
    if exp.get("schema") != 1 or exp.get("kind") != KIND:
        problems.append(f"not a case file (schema {exp.get('schema')}, kind {exp.get('kind')})")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from this site's data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    ids = exp.get("claim_ids") or []
    if not ids or any(i not in known for i in ids):
        problems.append(f"claim ids missing or unknown: {ids}")

    cases = {c["id"]: c for c in data["cases"]}
    selected = exp.get("selected")
    if not isinstance(selected, dict) or cases.get(selected.get("id")) != selected:
        problems.append("the selected theorem differs from data.json")
    shown = exp.get("shown_ids", [])
    if any(i not in cases for i in shown):
        problems.append("shown_ids names a theorem that is not in data.json")
    flt = exp.get("filter", {})
    want = [c["id"] for c in data["cases"] if in_filter(c, flt)]
    if flt.get("outcome", "all") not in FILTERS or shown != want:
        problems.append("shown_ids does not match the filter it records")
    projects = {p["project"]: p for p in data["projects"]}
    tally = exp.get("project_tally")
    if not isinstance(tally, dict) or projects.get(tally.get("project")) != tally:
        problems.append("project_tally differs from data.json")

    for p in problems:
        print("FAIL", p)
    if problems:
        sys.exit(1)
    print(f"PASS case file {os.path.basename(a.file)}: theorem {selected['id']} ({selected['project']} {selected['path']} line {selected['line']}), "
          f"{len(shown)} theorems under the recorded filter, data {data['data_sha256'][:12]}")


if __name__ == "__main__":
    main()
