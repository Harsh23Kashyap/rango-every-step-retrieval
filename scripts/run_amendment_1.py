"""Sealed Amendment 1 run: generated-proof-length test and the cluster-aware inference in AMENDMENT-1.md, Parts A and B.

Usage: python scripts/run_amendment_1.py --run-id a1
Refuses to start unless both seals (results/freeze.json, results/freeze-amendment-1.json) are intact,
and refuses to write into an existing run directory.
"""
import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parents[1] / "toolkit"))

import amendment1 as am  # noqa: E402
import rango_reanalysis as rr  # noqa: E402
from prt import integrity  # noqa: E402

SEEDS = [11, 23, 37, 53, 71]
N_BOOT = 10000
FLIP_SEED = 20261210
N_FLIP = 200000
SEALS = ["results/freeze.json", "results/freeze-amendment-1.json"]
INPUTS = ["rango.json", "tactician.json", "proverbot.json", "human.json", "rango-cutoff.json",
          "tactician-cutoff.json", "rango-abl-no-lemmas.json", "rango-abl-first-step.json",
          "rango-abl-no-proofs.json", "rango-abl-intersect-final.json", "rango-abl-intersect-no-lemma-final.json",
          "rango-abl-tfidf.json", "rango-abl-prefix.json"]


def preflight(pkg, out_dir):
    for seal in SEALS:
        if not (Path(pkg) / seal).exists():
            raise SystemExit(f"refusing to run: no seal at {seal}")
        problems = integrity.check_seal(str(pkg), seal)
        if problems:
            raise SystemExit(f"refusing to run: {seal} broken: {problems}")
    if Path(out_dir).exists():
        raise SystemExit(f"refusing to overwrite existing run directory {out_dir}")


