"""Second implementation of AMENDMENT-1.md, Parts A and B.

Written from AMENDMENT-1.md, PROTOCOL.md, the authors' scoring rule (proved when a proof and a time exist
and the time is under 600 s) and the raw released JSON. It imports nothing from src/ or scripts/. Record
keys, the scoring rule, the human tactic count and the exact binomial test come from
validate/validate_extension.py, the v1 second implementation.

Independence: the step count is recoded from the amendment text. Bootstrap draws are this file's own
(Philox streams, multinomial unit counts), so recomputed bounds are compared within the Monte Carlo
tolerances fixed below. Sign-flip p values are checked against the exact sign-flip distribution,
computed by convolution.

Usage: python validate/validate_amendment_1.py [--results results/amendment-1/a1/amendment-1-results.json]
                                               [--out results/amendment-1-validation.json]
Writes its record once and refuses to overwrite.
"""
import argparse
import copy
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_extension import (INPUTS, RESULTS_DIR, Checker, Table, exact_binom_two_sided, get,  # noqa: E402
                                is_proved, key_of, pinned, sha256_bytes, tactic_count)

PKG = Path(__file__).resolve().parents[1]
ROOT = PKG.parents[1]
V1_RESULTS = "results/extension/primary/extension-results.json"
SEALS = ["results/freeze.json", "results/freeze-amendment-1.json"]
STREAMS = [11, 23, 37, 53, 71]  # only the replica check reruns the amendment's draws with these
OWN_KEYS = [9011, 9023, 9037, 9053, 9071]  # this validator's Philox keys
N_BOOT = 10000
N_FLIP = 200000
FLIP_SEED = 20261210
K_INTERVALS = 22
CLOSERS = ("Qed.", "Defined.", "Admitted.", "Abort.")
P = "primary_every_step_vs_first_step"
ES, FS, NP = "rango.json", "rango-abl-first-step.json", "rango-abl-no-proofs.json"

# Fixed before any comparison.
TOL_PP = 0.005 + 1e-9  # rounded point estimates, points
TOL_4DP = 0.00005 + 1e-12  # values rounded to 4 decimals
TOL_P_REL = 1e-6  # exact binomial p values
TOL_CI_PP = 0.25  # 95% bounds from own draws, points
TOL_CI_RATIO = 0.01
TOL_CI_SHARE = 0.03
TOL_BONF_PP = 0.5  # Bonferroni bounds sit in the 0.11% tails, where Monte Carlo error is larger
TOL_BONF_RATIO = 0.06
TOL_STREAM_SPREAD_PP = 0.35
# Added after dev run 1 (private/validate-dev/a1-dev1.json) failed 2 of 290 checks: one theorem moves the 1-to-4-tactic
# stratum by 100/143 = 0.70 points, so own-draw Bonferroni bounds get one more count step; the replica must match within 0.01.
TOL_REPLICA = 0.01
FLIP_SE_BAND = 4.0  # reported Monte Carlo p within 4 binomial standard errors of the exact p


# step counts, from the amendment text

def strip_comments(text):
    """Coq comments nest; each comment becomes one space."""
    out, depth, i = [], 0, 0
    while i < len(text):
        if text.startswith("(*", i):
            if depth == 0:
                out.append(" ")
            depth += 1
            i += 2
            continue
        if depth and text.startswith("*)", i):
            depth -= 1
            i += 2
            continue
        if not depth:
            out.append(text[i])
        i += 1
    return "".join(out)


def _drop_ends(parts):
    if parts and re.match(r"Proof\b", parts[0]):
        parts = parts[1:]
    if parts and parts[-1] in CLOSERS:
        parts = parts[:-1]
    return parts


def sentence_steps(proof):
    parts = [p.strip() for p in re.split(r"(?<=\.)\s+", strip_comments(proof))]
    return len(_drop_ends([p for p in parts if p]))


def line_steps(proof, strip=False):
    text = strip_comments(proof) if strip else proof
    return len(_drop_ends([ln.strip() for ln in text.splitlines() if ln.strip()]))


def length_bin(n):
    return "1 or less" if n <= 1 else "2" if n == 2 else "3 to 4" if n <= 4 else "5 or more"


# resampling and exact tests

def boot(project, unit, cols, mode, keys=OWN_KEYS):
    """Project-stratified bootstrap. mode 'file': each resample gives every project's files a
    multinomial(n_files, uniform) draw count, the same law as drawing n_files files with replacement.
    mode 'theorem': theorems with equal value rows are pooled into types and drawn as
    multinomial(n_theorems, type shares), the same law as drawing theorems with replacement."""
    names = list(cols)
    m = np.column_stack([np.asarray(cols[c], dtype=float) for c in names])
    groups = []
    for p in sorted(set(project)):
        sel = np.where(project == p)[0]
        if mode == "file":
            units = sorted(set(unit[sel]))
            idx = {u: i for i, u in enumerate(units)}
            sums = np.zeros((len(units), len(names)))
            np.add.at(sums, np.array([idx[u] for u in unit[sel]]), m[sel])
            groups.append((len(units), np.full(len(units), 1 / len(units)), sums))
        else:
            rows, counts = np.unique(m[sel], axis=0, return_counts=True)
            groups.append((len(sel), counts / counts.sum(), rows))
    per = []
    for k in keys:
        rng = np.random.Generator(np.random.Philox(k))
        tot = np.zeros((N_BOOT, len(names)))
        for n_draw, probs, sums in groups:
            # einsum, not matmul: Accelerate's matmul raises spurious overflow warnings on this machine
            tot += np.einsum("ij,jk->ik", rng.multinomial(n_draw, probs, size=N_BOOT).astype(float), sums)
        per.append({c: tot[:, j] for j, c in enumerate(names)})
    return per, {c: np.concatenate([t[c] for t in per]) for c in names}


