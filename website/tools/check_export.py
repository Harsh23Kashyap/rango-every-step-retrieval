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
CASE_CLAIMS = ["C1", "C2", "C3", "C20", "C22"]
SCORING = "proved when a proof is present and its time is under 600 s"
SENTENCES = "comments removed; the Proof and Qed lines not counted (AMENDMENT-1.md)"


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
    if not isinstance(exp, dict):
        sys.exit("FAIL case file must be a JSON object")

    problems = []
    if exp.get("schema") != 1 or exp.get("kind") != KIND:
        problems.append(f"not a case file (schema {exp.get('schema')}, kind {exp.get('kind')})")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from this site's data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    ids = exp.get("claim_ids")
    if ids != CASE_CLAIMS or any(i not in known for i in CASE_CLAIMS):
        problems.append("claim_ids differs from the case export's claim list")
    for field, expected in (("source", data["source"]), ("scoring", SCORING), ("sentences", SENTENCES)):
        if exp.get(field) != expected:
            problems.append(f"{field} differs from this site's export provenance")

    cases = {c["id"]: c for c in data["cases"]}
    selected = exp.get("selected")
    selected_id = selected.get("id") if isinstance(selected, dict) else None
    if not isinstance(selected_id, str) or cases.get(selected_id) != selected:
        problems.append("the selected theorem differs from data.json")
    shown = exp.get("shown_ids", [])
    if not isinstance(shown, list) or any(not isinstance(i, str) or i not in cases for i in shown):
        problems.append("shown_ids names a theorem that is not in data.json")
    flt = exp.get("filter", {})
    projects = {p["project"]: p for p in data["projects"]}
    if (not isinstance(flt, dict) or not isinstance(flt.get("outcome"), str)
            or flt["outcome"] not in FILTERS or not isinstance(flt.get("project"), str)
            or flt["project"] not in projects.keys() | {"all"}):
        problems.append("filter must name a known outcome and project")
    else:
        want = [c["id"] for c in data["cases"] if in_filter(c, flt)]
        if shown != want:
            problems.append("shown_ids does not match the filter it records")
    tally = exp.get("project_tally")
    selected_project = selected.get("project") if isinstance(selected, dict) else None
    if not isinstance(selected_project, str) or projects.get(selected_project) != tally:
        problems.append("project_tally differs from the selected theorem's project")

    for p in problems:
        print("FAIL", p)
    if problems:
        sys.exit(1)
    print(f"PASS case file {os.path.basename(a.file)}: theorem {selected['id']} ({selected['project']} {selected['path']} line {selected['line']}), "
          f"{len(shown)} theorems under the recorded filter, data {data['data_sha256'][:12]}")


if __name__ == "__main__":
    main()
