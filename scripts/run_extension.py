"""Sealed extension run: per-step against first-step-only retrieval, plus the secondary measures in PROTOCOL.md.

Usage: python scripts/run_extension.py --label primary
Refuses to start if the protocol seal is missing or broken, and refuses to write into an existing run directory.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parents[1] / "toolkit"))

import rango_reanalysis as rr  # noqa: E402
from prt import integrity  # noqa: E402

SEEDS = [11, 23, 37, 53, 71]
N_BOOT = 10000
MARGIN_PP = 4.0
INPUTS = ["rango.json", "tactician.json", "proverbot.json", "human.json", "rango-cutoff.json",
          "tactician-cutoff.json", "rango-abl-no-lemmas.json", "rango-abl-first-step.json",
          "rango-abl-intersect-final.json", "rango-abl-intersect-no-lemma-final.json",
          "rango-abl-tfidf.json", "rango-abl-prefix.json"]


def preflight(pkg, out_dir):
    seal = Path(pkg) / "results" / "freeze.json"
    if not seal.exists():
        raise SystemExit("refusing to run: no protocol seal at results/freeze.json")
    problems = integrity.check_seal(str(pkg))
    if problems:
        raise SystemExit(f"refusing to run: seal broken: {problems}")
    if Path(out_dir).exists():
        raise SystemExit(f"refusing to overwrite existing run directory {out_dir}")


def boot_totals(cohort, cols):
    reps = [rr.file_cluster_bootstrap(cohort, cols, N_BOOT, s) for s in SEEDS]
    return reps


def diff_summary(cohort, a, b, reps):
    n = len(cohort)
    p = rr.paired(cohort[a], cohort[b])
    obs = (cohort[a].sum() - cohort[b].sum()) / n
    per_seed = [rr.percentile_ci((r[a] - r[b]) / r["n"]) for r in reps]
    pooled = pd.concat(reps, ignore_index=True)
    ci = rr.percentile_ci((pooled[a] - pooled[b]) / pooled["n"])
    return {"n": n, "a_proved": int(cohort[a].sum()), "b_proved": int(cohort[b].sum()), "paired": p,
            "mcnemar_p": rr.mcnemar_exact(p["a_only"], p["b_only"]),
            "diff_pp": round(100 * obs, 2), "ci95_pp": [round(100 * c, 2) for c in ci],
            "ci95_pp_per_seed": [[round(100 * c, 2) for c in s] for s in per_seed]}


def ratio_summary(cohort, a, b, reps):
    pooled = pd.concat(reps, ignore_index=True)
    ci = rr.percentile_ci(pooled[a] / pooled[b])
    return {"ratio": round(rr.ratio(cohort[a].sum(), cohort[b].sum()), 4), "ci95": [round(c, 4) for c in ci]}


def decide(ci):
    lo, hi = ci
    if lo > 0:
        return "every-step better" + ("" if lo >= MARGIN_PP or hi > MARGIN_PP else ", smaller than the margin")
    if hi < 0:
        return "first-step-only better"
    if lo >= -MARGIN_PP and hi <= MARGIN_PP:
        return "tie within the margin"
    return "inconclusive"


def build(df_a, df_b, keys, hl, a="a", b="b"):
    c = keys[rr.KEY].reset_index(drop=True).copy()
    c[a] = rr.restrict(df_a, c)["proved"].astype(int).to_numpy()
    c[b] = rr.restrict(df_b, c)["proved"].astype(int).to_numpy()
    c = c.merge(hl, on=rr.KEY, how="left", validate="one_to_one")
    c["n"] = 1
    return c


def two_system(c, log, label, with_ratio=False, strata=None):
    cols = ["a", "b", "n"]
    for name, mask in (strata or {}).items():
        for k in ("a", "b", "n"):
            c[f"{k}_{name}"] = c[k] * mask.astype(int)
            cols.append(f"{k}_{name}")
    reps = boot_totals(c, cols)
    out = {"diff": diff_summary(c, "a", "b", reps)}
    if with_ratio:
        out["ratio"] = ratio_summary(c, "a", "b", reps)
    for name in (strata or {}):
        sub = c[c[f"n_{name}"] == 1]
        sreps = [r.rename(columns={f"a_{name}": "sa", f"b_{name}": "sb", f"n_{name}": "sn"}) for r in reps]
        pooled = pd.concat(sreps, ignore_index=True)
        ci = rr.percentile_ci((pooled["sa"] - pooled["sb"]) / pooled["sn"])
        p = rr.paired(sub["a"], sub["b"])
        out[f"stratum_{name}"] = {"n": int(len(sub)), "a_proved": int(sub["a"].sum()), "b_proved": int(sub["b"].sum()),
                                  "paired": p, "mcnemar_p": rr.mcnemar_exact(p["a_only"], p["b_only"]),
                                  "diff_pp": round(100 * (sub["a"].sum() - sub["b"].sum()) / max(len(sub), 1), 2),
                                  "ci95_pp": [round(100 * x, 2) for x in ci]}
        if with_ratio:
            out[f"stratum_{name}"]["ratio"] = round(rr.ratio(sub["a"].sum(), sub["b"].sum()), 4)
            out[f"stratum_{name}"]["ratio_ci95"] = [round(x, 4) for x in rr.percentile_ci(pooled["sa"] / pooled["sb"])]
    out["_reps"] = reps
    rr_log(log, label, out)
    return out


def rr_log(log, label, out):
    integrity.append_progress(log, {"t": time.strftime("%H:%M:%S"), "step": label,
                                    "diff": out["diff"]["diff_pp"], "ci": out["diff"]["ci95_pp"]})


def per_project(c):
    rows, wins, losses = {}, 0, 0
    for proj, g in c.groupby("project"):
        p = rr.paired(g["a"], g["b"])
        rows[proj] = {"n": int(len(g)), "a": int(g["a"].sum()), "b": int(g["b"].sum()), **p,
                      "mcnemar_p": rr.mcnemar_exact(p["a_only"], p["b_only"])}
        wins += int(g["a"].sum() > g["b"].sum())
        losses += int(g["a"].sum() < g["b"].sum())
    lopo = {proj: round(rr.ratio(c.loc[c.project != proj, "a"].sum(), c.loc[c.project != proj, "b"].sum()), 4)
            for proj in rows}
    return {"by_project": rows, "sign_test": {"projects_a_more": wins, "projects_b_more": losses,
            "ties": len(rows) - wins - losses, "p": rr.sign_test(wins, losses)}, "leave_one_project_out_ratio": lopo}


def short_win_share(c):
    out = {}
    for who, mine, other in (("a", "a", "b"), ("b", "b", "a")):
        excl = c[(c[mine] == 1) & (c[other] == 0)]
        out[who] = {"exclusive_wins": int(len(excl)), "with_1_to_2_human_tactics": int((excl["human_len"] <= 2).sum()),
                    "share": round(float((excl["human_len"] <= 2).mean()) if len(excl) else float("nan"), 4)}
    return out


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k != "_reps"}
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    args = ap.parse_args()
    out_dir = PKG / "results" / "extension" / args.label
    preflight(PKG, out_dir)
    out_dir.mkdir(parents=True)
    log = out_dir / "progress.jsonl"
    started = time.time()
    integrity.append_progress(log, {"t": time.strftime("%H:%M:%S"), "step": "start", "label": args.label})
    rr.verify_inputs(INPUTS)
    L = {f: rr.load(f) for f in INPUTS}
    hl = rr.human_lengths(L["human.json"])
    res = {"label": args.label, "seeds": SEEDS, "n_boot_per_seed": N_BOOT, "margin_pp": MARGIN_PP}

    abl = L["rango-abl-no-lemmas.json"]
    fs = L["rango-abl-first-step.json"]
    if set(map(tuple, fs[rr.KEY].to_numpy())) != set(map(tuple, abl[rr.KEY].to_numpy())):
        raise SystemExit("first-step key set differs from the Table IV set")
    c = build(L["rango.json"], fs, abl, hl)
    prim = two_system(c, log, "primary", strata={"long5plus": c["human_len"] >= 5, "short1to4": c["human_len"] <= 4})
    pooled = pd.concat(prim["_reps"], ignore_index=True)
    inter = ((pooled["a_long5plus"] - pooled["b_long5plus"]) / pooled["n_long5plus"]
             - (pooled["a_short1to4"] - pooled["b_short1to4"]) / pooled["n_short1to4"])
    obs_inter = prim["stratum_long5plus"]["diff_pp"] - prim["stratum_short1to4"]["diff_pp"]
    prim["interaction_long_minus_short_pp"] = {"value": round(obs_inter, 2),
                                               "ci95_pp": [round(100 * x, 2) for x in rr.percentile_ci(inter)]}
    prim["decision"] = decide(prim["diff"]["ci95_pp"])
    c["bin"] = c["human_len"].map(rr.fig5_bin)
    prim["by_length_bin"] = {b: {"n": int(len(g)), "every_step": int(g["a"].sum()), "first_step": int(g["b"].sum())}
                             for b, g in c.groupby("bin")}
    prim.update(per_project(c))
    res["primary_every_step_vs_first_step"] = prim

    bench = L["rango.json"]
    long10 = None
    for other in ("tactician.json", "proverbot.json"):
        cb = build(bench, L[other], bench, hl)
        long10 = cb["human_len"] >= 10
        s = two_system(cb, log, f"table2_{other}", with_ratio=True,
                       strata={"long10plus": long10, "no_compcert": cb["project"] != "compcert"})
        s.update(per_project(cb))
        s["exclusive_win_short_share"] = short_win_share(cb)
        res[f"table2_rango_vs_{other.split('.')[0]}"] = s

    cc = build(L["rango-cutoff.json"], L["tactician-cutoff.json"], L["rango-cutoff.json"], hl.iloc[0:0])
    cc["human_len"] = np.nan
    s = two_system(cc, log, "cutoff_tactician", with_ratio=True)
    s.update(per_project(cc))
    res["cutoff_rango_vs_tactician"] = s

    t5 = L["rango-abl-intersect-no-lemma-final.json"]
    res["noise_rango_vs_second_run_table5_set"] = two_system(
        build(bench, L["rango-abl-intersect-final.json"], t5, hl), log, "noise_second_run")
    res["table4_rango_vs_no_lemmas"] = two_system(build(bench, abl, abl, hl), log, "table4_no_lemmas")
    res["table6_bm25_vs_tfidf"] = two_system(build(bench, L["rango-abl-tfidf.json"], bench, hl), log, "table6_tfidf")
    res["table7_rango_vs_pre"] = two_system(build(bench, L["rango-abl-prefix.json"], bench, hl), log, "table7_pre")

    res["seconds"] = round(time.time() - started, 1)
    with integrity.open_new(out_dir / "extension-results.json") as f:
        json.dump(strip(res), f, indent=1)
    integrity.append_progress(log, {"t": time.strftime("%H:%M:%S"), "step": "done", "seconds": res["seconds"]})
    print(json.dumps(strip(res)["primary_every_step_vs_first_step"]["diff"], indent=1))


if __name__ == "__main__":
    main()