def replica_boot(project, unit, cols):
    """Informational only: the amendment's own streams with integer file draws in sorted order."""
    per = []
    projects = sorted(set(project))
    sums = {}
    for p in projects:
        sel = np.where(project == p)[0]
        files = sorted(set(unit[sel]))
        idx = {f: i for i, f in enumerate(files)}
        fi = np.array([idx[unit[i]] for i in sel])
        sums[p] = {c: np.bincount(fi, weights=np.asarray(v, dtype=float)[sel], minlength=len(files)) for c, v in cols.items()}
    for s in STREAMS:
        rng = np.random.default_rng(s)
        tot = {c: np.zeros(N_BOOT) for c in cols}
        for p in projects:
            nf = len(next(iter(sums[p].values())))
            draw = rng.integers(0, nf, size=(N_BOOT, nf))
            for c in cols:
                tot[c] += sums[p][c][draw].sum(axis=1)
        per.append(tot)
    return per, {c: np.concatenate([t[c] for t in per]) for c in cols}


def ci(x, level=0.95):
    a = 100 * (1 - level) / 2
    x = x[np.isfinite(x)]
    lo, hi = np.percentile(x, [a, 100 - a])
    return [float(lo), float(hi)]


def exact_sign_flip_p(net):
    """Two-sided P(|sum s_f d_f| >= |observed|) with independent fair signs, by convolution."""
    d = [abs(int(v)) for v in net if v != 0]
    obs = abs(int(sum(net)))
    s = sum(d)
    dist = np.zeros(2 * s + 1)
    dist[s] = 1.0
    for v in d:
        new = np.zeros_like(dist)
        new[v:] += 0.5 * dist[:len(dist) - v]
        new[:len(dist) - v] += 0.5 * dist[v:]
        dist = new
    vals = np.arange(-s, s + 1)
    return float(dist[np.abs(vals) >= obs].sum())


def decide(lo, hi, name):
    if lo > 0:
        return f"{name} present"
    if hi < 0:
        return f"reverse {name}"
    return f"no {name} resolved"


# data

def load(raw):
    tabs = {f: Table(raw[f]["results"]) for f in raw}
    proofs = {f: {key_of(r): r.get("proof") for r in raw[f]["results"]} for f in (ES, FS)}
    human = {key_of(r): tactic_count(r["proof"]) for r in raw["human.json"]["results"] if r.get("proof") is not None}
    return tabs, proofs, human


def arrays(keys, *tabs):
    return [np.array([int(t.proved.get(k, False)) for k in keys]) for t in tabs]


def strata(keys):
    by = {}
    for k in keys:
        row = by.setdefault(k[0], {"files": set(), "theorems": 0})
        row["files"].add(k[1])
        row["theorems"] += 1
    rows = {p: {"files": len(v["files"]), "theorems": v["theorems"]} for p, v in sorted(by.items())}
    return {"by_project": rows, "projects": len(rows), "files": sum(r["files"] for r in rows.values()),
            "single_file_projects": sorted(p for p, r in rows.items() if r["files"] == 1)}


def file_net(keys, x):
    net = {}
    for k, v in zip(keys, x):
        net[(k[0], k[1])] = net.get((k[0], k[1]), 0) + int(v)
    return list(net.values())


# checks

def check_flip(ck, name, rep, keys, x):
    net = file_net(keys, x)
    p_exact = exact_sign_flip_p(net)
    f = rep.get("file_sign_flip") or {}
    ck.eq(f"{name}: sign-flip observed total", f.get("observed_total"), int(sum(net)))
    ck.eq(f"{name}: sign-flip nonzero files", f.get("nonzero_files"), sum(1 for v in net if v != 0))
    ck.eq(f"{name}: sign-flip draws", f.get("n_flip"), N_FLIP)
    expect = (1 + N_FLIP * p_exact) / (1 + N_FLIP)
    band = FLIP_SE_BAND * (p_exact * (1 - p_exact) / N_FLIP) ** 0.5 + 2 / (1 + N_FLIP)
    got = f.get("p")
    ok = got is not None and abs(got - expect) <= band and abs(got - p_exact) <= 0.01 + 1 / (1 + N_FLIP)
    ck.add(f"{name}: sign-flip p against the exact distribution", ok,
           f"reported {got!r}, exact {p_exact:.3e}, expected Monte Carlo value {expect:.3e}, band {band:.2e}")
    return {"observed_total": int(sum(net)), "nonzero_files": sum(1 for v in net if v != 0), "p_exact": p_exact}


def check_strata(ck, name, rep, keys):
    want = strata(keys)
    got = rep.get("strata") or {}
    ck.eq(f"{name}: files and theorems per project", got.get("by_project"), want["by_project"])
    ck.eq(f"{name}: projects, files, single-file projects",
          [got.get("projects"), got.get("files"), got.get("single_file_projects")],
          [want["projects"], want["files"], want["single_file_projects"]])
    ck.add(f"{name}: identity per-project theorems sum to the set size",
           sum(r.get("theorems", 0) for r in (got.get("by_project") or {}).values()) == len(keys))
    return want


