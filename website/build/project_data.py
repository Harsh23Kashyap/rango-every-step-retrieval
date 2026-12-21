"""Write public/data.json from validated results only.

Fails if a validation did not pass or any of its inputs changed since. Per-theorem cases come from the
released per-theorem files, scored with the authors' rule (a proof is present and its time is under
600 s); summaries come from the clean-rerun extension results and the amendment's results. No proof text
is written: only identifiers (project, file, line), outcomes, times of found proofs, tactic counts and
sentence counts.
"""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "..", "public", "data.json")
TIMEOUT = 600
EXT = "results/extension/clean-rerun/extension-results.json"
A1 = "results/amendment-1/a1/amendment-1-results.json"
BASELINE = "results/baseline/run-20261209T023302/baseline.json"
VERSION = "1.1.0"

PROJECT_NAMES = {
    "compcert": "CompCert", "fourcolor": "FourColor", "math-classes": "MathClasses", "buchberger": "BuchBerger",
    "reglang": "RegLang", "poltac": "PolTac", "huffman": "Huffman", "zfc": "Zfc", "zorns-lemma": "ZornsLemma",
    "ext-lib": "ExtLib", "dblib": "DBLib", "hoare-tut": "HoareTut",
}
SAVED_CASE = ("compcert", "backend/Allocproof.v", 1184)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def resolve(rel):
    """Validation records name released files as cache/src/...; the shared cache sits two levels above the package."""
    if rel.startswith("cache/"):
        root = os.environ.get("RANGO_CACHE_DIR", os.path.join(PKG, "..", "..", "cache"))
        return os.path.normpath(os.path.join(root, rel[len("cache/"):]))
    return os.path.join(PKG, rel)


def results_dir():
    return os.environ.get("RANGO_RESULTS_DIR", resolve("cache/src/coq-modeling/results"))


def load(name):
    with open(os.path.join(results_dir(), name)) as f:
        rows = json.load(f)["results"]
    out = {}
    for r in rows:
        t = r["thm"]
        key = (t["project"]["dir_name"], t["path"], t["theorem_start_pos"]["line"])
        if key in out:
            raise SystemExit(f"{name}: duplicate key {key}")
        out[key] = r
    return out


def proved(r):
    return r["proof"] is not None and r["time"] is not None and r["time"] < TIMEOUT


def tactic_count(proof):
    # scripts/replicate.py's count: strip Proof. and Qed., split on '.' or ';' followed by space
    s = proof.replace("Proof.", "").replace("Qed.", "")
    return len(re.split(r"[.;]\s+", s.strip()))


OPENER = re.compile(r"^Proof\b")
CLOSER = re.compile(r"^(Qed|Defined|Admitted|Abort)\.$")
COMMENT = re.compile(r"\(\*.*?\*\)", re.S)


def sentence_count(proof):
    # Sentence count as the amendment defines it. Comments are dropped, the text splits after each period
    # followed by whitespace, and an opening Proof sentence or a closing Qed (or Defined, Admitted, Abort) is not counted
    parts = [x.strip() for x in re.split(r"(?<=\.)\s+", COMMENT.sub(" ", proof).strip()) if x.strip()]
    if parts and OPENER.match(parts[0]):
        parts = parts[1:]
    if parts and CLOSER.match(parts[-1]):
        parts = parts[:-1]
    return len(parts)


def run_summary(r):
    if not proved(r):
        return {"proved": False}
    return {"proved": True, "seconds": round(float(r["time"]), 1), "tactics": tactic_count(r["proof"]),
            "sentences": sentence_count(r["proof"])}


def outcome(every, first):
    return {(True, True): "both", (True, False): "every", (False, True): "first", (False, False): "neither"}[(every, first)]


def length_cell(e, f):
    """A discordant win goes to the one-step cell when the winner's own proof has one sentence or less."""
    if e["proved"] == f["proved"]:
        return None
    win = e if e["proved"] else f
    return "one-step" if win["sentences"] <= 1 else "multi-step"


def build_cases():
    cohort = load("rango-abl-no-lemmas.json")
    every = load("rango.json")
    first = load("rango-abl-first-step.json")
    no_proofs = load("rango-abl-no-proofs.json")
    human = load("human.json")
    if set(first) != set(cohort):
        raise SystemExit("first-step key set differs from the Table IV set")
    cases = []
    for key in sorted(cohort, key=lambda k: (k[0], k[1], k[2])):
        e, f = run_summary(every[key]), run_summary(first[key])
        cases.append({
            "project": key[0], "path": key[1], "line": key[2],
            "human_tactics": tactic_count(human[key]["proof"]),
            "every": e, "first": f,
            "no_lemmas": proved(cohort[key]), "no_proofs": proved(no_proofs[key]),
            "outcome": outcome(e["proved"], f["proved"]), "cell": length_cell(e, f),
        })
    for i, c in enumerate(cases):
        c["id"] = f"t{i + 1:03d}"
    return cases