def load_v1_runner():
    spec = importlib.util.spec_from_file_location("run_extension_v1", PKG / "scripts" / "run_extension.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def boot(cohort, cols):
    return [rr.file_cluster_bootstrap(cohort, cols, N_BOOT, s) for s in SEEDS]


def pair_block(c, reps, a, b, n=500):
    p = {"a": int(c[a].sum()), "b": int(c[b].sum())}
    return {**p, "diff_pp": round(100 * (p["a"] - p["b"]) / n, 2), "ci95_pp": am.pooled_diff_ci(reps, a, b),
            "ci95_pp_per_stream": [am.pooled_diff_ci([r], a, b) for r in reps],
            "exact_binomial_p_descriptive": rr.mcnemar_exact(p["a"], p["b"])}


def inference_extras(c, log, name):
    """Sign-flip p, unclustered interval and strata for one two-system frame with columns a, b, n."""
    flip = am.sign_flip_p(am.file_diffs(c), N_FLIP, FLIP_SEED)
    unrep = boot(am.theorem_level(c), ["a", "b", "n"])
    out = {"file_sign_flip": flip, "unclustered_ci95_pp": am.pooled_diff_ci(unrep, "a", "b"),
           "strata": am.strata_table(c)}
    integrity.append_progress(log, {"t": time.strftime("%H:%M:%S"), "step": f"inference_{name}",
                                    "p": flip["p"], "unclustered": out["unclustered_ci95_pp"]})
    return out


def collect_intervals(res):
    """Every difference and ratio interval in a v1-shaped results dict, as (path, kind, a, b, n) specs."""
    specs = []
    for key, block in res.items():
        if not isinstance(block, dict) or "diff" not in block:
            continue
        specs.append((f"{key}/diff", "diff", "a", "b", "n"))
        if "ratio" in block:
            specs.append((f"{key}/ratio", "ratio", "a", "b", None))
        for sub in block:
            if sub.startswith("stratum_"):
                name = sub[len("stratum_"):]
                specs.append((f"{key}/{sub}", "diff", f"a_{name}", f"b_{name}", f"n_{name}"))
                if "ratio_ci95" in block[sub]:
                    specs.append((f"{key}/{sub}/ratio", "ratio", f"a_{name}", f"b_{name}", None))
        if "interaction_long_minus_short_pp" in block:
            specs.append((f"{key}/interaction_long_minus_short_pp", "interaction", None, None, None))
    return specs


def interval(pooled, kind, a, b, n, level):
    if kind == "diff":
        return [round(100 * x, 2) for x in rr.percentile_ci((pooled[a] - pooled[b]) / pooled[n], level)]
    if kind == "ratio":
        return [round(x, 4) for x in rr.percentile_ci(pooled[a] / pooled[b], level)]
    inter = ((pooled["a_long5plus"] - pooled["b_long5plus"]) / pooled["n_long5plus"]
             - (pooled["a_short1to4"] - pooled["b_short1to4"]) / pooled["n_short1to4"])
    return [round(100 * x, 2) for x in rr.percentile_ci(inter, level)]


def v1_reported(v1_file, path, kind):
    parts = path.split("/")
    if kind == "ratio" and len(parts) == 3:
        return v1_file[parts[0]][parts[1]]["ratio_ci95"]
    node = v1_file
    for part in parts:
        node = node[part]
    return node["ci95"] if kind == "ratio" else node["ci95_pp"]


def multiplicity(v1, L, hl, log):
    """Recompute the v1 comparisons with the sealed v1 functions; report each interval at 95% and Bonferroni."""
    abl, fs, bench = L["rango-abl-no-lemmas.json"], L["rango-abl-first-step.json"], L["rango.json"]
    frames = {}
    c = v1.build(bench, fs, abl, hl)
    frames["primary_every_step_vs_first_step"] = v1.two_system(
        c, log, "v1_primary", strata={"long5plus": c["human_len"] >= 5, "short1to4": c["human_len"] <= 4})
    frames["primary_every_step_vs_first_step"]["interaction_long_minus_short_pp"] = {}
    for other in ("tactician.json", "proverbot.json"):
        cb = v1.build(bench, L[other], bench, hl)
        frames[f"table2_rango_vs_{other.split('.')[0]}"] = v1.two_system(
            cb, log, f"v1_table2_{other}", with_ratio=True,
            strata={"long10plus": cb["human_len"] >= 10, "no_compcert": cb["project"] != "compcert"})
    cc = v1.build(L["rango-cutoff.json"], L["tactician-cutoff.json"], L["rango-cutoff.json"], hl.iloc[0:0])
    frames["cutoff_rango_vs_tactician"] = v1.two_system(cc, log, "v1_cutoff", with_ratio=True)
    t5 = L["rango-abl-intersect-no-lemma-final.json"]
    frames["noise_rango_vs_second_run_table5_set"] = v1.two_system(
        v1.build(bench, L["rango-abl-intersect-final.json"], t5, hl), log, "v1_noise")
    frames["table4_rango_vs_no_lemmas"] = v1.two_system(v1.build(bench, abl, abl, hl), log, "v1_table4")
    frames["table6_bm25_vs_tfidf"] = v1.two_system(v1.build(bench, L["rango-abl-tfidf.json"], bench, hl), log, "v1_table6")
    frames["table7_rango_vs_pre"] = v1.two_system(v1.build(bench, L["rango-abl-prefix.json"], bench, hl), log, "v1_table7")
    specs = collect_intervals(frames)
    k = len(specs)
    level = 1 - 0.05 / k
    rows = []
    for path, kind, a, b, n in specs:
        key = path.split("/")[0]
        pooled = pd.concat(frames[key]["_reps"], ignore_index=True)
        rows.append({"interval": path, "kind": kind, "ci95": interval(pooled, kind, a, b, n, 0.95),
                     "bonferroni": interval(pooled, kind, a, b, n, level)})
    v1_file = json.loads((PKG / "results" / "extension" / "primary" / "extension-results.json").read_text())
    same = [v1_reported(v1_file, row["interval"], row["kind"]) == row["ci95"] for row in rows]
    return {"k": k, "bonferroni_level": round(level, 6), "intervals": rows,
            "all_95_match_v1_file": bool(all(same)), "n_match_v1_file": int(sum(same))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args()
    out_dir = PKG / "results" / "amendment-1" / args.run_id
    preflight(PKG, out_dir)
    out_dir.mkdir(parents=True)
    log = out_dir / "progress.jsonl"
    started = time.time()
    integrity.append_progress(log, {"t": time.strftime("%H:%M:%S"), "step": "start", "run_id": args.run_id})
    rr.verify_inputs(INPUTS)
    L = {f: rr.load(f) for f in INPUTS}
    hl = rr.human_lengths(L["human.json"])
    v1 = load_v1_runner()
    res = {"run_id": args.run_id, "amendment": "AMENDMENT-1.md", "bootstrap_streams": SEEDS,
           "n_boot_per_stream": N_BOOT, "sign_flip": {"seed": FLIP_SEED, "n_flip": N_FLIP}}

    abl, fs, es = L["rango-abl-no-lemmas.json"], L["rango-abl-first-step.json"], L["rango.json"]
    if set(map(tuple, fs[rr.KEY].to_numpy())) != set(map(tuple, abl[rr.KEY].to_numpy())):
        raise SystemExit("first-step key set differs from the Table IV set")
    c = v1.build(es, fs, abl, hl)
    keys = c[rr.KEY]
    es_proof = rr.restrict(es, keys)["proof"].where(c["a"] == 1, None).tolist()
    fs_proof = rr.restrict(fs, keys)["proof"].where(c["b"] == 1, None).tolist()
    c["la"] = am.step_counts(es_proof)
    c["lb"] = am.step_counts(fs_proof)
    lines_a = np.array([am.line_steps(p) if p else np.nan for p in es_proof], float)
    lines_b = np.array([am.line_steps(p) if p else np.nan for p in fs_proof], float)
    both_counted = np.concatenate([c["la"].dropna().to_numpy(), c["lb"].dropna().to_numpy()])
    both_lines = np.concatenate([lines_a[~np.isnan(lines_a)], lines_b[~np.isnan(lines_b)]])
    res["step_count_diagnostic"] = {
        "proofs": int(len(both_counted)), "sentence_equals_line_count": int((both_counted == both_lines).sum()),
        "cell_changes": int(((both_counted <= 1) != (both_lines <= 1)).sum())}
    integrity.append_progress(log, {"t": time.strftime("%H:%M:%S"), "step": "step_counts",
                                    **res["step_count_diagnostic"]})

    parts = am.decompose(c["a"], c["b"], c["la"], c["lb"])
    for k_, v in parts.items():
        c[k_] = v
    cols = ["a", "b", "n", "a1", "b1", "a2", "b2"]
    reps = boot(c, cols)
    n = len(c)
    total = (c["a"].sum() - c["b"].sum())
    if (c["a1"].sum() - c["b1"].sum()) + (c["a2"].sum() - c["b2"].sum()) != total:
        raise SystemExit("decomposition identity failed")
    one = pair_block(c, reps, "a1", "b1", n)
    multi = pair_block(c, reps, "a2", "b2", n)
    pooled = pd.concat(reps, ignore_index=True)
    share = (pooled["a1"] - pooled["b1"]) / (pooled["a"] - pooled["b"]).replace(0, np.nan)
    both = (c["a"] == 1) & (c["b"] == 1)
    a_short = (c["a"] == 1) & (c["la"] <= 1)
    b_short = (c["b"] == 1) & (c["lb"] <= 1)
    res["part_a_generated_length"] = {
        "n": n, "primary_diff_pp": round(100 * total / n, 2), "primary_ci95_pp": am.pooled_diff_ci(reps, "a", "b"),
        "one_step_cell": {**one, "decision": am.label(one["ci95_pp"], "one-step component")},
        "multi_step_cell": {**multi, "decision": am.label(multi["ci95_pp"], "multi-step component")},
        "one_step_share_of_gap": {"value": round(float((c["a1"].sum() - c["b1"].sum()) / total), 4) if total else None,
                                  "ci95": [round(x, 4) for x in rr.percentile_ci(share)]},
        "both_proved": {"n": int(both.sum()), "every_step_one_step": int((both & (c["la"] <= 1)).sum()),
                        "first_step_one_step": int((both & (c["lb"] <= 1)).sum()),
                        "both_one_step": int((both & (c["la"] <= 1) & (c["lb"] <= 1)).sum()),
                        "mean_steps_every_step": round(float(c.loc[both, "la"].mean()), 3),
                        "mean_steps_first_step": round(float(c.loc[both, "lb"].mean()), 3)},
        "cross_recovery": {
            "every_step_one_step_proved": int(a_short.sum()),
            "of_those_first_step_also_proved": int((a_short & (c["b"] == 1)).sum()),
            "first_step_one_step_proved": int(b_short.sum()),
            "of_those_every_step_also_proved": int((b_short & (c["a"] == 1)).sum())},
        "length_bins": {who: {b_: int((c[col].map(am.length_bin) == b_).sum())
                              for b_ in ("1 or less", "2", "3 to 4", "5 or more", "unproved")}
                        for who, col in (("every_step", "la"), ("first_step", "lb"))},
    }
    integrity.append_progress(log, {"t": time.strftime("%H:%M:%S"), "step": "part_a",
                                    "one_step": one["diff_pp"], "one_ci": one["ci95_pp"],
                                    "multi_step": multi["diff_pp"], "multi_ci": multi["ci95_pp"]})

    inf = {"primary": inference_extras(c, log, "primary")}
    for cell, (x, y) in (("one_step_cell", ("a1", "b1")), ("multi_step_cell", ("a2", "b2"))):
        sub = c[["project", "path", x, y, "n"]].rename(columns={x: "a", y: "b"})
        inf[cell] = inference_extras(sub, log, cell)
    cb = v1.build(es, L["tactician.json"], es, hl)
    inf["table2_rango_vs_tactician"] = inference_extras(cb, log, "table2_tactician")
    inf["table2_rango_vs_tactician_no_compcert"] = inference_extras(
        cb[cb["project"] != "compcert"].reset_index(drop=True), log, "table2_no_compcert")
    cc = v1.build(L["rango-cutoff.json"], L["tactician-cutoff.json"], L["rango-cutoff.json"], hl.iloc[0:0])
    inf["cutoff_rango_vs_tactician"] = inference_extras(cc, log, "cutoff")
    res["part_b_inference"] = inf

    npf = rr.restrict(L["rango-abl-no-proofs.json"], keys)["proved"].astype(int).to_numpy()
    three = pd.DataFrame({"every_step": c["a"], "first_step": c["b"], "no_proofs": npf})
    res["part_b_three_way"] = {
        "n": n, "totals": {k_: int(three[k_].sum()) for k_ in three},
        "cells": {f"es{e}_fs{f_}_np{p}": int(cnt) for (e, f_, p), cnt in three.value_counts().sort_index().items()},
        "first_step_vs_no_proofs": rr.paired(three["first_step"], three["no_proofs"]),
        "every_step_vs_no_proofs": rr.paired(three["every_step"], three["no_proofs"])}

    res["part_b_multiplicity"] = multiplicity(v1, L, hl, log)
    res["seconds"] = round(time.time() - started, 1)
    with integrity.open_new(out_dir / "amendment-1-results.json") as f:
        json.dump(res, f, indent=1)
    integrity.append_progress(log, {"t": time.strftime("%H:%M:%S"), "step": "done", "seconds": res["seconds"]})
    print(json.dumps({k_: res["part_a_generated_length"][k_] for k_ in ("one_step_cell", "multi_step_cell")}, indent=1))


if __name__ == "__main__":
    main()