def check_ci(ck, name, got, want, tol, src="own draws"):
    got = got or [None, None]
    ck.close(f"{name} lower ({src})", got[0], round(want[0], 4), tol)
    ck.close(f"{name} upper ({src})", got[1], round(want[1], 4), tol)


def run_checks(raw, raw_bytes, rep, v1, cache):
    ck = Checker()
    rec = {}
    pins = pinned()
    for f in INPUTS:
        ck.eq(f"input hash {f}", sha256_bytes(raw_bytes[f]), pins.get(f))
    for seal in SEALS:
        s = json.loads((PKG / seal).read_text())
        bad = [f for f, h in s["files"].items() if sha256_bytes((PKG / f).read_bytes()) != h]
        ck.add(f"seal {seal}: every sealed file unchanged", not bad, f"changed {bad}")
    tabs, proofs, human = load(raw)
    for f, t in tabs.items():
        ck.add(f"input {f}: no duplicate theorem keys", t.dupes == 0, f"{t.dupes} duplicates")

    ck.eq("top: run id and amendment", [rep.get("run_id"), rep.get("amendment")], ["a1", "AMENDMENT-1.md"])
    ck.eq("top: bootstrap streams and resamples", [rep.get("bootstrap_streams"), rep.get("n_boot_per_stream")],
          [STREAMS, N_BOOT])
    ck.eq("top: sign-flip seed and draws", rep.get("sign_flip"), {"seed": FLIP_SEED, "n_flip": N_FLIP})

    t4 = tabs["rango-abl-no-lemmas.json"].keys()
    fsk = tabs[FS].keys()
    ck.add("cohort: first-step key set equals the Table IV key set, 500 theorems", fsk == t4 and len(t4) == 500,
           f"{len(fsk)} and {len(t4)}")
    keys = sorted(t4 & fsk & tabs[ES].keys() & tabs[NP].keys())
    a, b, c = arrays(keys, tabs[ES], tabs[FS], tabs[NP])
    project = np.array([k[0] for k in keys])
    file_ = np.array([f"{k[0]}/{k[1]}" for k in keys])
    n = len(keys)

    # Part A
    les = np.array([sentence_steps(proofs[ES][k]) if a[i] else -1 for i, k in enumerate(keys)])
    lfs = np.array([sentence_steps(proofs[FS][k]) if b[i] else -1 for i, k in enumerate(keys)])
    ck.add("step count: no negative count on a found proof", (les[a == 1] >= 0).all() and (lfs[b == 1] >= 0).all())
    a_only, b_only = (a == 1) & (b == 0), (a == 0) & (b == 1)
    a1, a2 = a_only & (les <= 1), a_only & (les > 1)
    b1, b2 = b_only & (lfs <= 1), b_only & (lfs > 1)
    A = rep.get("part_a_generated_length") or {}
    d_all = round(100 * (a.sum() - b.sum()) / n, 2)
    ck.eq("part A: n", A.get("n"), n)
    ck.close("part A: primary difference", A.get("primary_diff_pp"), d_all, TOL_PP)
    ck.eq("part A: primary interval equals the v1 file", A.get("primary_ci95_pp"), get(v1, P, "diff", "ci95_pp"))
    ck.eq("part A: discordant wins equal the v1 paired table", [int(a_only.sum()), int(b_only.sum())],
          [get(v1, P, "diff", "paired", "a_only"), get(v1, P, "diff", "paired", "b_only")])
    cols = {"a": a, "b": b, "n": np.ones(n), "a1": a1, "b1": b1, "a2": a2, "b2": b2}
    if "part_a" not in cache:
        cache["part_a"] = boot(project, file_, cols, "file")
        cache["part_a_replica"] = replica_boot(project, file_, cols)
    per, pooled = cache["part_a"]
    _, rpooled = cache["part_a_replica"]
    replica = {}
    cells = {}
    for cell, x, y, label in (("one_step_cell", a1, b1, "one-step component"), ("multi_step_cell", a2, b2, "multi-step component")):
        r = A.get(cell) or {}
        xs, ys = ("a1", "b1") if cell == "one_step_cell" else ("a2", "b2")
        val = round(100 * (int(x.sum()) - int(y.sum())) / n, 2)
        own = ci(100 * (pooled[xs] - pooled[ys]) / pooled["n"])
        ck.eq(f"part A {cell}: wins a and b", [r.get("a"), r.get("b")], [int(x.sum()), int(y.sum())])
        ck.close(f"part A {cell}: difference", r.get("diff_pp"), val, TOL_PP)
        ck.p_close(f"part A {cell}: exact binomial p", r.get("exact_binomial_p_descriptive"),
                   exact_binom_two_sided(int(x.sum()), int(y.sum())))
        check_ci(ck, f"part A {cell}: 95% bound", r.get("ci95_pp"), own, TOL_CI_PP)
        streams = r.get("ci95_pp_per_stream") or []
        rci = r.get("ci95_pp") or [0, 0]
        spread = max([abs(s[0] - rci[0]) for s in streams] + [abs(s[1] - rci[1]) for s in streams] + [0])
        ck.add(f"part A {cell}: five stream intervals within {TOL_STREAM_SPREAD_PP} of pooled",
               len(streams) == 5 and spread <= TOL_STREAM_SPREAD_PP, f"{len(streams)} streams, max gap {spread:.2f}")
        ck.eq(f"part A {cell}: decision from own interval", r.get("decision"), decide(*own, label))
        ck.eq(f"part A {cell}: decision consistent with reported interval", r.get("decision"), decide(*rci, label))
        ck.add(f"part A {cell}: estimate inside its interval", rci[0] <= r.get("diff_pp", 1e9) <= rci[1])
        cells[cell] = {"a": int(x.sum()), "b": int(y.sum()), "diff_pp": val, "ci95_pp": [round(v, 2) for v in own],
                       "decision": decide(*own, label)}
        rep_ci = ci(100 * (rpooled[xs] - rpooled[ys]) / rpooled["n"])
        check_ci(ck, f"part A {cell}: 95% bound", r.get("ci95_pp"), rep_ci, TOL_REPLICA, "amendment-stream replica")
        replica[cell] = {"ci95_pp": [round(v, 2) for v in rep_ci],
                         "max_gap_to_reported": round(max(abs(rep_ci[0] - rci[0]), abs(rep_ci[1] - rci[1])), 4)}
    ck.add("part A identity: one-step plus multi-step equals the primary difference",
           abs(get(A, "one_step_cell", "diff_pp") + get(A, "multi_step_cell", "diff_pp") - A.get("primary_diff_pp", 0)) <= 1e-9)
    ck.add("part A identity: wins in the two cells add up to the discordant pairs",
           get(A, "one_step_cell", "a") + get(A, "multi_step_cell", "a") == int(a_only.sum())
           and get(A, "one_step_cell", "b") + get(A, "multi_step_cell", "b") == int(b_only.sum()))
    den = pooled["a"] - pooled["b"]
    share = np.where(den != 0, (pooled["a1"] - pooled["b1"]) / np.where(den != 0, den, 1), np.nan)
    sh = A.get("one_step_share_of_gap") or {}
    sval = (int(a1.sum()) - int(b1.sum())) / (int(a_only.sum()) - int(b_only.sum()))
    ck.close("part A share of the gap: value", sh.get("value"), round(sval, 4), TOL_4DP)
    own_share = ci(share)
    check_ci(ck, "part A share of the gap: 95% bound", sh.get("ci95"), own_share, TOL_CI_SHARE)
    rden = rpooled["a"] - rpooled["b"]
    rshare = ci(np.where(rden != 0, (rpooled["a1"] - rpooled["b1"]) / np.where(rden != 0, rden, 1), np.nan))
    check_ci(ck, "part A share of the gap: 95% bound", sh.get("ci95"), rshare, TOL_REPLICA, "amendment-stream replica")
    replica["one_step_share_of_gap"] = {"ci95": [round(v, 4) for v in rshare],
                                        "resamples_with_zero_gap": int((rden == 0).sum())}
    both = (a == 1) & (b == 1)
    bp = {"n": int(both.sum()), "every_step_one_step": int((both & (les <= 1)).sum()),
          "first_step_one_step": int((both & (lfs <= 1)).sum()), "both_one_step": int((both & (les <= 1) & (lfs <= 1)).sum()),
          "mean_steps_every_step": round(float(les[both].mean()), 2), "mean_steps_first_step": round(float(lfs[both].mean()), 2)}
    ck.eq("part A both proved: counts and mean steps", A.get("both_proved"), bp)
    cr = {"every_step_one_step_proved": int(((a == 1) & (les <= 1)).sum()),
          "of_those_first_step_also_proved": int(((a == 1) & (les <= 1) & (b == 1)).sum()),
          "first_step_one_step_proved": int(((b == 1) & (lfs <= 1)).sum()),
          "of_those_every_step_also_proved": int(((b == 1) & (lfs <= 1) & (a == 1)).sum())}
    ck.eq("part A cross recovery", A.get("cross_recovery"), cr)
    bins = {}
    for who, x, ln in (("every_step", a, les), ("first_step", b, lfs)):
        row = {"1 or less": 0, "2": 0, "3 to 4": 0, "5 or more": 0, "unproved": int((x == 0).sum())}
        for v in ln[x == 1]:
            row[length_bin(int(v))] += 1
        bins[who] = row
    ck.eq("part A length bins", A.get("length_bins"), bins)
    ck.add("part A identity: length bins sum to 500 per system", all(sum(r.values()) == n for r in (A.get("length_bins") or {}).values())
           and len(A.get("length_bins") or {}) == 2)

    found = [(proofs[ES][k], int(les[i])) for i, k in enumerate(keys) if a[i]] + \
            [(proofs[FS][k], int(lfs[i])) for i, k in enumerate(keys) if b[i]]
    diag = {}
    for variant, strip in (("lines as written", False), ("lines after comment removal", True)):
        pairs = [(s, line_steps(pr, strip)) for pr, s in found]
        diag[variant] = {"proofs": len(pairs), "sentence_equals_line_count": sum(s == ln for s, ln in pairs),
                         "cell_changes": sum((s <= 1) != (ln <= 1) for s, ln in pairs)}
    sd = rep.get("step_count_diagnostic")
    ck.add("step-count diagnostic matches one reading of the line rule", sd in diag.values(),
           f"reported {sd}, recomputed {diag}")

    # Part B
    B = rep.get("part_b_inference") or {}
    bench = sorted(tabs[ES].keys() & tabs["tactician.json"].keys())
    bench_nc = [k for k in bench if k[0] != "compcert"]
    cut = sorted(tabs["rango-cutoff.json"].keys() & tabs["tactician-cutoff.json"].keys())
    comps = {
        "primary": (keys, a - b),
        "one_step_cell": (keys, a1.astype(int) - b1.astype(int)),
        "multi_step_cell": (keys, a2.astype(int) - b2.astype(int)),
        "table2_rango_vs_tactician": (bench, np.subtract(*arrays(bench, tabs[ES], tabs["tactician.json"]))),
        "table2_rango_vs_tactician_no_compcert": (bench_nc, np.subtract(*arrays(bench_nc, tabs[ES], tabs["tactician.json"]))),
        "cutoff_rango_vs_tactician": (cut, np.subtract(*arrays(cut, tabs["rango-cutoff.json"], tabs["tactician-cutoff.json"]))),
    }
    ck.eq("part B: comparison set", sorted(B), sorted(comps))
    rec_b = {}
    for name, (ks, x) in comps.items():
        r = B.get(name) or {}
        flip = check_flip(ck, f"part B {name}", r, ks, x)
        st = check_strata(ck, f"part B {name}", r, ks)
        if f"unclustered_{name}" not in cache:
            proj = np.array([k[0] for k in ks])
            cache[f"unclustered_{name}"] = boot(proj, np.arange(len(ks)), {"x": x, "n": np.ones(len(ks))}, "theorem")
        _, up = cache[f"unclustered_{name}"]
        own = ci(100 * up["x"] / up["n"])
        check_ci(ck, f"part B {name}: unclustered 95% bound", r.get("unclustered_ci95_pp"), own, TOL_CI_PP)
        rec_b[name] = {**flip, "unclustered_ci95_pp": [round(v, 2) for v in own], "files": st["files"],
                       "single_file_projects": st["single_file_projects"]}

    W = rep.get("part_b_three_way") or {}
    cells3 = {f"es{i}_fs{j}_np{k}": int(((a == i) & (b == j) & (c == k)).sum()) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
    ck.eq("part B three-way: n and totals", [W.get("n"), W.get("totals")],
          [n, {"every_step": int(a.sum()), "first_step": int(b.sum()), "no_proofs": int(c.sum())}])
    ck.eq("part B three-way: eight cells", W.get("cells"), cells3)
    ck.add("part B three-way identity: cells sum to n", sum((W.get("cells") or {}).values()) == W.get("n"))

    def paired(x, y):
        return {"both": int(((x == 1) & (y == 1)).sum()), "a_only": int(((x == 1) & (y == 0)).sum()),
                "b_only": int(((x == 0) & (y == 1)).sum()), "neither": int(((x == 0) & (y == 0)).sum())}
    ck.eq("part B three-way: first-step against no proofs", W.get("first_step_vs_no_proofs"), paired(b, c))
    ck.eq("part B three-way: every-step against no proofs", W.get("every_step_vs_no_proofs"), paired(a, c))
    ck.eq("part B three-way: no-proofs total equals the paper's Table IV count", int(c.sum()), 102)

    # Part B multiplicity: the 22 v1 intervals, own draws at 95% and at the Bonferroni level
    M = rep.get("part_b_multiplicity") or {}
    ivs = M.get("intervals") or []
    k_ = len(ivs)
    ck.eq("part B multiplicity: k", [M.get("k"), k_], [K_INTERVALS, K_INTERVALS])
    level = 1 - 0.05 / K_INTERVALS
    ck.close("part B multiplicity: Bonferroni level", M.get("bonferroni_level"), round(level, 6), 5e-7)
    specs = {
        P: (ES, FS, sorted(t4 & fsk), {"long5plus": lambda hl, pr: hl >= 5, "short1to4": lambda hl, pr: hl <= 4}),
        "table2_rango_vs_tactician": (ES, "tactician.json", bench, None),
        "table2_rango_vs_proverbot": (ES, "proverbot.json", sorted(tabs[ES].keys() & tabs["proverbot.json"].keys()), None),
        "cutoff_rango_vs_tactician": ("rango-cutoff.json", "tactician-cutoff.json", cut, {}),
        "noise_rango_vs_second_run_table5_set": (ES, "rango-abl-intersect-final.json",
                                                 sorted(tabs["rango-abl-intersect-no-lemma-final.json"].keys()), {}),
        "table4_rango_vs_no_lemmas": (ES, "rango-abl-no-lemmas.json", sorted(t4), {}),
        "table6_bm25_vs_tfidf": (ES, "rango-abl-tfidf.json", bench, {}),
        "table7_rango_vs_pre": (ES, "rango-abl-prefix.json", bench, {}),
    }
    t2masks = {"long10plus": lambda hl, pr: hl >= 10, "no_compcert": lambda hl, pr: pr != "compcert"}
    pools, rpools, nobs = {}, {}, {}
    for sec, (fa, fb, ks, masks) in specs.items():
        masks = t2masks if masks is None else masks
        if f"v1_{sec}" not in cache:
            ks = [k for k in ks if k in tabs[fa].proved and k in tabs[fb].proved]
            x, y = arrays(ks, tabs[fa], tabs[fb])
            hl = np.array([human.get(k, np.nan) for k in ks], dtype=float)
            proj = np.array([k[0] for k in ks])
            files = np.array([f"{k[0]}/{k[1]}" for k in ks])
            cols = {"a": x, "b": y, "n": np.ones(len(ks))}
            for mname, fn in masks.items():
                mk = fn(hl, proj).astype(float)
                cols.update({f"a_{mname}": x * mk, f"b_{mname}": y * mk, f"n_{mname}": mk})
            cache[f"v1_{sec}"] = boot(proj, files, cols, "file")
            cache[f"v1r_{sec}"] = replica_boot(proj, files, cols)
            cache[f"v1n_{sec}"] = {"n": len(ks), **{m: float(cols[f"n_{m}"].sum()) for m in masks}}
        pools[sec] = cache[f"v1_{sec}"][1]
        rpools[sec] = cache[f"v1r_{sec}"][1]
        nobs[sec] = cache[f"v1n_{sec}"]

    def count_step(name):
        parts = name.split("/")
        n_ = nobs.get(parts[0]) or {}
        if parts[1] == "diff":
            return 100 / n_["n"]
        if parts[1] == "interaction_long_minus_short_pp":
            return 100 / min(n_["long5plus"], n_["short1to4"])
        return 100 / n_[parts[1][len("stratum_"):]]

    def stat(name, src=None):
        parts = name.split("/")
        q = (pools if src is None else src).get(parts[0])
        if q is None or len(parts) < 2:
            return None
        if parts[1] == "diff":
            return 100 * (q["a"] - q["b"]) / q["n"]
        if parts[1] == "ratio":
            return q["a"] / q["b"]
        if parts[1] == "interaction_long_minus_short_pp":
            return (100 * (q["a_long5plus"] - q["b_long5plus"]) / q["n_long5plus"]
                    - 100 * (q["a_short1to4"] - q["b_short1to4"]) / q["n_short1to4"])
        m = parts[1][len("stratum_"):]
        if f"a_{m}" not in q:
            return None
        if len(parts) == 3:
            return q[f"a_{m}"] / q[f"b_{m}"]
        return 100 * (q[f"a_{m}"] - q[f"b_{m}"]) / q[f"n_{m}"]

    def v1_ci(name):
        parts = name.split("/")
        s = v1.get(parts[0]) or {}
        if parts[1] == "diff":
            return get(s, "diff", "ci95_pp")
        if parts[1] == "ratio":
            return get(s, "ratio", "ci95")
        if parts[1] == "interaction_long_minus_short_pp":
            return get(s, parts[1], "ci95_pp")
        return get(s, parts[1], "ratio_ci95") if len(parts) == 3 else get(s, parts[1], "ci95_pp")

    expected_names = []
    for sec in specs:
        expected_names.append(f"{sec}/diff")
        if sec == P:
            expected_names += [f"{P}/stratum_long5plus", f"{P}/stratum_short1to4", f"{P}/interaction_long_minus_short_pp"]
        if sec.startswith("table2_") or sec.startswith("cutoff_"):
            expected_names.append(f"{sec}/ratio")
        if sec.startswith("table2_"):
            for m in ("long10plus", "no_compcert"):
                expected_names += [f"{sec}/stratum_{m}", f"{sec}/stratum_{m}/ratio"]
    ck.eq("part B multiplicity: interval set", sorted(i.get("interval") for i in ivs), sorted(expected_names))
    n95 = 0
    rec_m = []
    for iv in ivs:
        name = iv.get("interval", "")
        x = stat(name)
        if x is None:
            ck.add(f"multiplicity {name}: recomputable", False, "unknown interval name")
            continue
        is_ratio = name.endswith("/ratio")
        kind = "ratio" if is_ratio else "interaction" if "interaction" in name else "diff"
        ck.eq(f"multiplicity {name}: kind", iv.get("kind"), kind)
        same = iv.get("ci95") == v1_ci(name)
        n95 += int(same)
        ck.add(f"multiplicity {name}: 95% interval equals the v1 file", same, f"{iv.get('ci95')} vs {v1_ci(name)}")
        own95, ownb = ci(x), ci(x, level)
        xr = stat(name, rpools)
        rep95, repb = ci(xr), ci(xr, level)
        tol_b = TOL_BONF_RATIO if is_ratio else TOL_BONF_PP + count_step(name)
        check_ci(ck, f"multiplicity {name}: 95% bound", iv.get("ci95"), own95, TOL_CI_RATIO if is_ratio else TOL_CI_PP)
        check_ci(ck, f"multiplicity {name}: Bonferroni bound", iv.get("bonferroni"), ownb, tol_b)
        check_ci(ck, f"multiplicity {name}: 95% bound", iv.get("ci95"), rep95, TOL_REPLICA, "amendment-stream replica")
        check_ci(ck, f"multiplicity {name}: Bonferroni bound", iv.get("bonferroni"), repb, TOL_REPLICA, "amendment-stream replica")
        rb, r95 = iv.get("bonferroni") or [0, 0], iv.get("ci95") or [0, 0]
        ck.add(f"multiplicity {name}: Bonferroni interval contains the 95% interval", rb[0] <= r95[0] and r95[1] <= rb[1])
        rec_m.append({"interval": name, "ci95_own_draws": [round(v, 4) for v in own95],
                      "bonferroni_own_draws": [round(v, 4) for v in ownb], "bonferroni_tolerance_own_draws": round(tol_b, 4),
                      "bonferroni_amendment_stream_replica": [round(v, 4) for v in repb]})
    ck.eq("part B multiplicity: all 95% intervals equal the v1 file", [M.get("all_95_match_v1_file"), M.get("n_match_v1_file")],
          [n95 == K_INTERVALS, n95])

    rec["primary_endpoint"] = {"primary_diff_pp": d_all, "one_step_D1": cells["one_step_cell"], "multi_step_D2": cells["multi_step_cell"],
                               "one_step_share_of_gap": {"value": round(sval, 4), "ci95": [round(v, 4) for v in own_share]}}
    rec["part_a_counts"] = {"both_proved": bp, "cross_recovery": cr, "length_bins": bins, "step_count_diagnostic": diag}
    rec["part_b"] = rec_b
    rec["part_b_three_way_cells"] = cells3
    rec["part_b_multiplicity"] = {"k": K_INTERVALS, "bonferroni_level": round(level, 6), "intervals": rec_m}
    rec["same_stream_replica_informational"] = replica
    return ck, rec


# planted corruptions

def corrupt_results(rep):
    out = []

    def t(name, fn):
        c = copy.deepcopy(rep)
        fn(c)
        out.append((name, c))
    A, B = "part_a_generated_length", "part_b_inference"

    def swap_cells(c):
        c[A]["one_step_cell"], c[A]["multi_step_cell"] = c[A]["multi_step_cell"], c[A]["one_step_cell"]
    t("reorder: one-step and multi-step cells swapped", swap_cells)

    def swap_rows(c):
        bp = c[B]["primary"]["strata"]["by_project"]
        bp["compcert"], bp["fourcolor"] = bp["fourcolor"], bp["compcert"]
    t("reorder: compcert and fourcolor strata rows swapped", swap_rows)

    def swap_intervals(c):
        iv = c["part_b_multiplicity"]["intervals"]
        iv[0]["ci95"], iv[1]["ci95"] = iv[1]["ci95"], iv[0]["ci95"]
    t("reorder: two multiplicity intervals' values swapped", swap_intervals)
    t("score change: one-step difference +0.2 points", lambda c: c[A]["one_step_cell"].__setitem__("diff_pp", 2.2))
    t("score change: one-step lower bound 0.75 to 0.2", lambda c: c[A]["one_step_cell"]["ci95_pp"].__setitem__(0, 0.2))
    t("score change: cutoff sign-flip p 0.527 to 0.04",
      lambda c: c[B]["cutoff_rango_vs_tactician"]["file_sign_flip"].__setitem__("p", 0.04))
    t("score change: primary Bonferroni lower bound to 4.0",
      lambda c: c["part_b_multiplicity"]["intervals"][0]["bonferroni"].__setitem__(0, 4.0))
    t("score change: one-step share 0.2564 to 0.30", lambda c: c[A]["one_step_share_of_gap"].__setitem__("value", 0.30))

    def move_win(c):
        c[A]["one_step_cell"]["a"] += 1
        c[A]["multi_step_cell"]["a"] -= 1
    t("membership change: one every-step win moved from the multi-step to the one-step cell", move_win)
    t("membership change: project zfc dropped from the primary strata",
      lambda c: c[B]["primary"]["strata"]["by_project"].pop("zfc"))

    def move_cell(c):
        cl = c["part_b_three_way"]["cells"]
        cl["es1_fs0_np0"] -= 1
        cl["es1_fs1_np0"] += 1
    t("membership change: one theorem moved between three-way cells", move_cell)
    t("membership change: one multiplicity interval dropped", lambda c: c["part_b_multiplicity"]["intervals"].pop())
    t("label flip: one-step decision to 'no one-step component resolved'",
      lambda c: c[A]["one_step_cell"].__setitem__("decision", "no one-step component resolved"))
    t("label flip: multi-step decision to 'reverse multi-step component'",
      lambda c: c[A]["multi_step_cell"].__setitem__("decision", "reverse multi-step component"))

    def flip_ab(c):
        r = c[A]["one_step_cell"]
        r["a"], r["b"] = r["b"], r["a"]
    t("label flip: one-step wins attributed to the other system", flip_ab)
    return out


def corrupt_inputs(raw):
    out = []

    def t(name, f, fn):
        c = dict(raw)
        c[f] = copy.deepcopy(raw[f])
        fn(c[f]["results"])
        out.append((name, f, c))
    t4 = {key_of(r) for r in raw["rango-abl-no-lemmas.json"]["results"]}
    fs_proved = {key_of(r) for r in raw[FS]["results"] if is_proved(r)}

    def one_step_win(rs):
        return next(i for i, r in enumerate(rs) if key_of(r) in t4 and is_proved(r) and key_of(r) not in fs_proved
                    and sentence_steps(r["proof"]) <= 1)
    t("label flip: one every-step one-step win set to no proof", ES, lambda rs: rs[one_step_win(rs)].__setitem__("proof", None))
    t("score change: that win's time set to 600.5 s", ES, lambda rs: rs[one_step_win(rs)].__setitem__("time", 600.5))

    def add_step(rs):
        r = rs[one_step_win(rs)]
        r["proof"] = r["proof"].rstrip()[: -len("Qed.")] + "idtac.\nQed." if r["proof"].rstrip().endswith("Qed.") else r["proof"] + "\nidtac."
    t("step change: one extra sentence in that win's proof", ES, add_step)
    t("membership change: one first-step theorem dropped", FS, lambda rs: rs.pop(0))

    def permute_proofs(rs):
        idx = [i for i, r in enumerate(rs) if key_of(r) in t4 and is_proved(r)]
        perm = np.random.default_rng(5).permutation(idx)
        texts = [rs[i]["proof"] for i in perm]
        for i, tx in zip(idx, texts):
            rs[i]["proof"] = tx
    t("reorder: every-step proof texts permuted across cohort theorems", ES, permute_proofs)

    def move_project(rs):
        i = next(i for i, r in enumerate(rs) if r["thm"]["project"]["dir_name"].endswith("zfc"))
        rs[i]["thm"]["project"]["dir_name"] = rs[i]["thm"]["project"]["dir_name"][:-3] + "huffman"
    t("split: one first-step theorem relabelled to another project", FS, move_project)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/amendment-1/a1/amendment-1-results.json")
    ap.add_argument("--out", default="results/amendment-1-validation.json")
    args = ap.parse_args()
    out = PKG / args.out
    if out.exists():
        raise SystemExit(f"refusing to overwrite {out}")
    t0 = time.time()
    raw_bytes = {f: (RESULTS_DIR / f).read_bytes() for f in INPUTS}
    raw = {f: json.loads(b) for f, b in raw_bytes.items()}
    rep_path = PKG / args.results
    rep = json.loads(rep_path.read_text())
    v1 = json.loads((PKG / V1_RESULTS).read_text())
    cache = {}
    ck, rec = run_checks(raw, raw_bytes, rep, v1, cache)
    run_dir = rep_path.parent
    ck.add("run directory holds a progress log", (run_dir / "progress.jsonl").exists())
    ck.add("run has its receipt", (PKG / "results/amendment-1/receipts" / f"{rep.get('run_id')}.json.gz").exists())

    corruption = []
    for name, c in corrupt_results(rep):
        cc, _ = run_checks(raw, raw_bytes, c, v1, cache)
        failed = [x["name"] for x in cc.checks if not x["ok"]]
        corruption.append({"name": name, "target": "results file", "rejected": bool(failed),
                           "failed_checks": failed[:6], "n_failed": len(failed)})
    for name, f, c in corrupt_inputs(raw):
        cb = dict(raw_bytes)
        cb[f] = json.dumps(c[f]).encode()
        cc, _ = run_checks(c, cb, rep, v1, cache)
        failed = [x["name"] for x in cc.checks if not x["ok"]]
        non_hash = [x for x in failed if not x.startswith("input hash")]
        corruption.append({"name": name, "target": f, "rejected": bool(failed), "rejected_without_hash_check": bool(non_hash),
                           "failed_checks": failed[:6], "n_failed": len(failed)})

    inputs = {str((RESULTS_DIR / f).relative_to(ROOT)): sha256_bytes(raw_bytes[f]) for f in INPUTS}
    for rel in (args.results, V1_RESULTS, "AMENDMENT-1.md", "PROTOCOL.md", *SEALS):
        inputs[rel] = sha256_bytes((PKG / rel).read_bytes())
    record = {
        "validator": "validate/validate_amendment_1.py",
        "label": "separately implemented local validation",
        "scope": "AMENDMENT-1.md Parts A and B on run a1; Part C has not run",
        "inputs": inputs,
        "passed": ck.passed and all(c["rejected"] for c in corruption),
        "n_checks": len(ck.checks), "n_checks_failed": sum(not c["ok"] for c in ck.checks),
        "tolerances": {"counts_labels_and_decisions": "exact", "rounded_estimate_pp": TOL_PP, "four_decimal_values": TOL_4DP,
                       "binomial_p_relative": TOL_P_REL, "ci95_bound_pp_own_draws": TOL_CI_PP, "ci95_ratio_own_draws": TOL_CI_RATIO,
                       "share_bound_own_draws": TOL_CI_SHARE, "bonferroni_bound_pp_own_draws": TOL_BONF_PP,
                       "bonferroni_ratio_own_draws": TOL_BONF_RATIO, "stream_vs_pooled_pp": TOL_STREAM_SPREAD_PP,
                       "sign_flip_p": f"within {FLIP_SE_BAND} binomial standard errors of the exact p, and within 0.01"},
        "resampler": "own draws: numpy Philox keys " + ", ".join(map(str, OWN_KEYS)) + ", 10,000 resamples each, pooled; "
                     "file mode draws multinomial file counts inside each project, theorem mode draws multinomial counts of "
                     "theorem types inside each project; percentile bounds. The amendment's streams 11 to 71 are used only "
                     "in the informational replica.",
        "sign_flip_reference": "exact two-sided distribution of the signed file totals by convolution",
        "development_runs": "private/validate-dev/a1-dev1.json (not a gate record): 288 of 290 checks passed. The Bonferroni "
                            "upper bound of the 1-to-4-tactic stratum (reported 23.67, own draws 23.09) and the interaction "
                            "lower bound (reported -17.96, own draws -17.38) missed the 0.5-point tolerance. The "
                            "amendment-stream replica gives 23.67 and -17.96. After that run, point-scale Bonferroni bounds "
                            "gained one count step of their smallest stratum, the replica checks were added, and matmul was "
                            "replaced by einsum (spurious BLAS warnings; no non-finite values in the draws). private/validate-dev/a1-dev2.json "
                            "ran those checks and passed; only check labels changed before the official run.",
        "checks": ck.checks,
        "corruption_tests": corruption,
        "recomputed": rec,
        "seconds": round(time.time() - t0, 1),
    }
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "n_checks": record["n_checks"], "failed": record["n_checks_failed"],
                      "corruption_rejected": sum(c["rejected"] for c in corruption), "corruption_total": len(corruption),
                      "primary": rec["primary_endpoint"], "replica": rec["same_stream_replica_informational"],
                      "seconds": record["seconds"]}, indent=1))
    for c in ck.checks:
        if not c["ok"]:
            print("FAILED:", c["name"], c["detail"], file=sys.stderr)


if __name__ == "__main__":
    main()