def check_validations():
    names = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert names, "no validation results"
    for name in names:
        with open(os.path.join(PKG, "results", name)) as f:
            rec = json.load(f)
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    # Check the saved rerun records and the summary files the website actually uses.
    for record_name in ("results/rerun.json", "results/rerun.v1.json"):
        with open(os.path.join(PKG, record_name)) as f:
            rerun = json.load(f)
        assert rerun["matched"] is True, f"{record_name}: clean rerun did not match"
        for source, digest in rerun["hashes"].items():
            assert sha256(resolve(source)) == digest, f"{source} changed after {record_name}"


def interval(block, key="ci95_pp"):
    return [block[key][0], block[key][1]]


def summaries(ext, a1):
    prim = ext["primary_every_step_vs_first_step"]
    part_a = a1["part_a_generated_length"]
    projects = []
    for pid, row in sorted(prim["by_project"].items(), key=lambda kv: -kv[1]["n"]):
        projects.append({"project": pid, "name": PROJECT_NAMES[pid], "n": row["n"], "every": row["a"], "first": row["b"],
                         "both": row["both"], "every_only": row["a_only"], "first_only": row["b_only"], "neither": row["neither"]})
    t2 = ext["table2_rango_vs_tactician"]
    table2 = []
    for pid, row in sorted(t2["by_project"].items(), key=lambda kv: -kv[1]["n"]):
        table2.append({"project": pid, "name": PROJECT_NAMES[pid], "n": row["n"], "rango": row["a"], "tactician": row["b"]})

    def row(rid, group, label, block, claim, primary=False):
        return {"id": rid, "group": group, "label": label, "value": block["diff_pp"], "ci": interval(block), "claim": claim, "primary": primary}

    forest = [
        row("primary", "ablation", "Every-step against first-step-only, all 500", prim["diff"], "C3", True),
        row("onestep", "ablation", "Part of it in one-sentence wins", part_a["one_step_cell"], "C22"),
        row("multistep", "ablation", "Part of it in longer wins", part_a["multi_step_cell"], "C23"),
        row("long", "ablation", "Same, human proofs of 5 or more tactics (357)", prim["stratum_long5plus"], "C7"),
        row("short", "ablation", "Same, human proofs of 1 to 4 tactics (143)", prim["stratum_short1to4"], "C7"),
        {"id": "interaction", "group": "ablation", "label": "Long minus short", "value": prim["interaction_long_minus_short_pp"]["value"],
         "ci": interval(prim["interaction_long_minus_short_pp"]), "claim": "C7", "primary": False},
        row("nolemmas", "ablation", "Rango against no lemma retrieval", ext["table4_rango_vs_no_lemmas"]["diff"], "C15"),
        row("noise", "table5", "Rango against a second released Rango file", ext["noise_rango_vs_second_run_table5_set"]["diff"], "C6"),
        row("tactician", "benchmark", "Rango against Tactician", t2["diff"], "C9"),
        row("tfidf", "benchmark", "BM-25 against TF-IDF proof retrieval", ext["table6_bm25_vs_tfidf"]["diff"], "C15"),
        row("pre", "benchmark", "Rango against Rango-PRE", ext["table7_rango_vs_pre"]["diff"], "C15"),
        row("cutoff", "cutoff", "Rango against Tactician", ext["cutoff_rango_vs_tactician"]["diff"], "C14"),
    ]
    return projects, table2, forest


def main():
    check_validations()
    with open(os.path.join(PKG, EXT)) as f:
        ext = json.load(f)
    with open(os.path.join(PKG, A1)) as f:
        a1 = json.load(f)
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = json.load(f)["claims"]
    cases = build_cases()
    projects, table2, forest = summaries(ext, a1)
    saved = next(c["id"] for c in cases if (c["project"], c["path"], c["line"]) == SAVED_CASE)
    data = {
        "schema": 1,
        "package_version": VERSION,
        "source": {"repository": "github.com/rkthomps/coq-modeling", "commit": "0fd949a", "licence": "MIT",
                   "paper": "arXiv 2412.14063v3", "extension_results": EXT,
                   "extension_results_sha256": sha256(os.path.join(PKG, EXT)),
                   "amendment_results": A1, "amendment_results_sha256": sha256(os.path.join(PKG, A1)),
                   "baseline_results_sha256": sha256(os.path.join(PKG, BASELINE))},
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "projects": projects, "table2_projects": table2, "forest": forest,
        "cases": cases, "saved_case": saved,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(cases), "cases")


if __name__ == "__main__":
    main()
