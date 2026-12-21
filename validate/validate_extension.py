"""Independent validator for the sealed extension run.

Written from PROTOCOL.md, the paper's scoring rule (proved when a proof exists, a time exists and the
time is under 600 s) and the raw released JSON files. It imports nothing from src/ or scripts/.

Usage: python validate/validate_extension.py [--results results/extension/primary/extension-results.json]
                                             [--out results/extension-validation.json]
Writes the record once; refuses to overwrite.
"""
import argparse
import copy
import hashlib
import json
import math
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

PKG = Path(__file__).resolve().parents[1]
ROOT = PKG.parents[1]
RESULTS_DIR = ROOT / "cache" / "src" / "coq-modeling" / "results"
TIMEOUT = 600
SEEDS = [11, 23, 37, 53, 71]
N_BOOT = 10000
SMOKE = os.environ.get("VALIDATE_SMOKE") == "1"  # development runs only; output under private/
MARGIN = 4.0

# Fixed before any comparison: counts, rounded estimates and the decision exact; interval bounds
# from this separately written resampler only up to Monte Carlo error.
TOL_PP = 0.005 + 1e-9
TOL_RATIO = 0.00005 + 1e-12
TOL_P_REL = 1e-6
TOL_CI_PP = 0.25
TOL_CI_RATIO = 0.01
TOL_SEED_SPREAD_PP = 0.35

INPUTS = ["rango.json", "tactician.json", "proverbot.json", "human.json", "rango-cutoff.json",
          "tactician-cutoff.json", "proverbot-cutoff.json", "rango-abl-no-lemmas.json",
          "rango-abl-no-proofs.json", "rango-abl-no-retrieval.json", "rango-abl-first-step.json",
          "rango-abl-intersect-final.json", "rango-abl-intersect-no-lemma-final.json",
          "rango-abl-tfidf.json", "rango-abl-prefix.json"]

# Published counts (proved of n) from the paper's Tables II, III, IV, VI and VII.
PAPER = {
    "II Rango": ("rango.json", None, 3325, 10396), "II Tactician": ("tactician.json", None, 2575, 10396),
    "II Proverbot": ("proverbot.json", None, 2007, 10396),
    "III Rango": ("rango-cutoff.json", None, 352, 1171), "III Tactician": ("tactician-cutoff.json", None, 331, 1171),
    "III Proverbot": ("proverbot-cutoff.json", None, 217, 1171),
    "IV Rango": ("rango.json", "rango-abl-no-lemmas.json", 150, 500),
    "IV no lemmas": ("rango-abl-no-lemmas.json", None, 145, 500),
    "IV no proofs": ("rango-abl-no-proofs.json", None, 102, 500),
    "IV no retrieval": ("rango-abl-no-retrieval.json", None, 93, 500),
    "VI TF-IDF": ("rango-abl-tfidf.json", None, 3291, 10396),
    "VII PRE": ("rango-abl-prefix.json", None, 3259, 10396),
}
PAPER_COMBINED = {"Rango + Tactician": ("tactician.json", 3866), "Rango + Proverbot": ("proverbot.json", 3724)}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def pinned():
    out = {}
    for line in (PKG / "environment" / "inputs.sha256").read_text().splitlines():
        if line.strip():
            h, p = line.split()
            out[p.split("/")[-1]] = h
    return out


def is_proved(rec):
    return rec.get("proof") is not None and rec.get("time") is not None and rec["time"] < TIMEOUT


def key_of(rec):
    thm = rec["thm"]
    return (Path(thm["project"]["dir_name"]).name, thm["path"], thm["theorem_start_pos"]["line"])


def tactic_count(proof):
    s = proof.replace("Proof.", "").replace("Qed.", "")
    return len(re.split(r"[.;]\s+", s.strip()))


