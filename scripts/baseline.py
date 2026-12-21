"""Baseline: replay the paper's published counts from the released outputs, plus development-slice diagnostics.

Paired per-theorem analysis happens only on the development slice (Table V set minus Table IV set).
The first-step ablation file is read for its key set only.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parents[1] / "toolkit"))

import rango_reanalysis as rr  # noqa: E402
from prt import integrity  # noqa: E402

FILES = [p.split("/")[-1] for p in (PKG / "environment" / "inputs.sha256").read_text().split()[1::2]]


def totals(df):
    return {"proved": int(df["proved"].sum()), "n": int(len(df)), "pct": round(100 * df["proved"].mean(), 1)}


def main():
    out_dir = PKG / "results" / "baseline" / time.strftime("run-%Y%m%dT%H%M%S")
    rr.verify_inputs(FILES)
    L = {f: rr.load(f) for f in FILES if f != "rango-abl-first-step.json"}
    first_step_keys = rr.load("rango-abl-first-step.json")[rr.KEY]
    out = {"inputs_verified": True, "tables": {}}
    rango, tac, prov = L["rango.json"], L["tactician.json"], L["proverbot.json"]

    t2 = {}
    for name, df in (("Rango", rango), ("Tactician", tac), ("Proverbot", prov)):
        t2[name] = {"total": totals(df),
                    "by_project": {p: [int(r["sum"]), int(r["count"])] for p, r in rr.by_project(df).iterrows()}}
    t2["Rango + Tactician"] = totals(rr.joint(rango, tac))
    t2["Rango + Proverbot"] = totals(rr.joint(rango, prov))
    g2t = L["graph2tac.json"]
    r_g = rr.restrict(rango, g2t)
    t2["Graph2Tac subset"] = {"Rango": totals(r_g), "Graph2Tac": totals(g2t),
                              "combined": totals(rr.joint(r_g, g2t))}
    out["tables"]["II"] = t2

    out["tables"]["III"] = {n: totals(L[f]) for n, f in (("Rango", "rango-cutoff.json"),
                            ("Tactician", "tactician-cutoff.json"), ("Proverbot", "proverbot-cutoff.json"))}

    abl = L["rango-abl-no-lemmas.json"]
    out["tables"]["IV"] = {"Rango": totals(rr.restrict(rango, abl)),
                           "no lemmas": totals(abl), "no proofs": totals(L["rango-abl-no-proofs.json"]),
                           "no retrieval": totals(L["rango-abl-no-retrieval.json"])}

    inter = L["rango-abl-intersect-no-lemma-final.json"]
    t5 = {"Rango": totals(rr.restrict(rango, inter))}
    for split in ("final", "random"):
        for label, stem in (("Rango", "intersect"), ("no lemmas", "intersect-no-lemma"),
                            ("no proofs", "intersect-no-proofs"), ("no retrieval", "intersect-no-retrieval")):
            if split == "final" and label == "Rango":
                continue
            t5[f"{label} ({split})"] = totals(L[f"rango-abl-{stem}-{split}.json"])
    out["tables"]["V"] = t5
    out["tables"]["VI"] = {"BM-25": totals(rango), "TF-IDF": totals(L["rango-abl-tfidf.json"]),
                           "CodeBERT": totals(L["rango-abl-codebert.json"])}
    out["tables"]["VII"] = {"Rango": totals(rango), "PRE": totals(L["rango-abl-prefix.json"]),
                            "Hybrid": totals(L["rango-abl-prefix-hybrid.json"]),
                            "Rango cutoff": totals(L["rango-cutoff.json"]),
                            "PRE cutoff": totals(L["rango-abl-prefix-cutoff.json"]),
                            "Hybrid cutoff": totals(L["rango-abl-prefix-hybrid-cutoff.json"])}
    beam = L["rango-abl-best-first-beam.json"]
    out["tables"]["VIII"] = {"rollout": totals(rr.restrict(rango, beam)), "best-first beam": totals(beam),
                             "best-first temperature": totals(L["rango-abl-best-first-temp.json"])}

    hl = rr.human_lengths(L["human.json"])
    fig5 = {}
    for name, df in (("Rango", rango), ("Tactician", tac), ("Proverbot", prov)):
        m = df.merge(hl, on=rr.KEY, validate="one_to_one")
        m["bin"] = m["human_len"].map(rr.fig5_bin)
        fig5[name] = {b: [int(g["proved"].sum()), int(len(g)), round(100 * g["proved"].mean(), 1)]
                      for b, g in m.groupby("bin")}
    out["fig5"] = fig5

    # Development slice: Table V theorems that are not in the Table IV (evaluation) set.
    abl_keys = set(map(tuple, abl[rr.KEY].to_numpy()))
    if set(map(tuple, first_step_keys.to_numpy())) != abl_keys:
        raise RuntimeError("first-step key set differs from the Table IV set")
    inter_keys = inter[rr.KEY]
    dev_mask = [tuple(k) not in abl_keys for k in inter_keys.to_numpy()]
    dev = inter_keys[dev_mask].reset_index(drop=True)
    sysd = {"rango": rr.restrict(rango, dev), "rerun": rr.restrict(L["rango-abl-intersect-final.json"], dev),
            "no_lemmas": rr.restrict(inter, dev),
            "no_proofs": rr.restrict(L["rango-abl-intersect-no-proofs-final.json"], dev),
            "no_retrieval": rr.restrict(L["rango-abl-intersect-no-retrieval-final.json"], dev)}
    d = {"n": len(dev), "projects": dev["project"].value_counts().to_dict(),
         "files": int(dev.groupby(["project", "path"]).ngroups),
         "proved": {k: int(v["proved"].sum()) for k, v in sysd.items()}}
    pairs = {}
    cohort = dev.copy()
    for other in ("rerun", "no_lemmas", "no_proofs", "no_retrieval"):
        p = rr.paired(sysd["rango"]["proved"], sysd[other]["proved"])
        p["mcnemar_p"] = rr.mcnemar_exact(p["a_only"], p["b_only"])
        p["discordant_rate"] = round((p["a_only"] + p["b_only"]) / len(dev), 4)
        pairs[f"rango_vs_{other}"] = p
        cohort[f"a_{other}"] = sysd["rango"]["proved"].astype(int).to_numpy()
        cohort[f"b_{other}"] = sysd[other]["proved"].astype(int).to_numpy()
    d["paired"] = pairs
    cohort["n"] = 1
    cols = [c for c in cohort.columns if c.startswith(("a_", "b_"))] + ["n"]
    boot = rr.file_cluster_bootstrap(cohort, cols, 10000, 11)
    width = {}
    scale = np.sqrt(len(dev) / 500)
    for other in ("rerun", "no_lemmas", "no_proofs", "no_retrieval"):
        diff = (boot[f"a_{other}"] - boot[f"b_{other}"]) / boot["n"]
        ci = rr.percentile_ci(diff)
        half = (ci[1] - ci[0]) / 2
        disc = pairs[f"rango_vs_{other}"]["discordant_rate"]
        width[other] = {"diff_pp": round(100 * (pairs[f"rango_vs_{other}"]["a_only"]
                                                 - pairs[f"rango_vs_{other}"]["b_only"]) / len(dev), 2),
                        "ci_pp": [round(100 * c, 2) for c in ci],
                        "half_width_pp_dev": round(100 * half, 2),
                        "projected_half_width_pp_n500": round(100 * half * scale, 2),
                        "design_effect": round((half / (1.96 * np.sqrt(disc / len(dev)))) ** 2, 3) if disc else None,
                        "mde_80pct_pp_n500_unclustered": round(100 * 2.80 * np.sqrt(disc / 500), 2)}
    d["interval_width"] = width
    out["dev_slice"] = d

    out_dir.mkdir(parents=True, exist_ok=False)
    with integrity.open_new(out_dir / "baseline.json") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
