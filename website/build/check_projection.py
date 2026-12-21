"""Compare every field in dist/data.json back to claims.json, the extension results, the amendment's results and the
released files. Exit 1 on any difference.

Two kinds of check: (1) each field equals a fresh projection from the sources; (2) the 500 per-theorem cases,
counted up, give the paired counts and per-project tallies that the validated extension results report, and the
sentence counts give the amendment's one-step and multi-step cells, cross counts, both-proved means and length bins,
so the case list and the summaries cannot drift apart.
"""
import hashlib
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project_data as pd  # noqa: E402

DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist", "data.json")


def length_checks(cases, a1):
    """The per-case sentence counts, counted up, against the amendment's Part A results."""
    part = a1["part_a_generated_length"]
    out = []
    got = Counter((c["outcome"], c["cell"]) for c in cases)
    for (outcome, cell), (block, side) in {("every", "one-step"): ("one_step_cell", "a"), ("first", "one-step"): ("one_step_cell", "b"),
                                           ("every", "multi-step"): ("multi_step_cell", "a"), ("first", "multi-step"): ("multi_step_cell", "b")}.items():
        if got[(outcome, cell)] != part[block][side]:
            out.append(f"cases give {got[(outcome, cell)]} {outcome} wins in the {cell} cell, the amendment {part[block][side]}")
    if any(c["cell"] is not None for c in cases if c["outcome"] in ("both", "neither")):
        out.append("a concordant theorem carries a length cell")
    short = {run: [c for c in cases if c[run]["proved"] and c[run]["sentences"] <= 1] for run in ("every", "first")}
    cross = part["cross_recovery"]
    mine = {"every_step_one_step_proved": len(short["every"]), "of_those_first_step_also_proved": sum(c["first"]["proved"] for c in short["every"]),
            "first_step_one_step_proved": len(short["first"]), "of_those_every_step_also_proved": sum(c["every"]["proved"] for c in short["first"])}
    if mine != cross:
        out.append(f"cross counts {mine} differ from the amendment {cross}")
    both = [c for c in cases if c["outcome"] == "both"]
    bp = part["both_proved"]
    means = (round(sum(c["every"]["sentences"] for c in both) / len(both), 3), round(sum(c["first"]["sentences"] for c in both) / len(both), 3))
    if (len(both), means[0], means[1]) != (bp["n"], bp["mean_steps_every_step"], bp["mean_steps_first_step"]):
        out.append(f"both-proved means {means} differ from the amendment")
    for run, who in (("every", "every_step"), ("first", "first_step")):
        bins = Counter("unproved" if not c[run]["proved"] else "1 or less" if c[run]["sentences"] <= 1 else "2" if c[run]["sentences"] == 2
                       else "3 to 4" if c[run]["sentences"] <= 4 else "5 or more" for c in cases)
        if dict(bins) != part["length_bins"][who]:
            out.append(f"{who} length bins {dict(bins)} differ from the amendment")
    return out


def main():
    with open(DIST) as f:
        data = json.load(f)
    problems = []
    with open(os.path.join(pd.PKG, "claims.json")) as f:
        claims = {c["id"]: c for c in json.load(f)["claims"]}
    if len(data["claims"]) != len(claims):
        problems.append(f"{len(data['claims'])} claims on the site, {len(claims)} in claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the file's content")

    with open(os.path.join(pd.PKG, pd.EXT)) as f:
        ext = json.load(f)
    with open(os.path.join(pd.PKG, pd.A1)) as f:
        a1 = json.load(f)
    cases = pd.build_cases()
    if data["cases"] != cases:
        bad = [c["id"] for c, d in zip(cases, data["cases"]) if c != d]
        problems.append(f"cases differ from the released files: {bad[:5]} ({len(bad)} in all)")
    projects, table2, forest = pd.summaries(ext, a1)
    for name, want in (("projects", projects), ("table2_projects", table2), ("forest", forest)):
        if data[name] != want:
            problems.append(f"{name} differs from {pd.EXT}")

    prim = ext["primary_every_step_vs_first_step"]
    counts = Counter(c["outcome"] for c in data["cases"])
    paired = prim["diff"]["paired"]
    for mine, theirs in (("both", "both"), ("every", "a_only"), ("first", "b_only"), ("neither", "neither")):
        if counts[mine] != paired[theirs]:
            problems.append(f"cases give {counts[mine]} '{mine}', the extension results {paired[theirs]}")
    for pid, row in prim["by_project"].items():
        mine = [c for c in data["cases"] if c["project"] == pid]
        got = (len(mine), sum(c["every"]["proved"] for c in mine), sum(c["first"]["proved"] for c in mine))
        if got != (row["n"], row["a"], row["b"]):
            problems.append(f"{pid}: cases give {got}, the extension results {(row['n'], row['a'], row['b'])}")
    long5 = [c for c in data["cases"] if c["human_tactics"] >= 5]
    if len(long5) != prim["stratum_long5plus"]["n"]:
        problems.append(f"{len(long5)} cases with 5+ human tactics, the extension results {prim['stratum_long5plus']['n']}")
    if not any(c["id"] == data["saved_case"] and c["outcome"] == "every" for c in data["cases"]):
        problems.append("the saved case is not an every-step-only theorem")
    if any("proof" in run for c in data["cases"] for run in (c["every"], c["first"])):
        problems.append("proof text present in a case")
    problems += length_checks(data["cases"], a1)
    rerun_path = os.path.join(pd.PKG, "results/amendment-1/a1-clean-rerun/amendment-1-results.json")
    with open(rerun_path) as f:
        a1_rerun = json.load(f)
    if a1_rerun["part_a_generated_length"] != a1["part_a_generated_length"]:
        problems.append("the amendment's clean rerun gives other generated-length results than run a1")

    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['cases'])} cases, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