def length_bin(n):
    if n >= 21:
        return "21+"
    lo = 4 * ((n - 1) // 4) + 1
    return f"{lo}-{lo + 3}"


class Table:
    """One released file as a key-indexed table. Duplicate keys are recorded, not silently merged."""

    def __init__(self, records):
        self.order = [key_of(r) for r in records]
        self.dupes = len(self.order) - len(set(self.order))
        self.proved = {}
        self.time = {}
        for r, k in zip(records, self.order):
            self.proved[k] = is_proved(r)
            t = r.get("time")
            self.time[k] = float("nan") if t is None else float(t)

    def keys(self):
        return set(self.order)


def exact_binom_two_sided(x, y):
    n = x + y
    if n == 0:
        return 1.0
    m = min(x, y)
    tail = sum(math.comb(n, k) for k in range(m + 1))
    return min(1.0, 2 * tail / 2 ** n)


def pct_ci(x):
    lo, hi = np.percentile(x, [2.5, 97.5])
    return float(lo), float(hi)


class Cohort:
    def __init__(self, keys, a_tab, b_tab, human):
        self.keys = sorted(keys)
        self.a = np.array([int(a_tab.proved[k]) for k in self.keys])
        self.b = np.array([int(b_tab.proved[k]) for k in self.keys])
        self.project = np.array([k[0] for k in self.keys])
        self.file = np.array([f"{k[0]}/{k[1]}" for k in self.keys])
        self.hl = np.array([human.get(k, np.nan) for k in self.keys], dtype=float)

    def paired(self, mask=None):
        a, b = (self.a, self.b) if mask is None else (self.a[mask], self.b[mask])
        return {"both": int(((a == 1) & (b == 1)).sum()), "a_only": int(((a == 1) & (b == 0)).sum()),
                "b_only": int(((a == 0) & (b == 1)).sum()), "neither": int(((a == 0) & (b == 0)).sum())}

    def bootstrap(self, masks):
        """Project-stratified file-cluster bootstrap: inside each project, resample its files with replacement."""
        cols = {"a": self.a, "b": self.b, "n": np.ones_like(self.a)}
        for name, m in masks.items():
            cols[f"a_{name}"] = self.a * m
            cols[f"b_{name}"] = self.b * m
            cols[f"n_{name}"] = m.astype(int)
        projects = sorted(set(self.project))
        file_sums = {}
        for p in projects:
            files = sorted(set(self.file[self.project == p]))
            idx = {f: i for i, f in enumerate(files)}
            sel = np.where(self.project == p)[0]
            fi = np.array([idx[self.file[i]] for i in sel])
            file_sums[p] = {c: np.bincount(fi, weights=v[sel], minlength=len(files)) for c, v in cols.items()}
        per_seed = []
        for s in SEEDS:
            rng = np.random.default_rng(s)
            tot = {c: np.zeros(N_BOOT) for c in cols}
            for p in projects:
                nf = len(file_sums[p]["n"])
                draw = rng.integers(0, nf, size=(N_BOOT, nf))
                for c in cols:
                    tot[c] += file_sums[p][c][draw].sum(axis=1)
            per_seed.append(tot)
        pooled = {c: np.concatenate([t[c] for t in per_seed]) for c in cols}
        return per_seed, pooled


def decide(lo, hi):
    if lo > 0:
        return "every-step better" + ("" if lo >= MARGIN or hi > MARGIN else ", smaller than the margin")
    if hi < 0:
        return "first-step-only better"
    if lo >= -MARGIN and hi <= MARGIN:
        return "tie within the margin"
    return "inconclusive"


class Checker:
    def __init__(self):
        self.checks = []

    def add(self, name, ok, detail=""):
        self.checks.append({"name": name, "ok": bool(ok), "detail": detail})

    def eq(self, name, got, want):
        self.add(name, got == want, f"reported {got!r}, recomputed {want!r}")

    def close(self, name, got, want, tol):
        ok = got is not None and want is not None and abs(got - want) <= tol
        self.add(name, ok, f"reported {got!r}, recomputed {want!r}, tolerance {tol:g}")

    def p_close(self, name, got, want):
        ok = got is not None and (abs(got - want) <= TOL_P_REL * max(abs(want), 1e-300))
        self.add(name, ok, f"reported {got!r}, recomputed {want!r}, relative tolerance {TOL_P_REL:g}")

    @property
    def passed(self):
        return all(c["ok"] for c in self.checks)


def get(d, *path):
    for p in path:
        if not isinstance(d, dict) or p not in d:
            return None
        d = d[p]
    return d


def check_pair(ck, rep, name, co, masks=None, with_ratio=False, boot=None):
    """Counts, identities, McNemar, per-project, LOPO and sign test for one two-system comparison."""
    masks = masks or {}
    n = len(co.keys)
    d = get(rep, "diff") or {}
    p = co.paired()
    ck.eq(f"{name}: n", d.get("n"), n)
    ck.eq(f"{name}: a proved", d.get("a_proved"), int(co.a.sum()))
    ck.eq(f"{name}: b proved", d.get("b_proved"), int(co.b.sum()))
    ck.eq(f"{name}: paired table", d.get("paired"), p)
    rp = d.get("paired") or {}
    ck.add(f"{name}: identity paired cells sum to n", sum(rp.values()) == d.get("n"), f"{rp} vs n {d.get('n')}")
    ck.add(f"{name}: identity both + a_only = a proved", rp.get("both", 0) + rp.get("a_only", 0) == d.get("a_proved"))
    ck.add(f"{name}: identity both + b_only = b proved", rp.get("both", 0) + rp.get("b_only", 0) == d.get("b_proved"))
    ck.close(f"{name}: diff pp", d.get("diff_pp"), round(100 * (co.a.sum() - co.b.sum()) / n, 2), TOL_PP)
    ck.p_close(f"{name}: exact McNemar p", d.get("mcnemar_p"), exact_binom_two_sided(p["a_only"], p["b_only"]))
    per_seed, pooled = boot
    lo, hi = pct_ci(100 * (pooled["a"] - pooled["b"]) / pooled["n"])
    ci = d.get("ci95_pp") or [None, None]
    ck.close(f"{name}: CI lower (independent resampler)", ci[0], round(lo, 2), TOL_CI_PP)
    ck.close(f"{name}: CI upper (independent resampler)", ci[1], round(hi, 2), TOL_CI_PP)
    seeds = d.get("ci95_pp_per_seed") or []
    ck.add(f"{name}: one interval per seed", len(seeds) == len(SEEDS), f"{len(seeds)} of {len(SEEDS)}")
    spread = max([abs(s[0] - ci[0]) for s in seeds] + [abs(s[1] - ci[1]) for s in seeds] + [0]) if ci[0] is not None else 99
    ck.add(f"{name}: per-seed bounds within {TOL_SEED_SPREAD_PP} pp of pooled", spread <= TOL_SEED_SPREAD_PP, f"max gap {spread:.2f}")
    ck.add(f"{name}: point estimate inside its interval", ci[0] is not None and ci[0] <= d.get("diff_pp", 1e9) <= ci[1])
    rec = {"n": n, "a_proved": int(co.a.sum()), "b_proved": int(co.b.sum()), "paired": p,
           "diff_pp": round(100 * (co.a.sum() - co.b.sum()) / n, 2), "ci95_pp": [round(lo, 2), round(hi, 2)],
           "ci95_pp_per_seed": [[round(x, 2) for x in pct_ci(100 * (t["a"] - t["b"]) / t["n"])] for t in per_seed]}
    if with_ratio:
        r = rep.get("ratio") or {}
        ck.close(f"{name}: ratio", r.get("ratio"), round(co.a.sum() / co.b.sum(), 4), TOL_RATIO)
        rlo, rhi = pct_ci(pooled["a"] / pooled["b"])
        rci = r.get("ci95") or [None, None]
        ck.close(f"{name}: ratio CI lower", rci[0], round(rlo, 4), TOL_CI_RATIO)
        ck.close(f"{name}: ratio CI upper", rci[1], round(rhi, 4), TOL_CI_RATIO)
        rec["ratio"] = {"ratio": round(co.a.sum() / co.b.sum(), 4), "ci95": [round(rlo, 4), round(rhi, 4)]}
    for sname, m in masks.items():
        s = rep.get(f"stratum_{sname}") or {}
        sp = co.paired(m)
        sn = int(m.sum())
        sa, sb = int(co.a[m].sum()), int(co.b[m].sum())
        ck.eq(f"{name} {sname}: n", s.get("n"), sn)
        ck.eq(f"{name} {sname}: paired table", s.get("paired"), sp)
        ck.close(f"{name} {sname}: diff pp", s.get("diff_pp"), round(100 * (sa - sb) / sn, 2), TOL_PP)
        ck.p_close(f"{name} {sname}: McNemar p", s.get("mcnemar_p"), exact_binom_two_sided(sp["a_only"], sp["b_only"]))
        slo, shi = pct_ci(100 * (pooled[f"a_{sname}"] - pooled[f"b_{sname}"]) / pooled[f"n_{sname}"])
        sci = s.get("ci95_pp") or [None, None]
        ck.close(f"{name} {sname}: CI lower", sci[0], round(slo, 2), TOL_CI_PP)
        ck.close(f"{name} {sname}: CI upper", sci[1], round(shi, 2), TOL_CI_PP)
        rec[f"stratum_{sname}"] = {"n": sn, "a_proved": sa, "b_proved": sb, "diff_pp": round(100 * (sa - sb) / sn, 2),
                                   "ci95_pp": [round(slo, 2), round(shi, 2)]}
        if with_ratio:
            ck.close(f"{name} {sname}: ratio", s.get("ratio"), round(sa / sb, 4), TOL_RATIO)
            qlo, qhi = pct_ci(pooled[f"a_{sname}"] / pooled[f"b_{sname}"])
            qci = s.get("ratio_ci95") or [None, None]
            ck.close(f"{name} {sname}: ratio CI lower", qci[0], round(qlo, 4), TOL_CI_RATIO)
            ck.close(f"{name} {sname}: ratio CI upper", qci[1], round(qhi, 4), TOL_CI_RATIO)
    return rec


def check_projects(ck, rep, name, co):
    rows = rep.get("by_project") or {}
    projects = sorted(set(co.project))
    ck.eq(f"{name}: project set", sorted(rows), projects)
    wins = losses = 0
    for pr in projects:
        m = co.project == pr
        pp = co.paired(m)
        want = {"n": int(m.sum()), "a": int(co.a[m].sum()), "b": int(co.b[m].sum()), **pp}
        got = {k: rows.get(pr, {}).get(k) for k in want}
        ck.eq(f"{name}: project {pr} counts", got, want)
        ck.p_close(f"{name}: project {pr} McNemar p", rows.get(pr, {}).get("mcnemar_p"),
                   exact_binom_two_sided(pp["a_only"], pp["b_only"]))
        wins += int(want["a"] > want["b"])
        losses += int(want["a"] < want["b"])
    ck.add(f"{name}: identity per-project n sums to total", sum(r.get("n", 0) for r in rows.values()) == len(co.keys))
    st = rep.get("sign_test") or {}
    ck.eq(f"{name}: sign test counts", [st.get("projects_a_more"), st.get("projects_b_more"), st.get("ties")],
          [wins, losses, len(projects) - wins - losses])
    ck.p_close(f"{name}: sign test p", st.get("p"), exact_binom_two_sided(wins, losses))
    lopo = rep.get("leave_one_project_out_ratio") or {}
    want_lopo = {pr: round(co.a[co.project != pr].sum() / co.b[co.project != pr].sum(), 4) for pr in projects}
    bad = [pr for pr in projects if lopo.get(pr) is None or abs(lopo[pr] - want_lopo[pr]) > TOL_RATIO]
    ck.add(f"{name}: leave-one-project-out ratios", not bad and sorted(lopo) == projects, f"mismatched {bad}")
    return {"by_project_sign_test": [wins, losses, len(projects) - wins - losses], "lopo": want_lopo}


def load_all(raw):
    return {f: Table(raw[f]["results"]) for f in raw}


def run_checks(raw, raw_bytes, rep, boots=None):
    """All checks against one results document. Returns (checker, recomputed, boots)."""
    ck = Checker()
    pins = pinned()
    for f in INPUTS:
        ck.eq(f"input hash {f}", sha256_bytes(raw_bytes[f]), pins.get(f))
    T = load_all(raw)
    for f, t in T.items():
        ck.add(f"input {f}: no duplicate theorem keys", t.dupes == 0, f"{t.dupes} duplicates")
    human = {}
    for r in raw["human.json"]["results"]:
        if r.get("proof") is not None:
            human[key_of(r)] = tactic_count(r["proof"])
    rec = {}

    for label, (f, restrict_to, want, n) in PAPER.items():
        keys = T[restrict_to].keys() if restrict_to else T[f].keys()
        got = sum(T[f].proved[k] for k in keys if k in T[f].proved)
        ck.add(f"paper count {label}", got == want and len(keys) == n, f"{got} of {len(keys)}, paper {want} of {n}")
    for label, (f, want) in PAPER_COMBINED.items():
        a, b = T["rango.json"], T[f]
        keys = sorted(a.keys() | b.keys())
        got = 0
        for k in keys:
            t1, t2 = a.time.get(k, float("nan")), b.time.get(k, float("nan"))
            # replicate_tab2 calls create_joint_eval(normalize=False): no doubling. Python min keeps the first
            # value when either is NaN. A development run that doubled the time gave 3,600 and 3,651.
            t = t1 if not (t2 < t1) else t2
            got += int((a.proved.get(k, False) or b.proved.get(k, False)) and t < TIMEOUT)
        ck.add(f"paper combined row {label} (normalize=False: min time)", got == want, f"{got}, paper {want}")

    t4 = T["rango-abl-no-lemmas.json"].keys()
    fs = T["rango-abl-first-step.json"].keys()
    ck.add("cohort: first-step key set equals Table IV key set", fs == t4, f"{len(fs)} vs {len(t4)}")
    ck.add("cohort: 500 theorems", len(t4) == 500 and len(fs) == 500, f"{len(t4)}, {len(fs)}")
    ck.add("cohort: inside the benchmark", t4 <= T["rango.json"].keys())
    files = {(k[0], k[1]) for k in t4}
    ck.add("cohort: 12 projects, 216 files", len({k[0] for k in t4}) == 12 and len(files) == 216,
           f"{len({k[0] for k in t4})} projects, {len(files)} files")
    nh = [human.get(k) for k in t4]
    ck.add("cohort: every theorem has a human proof length", all(x is not None for x in nh))
    ck.add("cohort: 143 with 1 to 4 human tactics, 357 with 5 or more",
           sum(1 for x in nh if x is not None and x <= 4) == 143 and sum(1 for x in nh if x is not None and x >= 5) == 357)
    t5 = T["rango-abl-intersect-no-lemma-final.json"].keys()
    ck.add("noise set: second-run key set equals Table V key set",
           T["rango-abl-intersect-final.json"].keys() == t5 and len(t5) == 500)
    dev = t5 - t4
    dev_files = {(k[0], k[1]) for k in dev}
    ck.add("split: development slice is Table V minus Table IV, 438 theorems in 46 files",
           len(dev) == 438 and len(dev_files) == 46, f"{len(dev)} theorems, {len(dev_files)} files")
    ck.add("split: development slice disjoint from cohort", not (dev & fs))
    bench = T["rango.json"].keys()
    for f in ("tactician.json", "proverbot.json", "rango-abl-tfidf.json", "rango-abl-prefix.json"):
        ck.add(f"benchmark key set equal: rango.json vs {f}", T[f].keys() == bench and len(bench) == 10396)
    ck.add("cutoff key sets equal, 1,171 theorems",
           T["rango-cutoff.json"].keys() == T["tactician-cutoff.json"].keys() and len(T["rango-cutoff.json"].keys()) == 1171)

    specs = {
        "primary_every_step_vs_first_step": ("rango.json", "rango-abl-first-step.json", t4 & fs, "primary"),
        "table2_rango_vs_tactician": ("rango.json", "tactician.json", bench, "t2"),
        "table2_rango_vs_proverbot": ("rango.json", "proverbot.json", bench, "t2"),
        "cutoff_rango_vs_tactician": ("rango-cutoff.json", "tactician-cutoff.json", T["rango-cutoff.json"].keys(), "cut"),
        "noise_rango_vs_second_run_table5_set": ("rango.json", "rango-abl-intersect-final.json", t5, "plain"),
        "table4_rango_vs_no_lemmas": ("rango.json", "rango-abl-no-lemmas.json", t4, "plain"),
        "table6_bm25_vs_tfidf": ("rango.json", "rango-abl-tfidf.json", bench, "plain"),
        "table7_rango_vs_pre": ("rango.json", "rango-abl-prefix.json", bench, "plain"),
    }
    expected_sections = set(specs)
    ck.eq("results: comparison sections", sorted(k for k in rep if isinstance(rep[k], dict)), sorted(expected_sections))
    ck.eq("results: seeds and resamples", [rep.get("seeds"), rep.get("n_boot_per_seed"), rep.get("margin_pp")],
          [SEEDS, N_BOOT, MARGIN])
    boots = boots if boots is not None else {}
    for sec, (fa, fb, keys, kind) in specs.items():
        keys = {k for k in keys if k in T[fa].proved and k in T[fb].proved}
        co = Cohort(keys, T[fa], T[fb], human)
        if kind == "primary":
            masks = {"long5plus": co.hl >= 5, "short1to4": co.hl <= 4}
        elif kind == "t2":
            masks = {"long10plus": co.hl >= 10, "no_compcert": co.project != "compcert"}
        else:
            masks = {}
        if sec not in boots:
            boots[sec] = co.bootstrap(masks)
        r = rep.get(sec) or {}
        rec[sec] = check_pair(ck, r, sec, co, masks, with_ratio=kind in ("t2", "cut"), boot=boots[sec])
        if kind in ("primary", "t2", "cut"):
            rec[sec].update(check_projects(ck, r, sec, co))
        if kind == "t2":
            ex = r.get("exclusive_win_short_share") or {}
            for who, mine, other in (("a", co.a, co.b), ("b", co.b, co.a)):
                m = (mine == 1) & (other == 0)
                wins, short = int(m.sum()), int((m & (co.hl <= 2)).sum())
                ck.eq(f"{sec}: exclusive wins {who}", [get(ex, who, "exclusive_wins"), get(ex, who, "with_1_to_2_human_tactics")],
                      [wins, short])
                ck.close(f"{sec}: short-win share {who}", get(ex, who, "share"), round(short / wins, 4), TOL_RATIO)
        if kind == "primary":
            _, pooled = boots[sec]
            inter = (100 * (pooled["a_long5plus"] - pooled["b_long5plus"]) / pooled["n_long5plus"]
                     - 100 * (pooled["a_short1to4"] - pooled["b_short1to4"]) / pooled["n_short1to4"])
            obs = rec[sec]["stratum_long5plus"]["diff_pp"] - rec[sec]["stratum_short1to4"]["diff_pp"]
            ilo, ihi = pct_ci(inter)
            ri = r.get("interaction_long_minus_short_pp") or {}
            ck.close("primary: interaction value", ri.get("value"), round(obs, 2), TOL_PP)
            ck.close("primary: interaction CI lower", (ri.get("ci95_pp") or [None])[0], round(ilo, 2), TOL_CI_PP)
            ck.close("primary: interaction CI upper", (ri.get("ci95_pp") or [None, None])[1], round(ihi, 2), TOL_CI_PP)
            bins = {}
            for i, k in enumerate(co.keys):
                b = bins.setdefault(length_bin(int(co.hl[i])), {"n": 0, "every_step": 0, "first_step": 0})
                b["n"] += 1
                b["every_step"] += int(co.a[i])
                b["first_step"] += int(co.b[i])
            ck.eq("primary: Fig. 5 length bins", r.get("by_length_bin"), bins)
            ci = rec[sec]["ci95_pp"]
            ck.eq("primary: decision from recomputed interval", r.get("decision"), decide(*ci))
            rci = get(r, "diff", "ci95_pp") or [0, 0]
            ck.eq("primary: decision label consistent with reported interval", r.get("decision"), decide(*rci))
            ck.add("primary: discordant pairs at or above the floor of 20",
                   rec[sec]["paired"]["a_only"] + rec[sec]["paired"]["b_only"] >= 20)
            rec["primary_endpoint"] = {"diff_pp": rec[sec]["diff_pp"], "ci95_pp": ci, "decision": decide(*ci),
                                       "interaction_pp": round(obs, 2), "interaction_ci95_pp": [round(ilo, 2), round(ihi, 2)]}
    return ck, rec, boots


def corrupt_results(rep):
    tests = []

    def t(name, fn):
        c = copy.deepcopy(rep)
        fn(c)
        tests.append((name, c))
    P = "primary_every_step_vs_first_step"

    def swap_projects(c):
        bp = c[P]["by_project"]
        bp["compcert"], bp["fourcolor"] = bp["fourcolor"], bp["compcert"]
    t("reorder: swap the compcert and fourcolor per-project rows", swap_projects)

    def swap_systems(c):
        d = c[P]["diff"]
        d["a_proved"], d["b_proved"] = d["b_proved"], d["a_proved"]
    t("reorder: swap the two systems' proved counts", swap_systems)
    t("score change: primary difference +0.4 pp", lambda c: c[P]["diff"].__setitem__("diff_pp", c[P]["diff"]["diff_pp"] + 0.4))
    t("score change: primary lower bound moved to 3.9 pp", lambda c: c[P]["diff"]["ci95_pp"].__setitem__(0, 3.9))
    t("score change: Table II ratio 1.2913 to 1.3013",
      lambda c: c["table2_rango_vs_tactician"]["ratio"].__setitem__("ratio", 1.3013))
    t("membership change: drop project zfc from the per-project rows", lambda c: c[P]["by_project"].pop("zfc"))

    def add_member(c):
        c[P]["diff"]["n"] += 1
        c[P]["diff"]["paired"]["neither"] += 1
    t("membership change: one extra unproved theorem in the cohort", add_member)
    t("label flip: decision to 'tie within the margin'", lambda c: c[P].__setitem__("decision", "tie within the margin"))

    def flip_sign(c):
        st = c[P]["sign_test"]
        st["projects_a_more"], st["projects_b_more"] = st["projects_b_more"], st["projects_a_more"]
    t("label flip: sign-test winners swapped", flip_sign)
    return tests


def corrupt_inputs(raw):
    tests = []
    F = "rango-abl-first-step.json"

    def t(name, fn):
        c = dict(raw)
        c[F] = copy.deepcopy(raw[F])
        fn(c[F]["results"])
        tests.append((name, c))

    def first_proved(rs):
        return next(i for i, r in enumerate(rs) if is_proved(r))
    t("label flip: one proved first-step theorem set to no proof", lambda rs: rs[first_proved(rs)].__setitem__("proof", None))
    t("score change: one first-step proof time set to 600.5 s", lambda rs: rs[first_proved(rs)].__setitem__("time", 600.5))
    t("membership change: drop one first-step theorem", lambda rs: rs.pop(0))
    t("membership change: duplicate one first-step theorem", lambda rs: rs.append(copy.deepcopy(rs[0])))

    def shuffle_outcomes(rs):
        rng = np.random.default_rng(7)
        perm = rng.permutation(len(rs))
        vals = [(rs[i].get("proof"), rs[i].get("time")) for i in perm]
        for r, (p, tm) in zip(rs, vals):
            r["proof"], r["time"] = p, tm
    t("reorder: outcomes permuted against theorem keys", shuffle_outcomes)

    def move_project(rs):
        i = next(i for i, r in enumerate(rs) if r["thm"]["project"]["dir_name"] == "zfc")
        rs[i]["thm"]["project"]["dir_name"] = "huffman"
    t("split: one theorem relabelled to another project", move_project)
    return tests


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/extension/primary/extension-results.json")
    ap.add_argument("--also-identical", nargs="*", default=["results/extension/rerun/extension-results.json"])
    ap.add_argument("--out", default="results/extension-validation.json")
    a = ap.parse_args()
    out = PKG / a.out
    if SMOKE and not a.out.startswith("private/"):
        raise SystemExit("smoke mode writes under private/ only")
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    t0 = time.time()
    raw_bytes = {f: (RESULTS_DIR / f).read_bytes() for f in INPUTS}
    raw = {f: json.loads(b) for f, b in raw_bytes.items()}
    rep_path = PKG / a.results
    rep = json.loads(rep_path.read_text())

    ck, rec, boots = run_checks(raw, raw_bytes, rep)
    for other in a.also_identical:
        o = json.loads((PKG / other).read_text())
        strip = lambda d: {k: v for k, v in d.items() if k not in ("label", "seconds")}
        ck.add(f"repeat run {other} identical except label and seconds", strip(o) == strip(rep))

    corruption = []
    for name, c in corrupt_results(rep):
        cc, _, _ = run_checks(raw, raw_bytes, c, boots)
        failed = [x["name"] for x in cc.checks if not x["ok"]]
        corruption.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:6], "n_failed": len(failed)})
    for name, c in corrupt_inputs(raw):
        cb = dict(raw_bytes)
        cb["rango-abl-first-step.json"] = json.dumps(c["rango-abl-first-step.json"]).encode()
        cc, _, _ = run_checks(c, cb, rep, boots)
        failed = [x["name"] for x in cc.checks if not x["ok"]]
        non_hash = [f for f in failed if not f.startswith("input hash")]
        corruption.append({"name": name, "rejected": bool(failed), "rejected_without_hash_check": bool(non_hash),
                           "failed_checks": failed[:6], "n_failed": len(failed)})

    inputs = {str((RESULTS_DIR / f).relative_to(ROOT)): sha256_bytes(raw_bytes[f]) for f in INPUTS}
    inputs[a.results] = sha256_bytes(rep_path.read_bytes())
    for other in a.also_identical:
        inputs[other] = sha256_bytes((PKG / other).read_bytes())
    inputs["PROTOCOL.md"] = sha256_bytes((PKG / "PROTOCOL.md").read_bytes())
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": inputs,
        "passed": ck.passed and all(c["rejected"] for c in corruption),
        "n_checks": len(ck.checks), "n_checks_failed": sum(not c["ok"] for c in ck.checks),
        "tolerances": {"counts_and_decision": "exact", "diff_pp": TOL_PP, "ratio": TOL_RATIO, "p_value_relative": TOL_P_REL,
                       "ci_bound_pp_independent_resampler": TOL_CI_PP, "ratio_ci_bound": TOL_CI_RATIO,
                       "per_seed_vs_pooled_pp": TOL_SEED_SPREAD_PP},
        "resampler": "numpy default_rng per seed, files drawn with replacement inside each project, percentile 2.5/97.5 "
                     "over the 50,000 pooled resamples; independent random streams from the producer's",
        "checks": ck.checks,
        "corruption_tests": corruption,
        "recomputed": rec,
        "seconds": round(time.time() - t0, 1),
    }
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "n_checks": record["n_checks"], "failed": record["n_checks_failed"],
                      "corruption_rejected": sum(c["rejected"] for c in corruption), "corruption_total": len(corruption),
                      "primary": rec.get("primary_endpoint"), "seconds": record["seconds"]}, indent=1))
    for c in ck.checks:
        if not c["ok"]:
            print("FAILED:", c["name"], c["detail"], file=sys.stderr)


if __name__ == "__main__":
    main()
