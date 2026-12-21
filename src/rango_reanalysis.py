"""Re-scoring and paired reanalysis of the released Rango proof-search outputs.

The scoring rule, the combined-row rule and the tactic count follow
scripts/replicate.py in github.com/rkthomps/coq-modeling (MIT, commit 0fd949a),
reimplemented here so the analysis does not depend on the authors' environment.
"""
import hashlib
import json
import math
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

PKG = Path(__file__).resolve().parents[1]
RESULTS_DIR = Path(os.environ.get(
    "RANGO_RESULTS_DIR", PKG.parents[1] / "cache" / "src" / "coq-modeling" / "results"))
TIMEOUT = 600
KEY = ["project", "path", "line"]


def pinned_hashes():
    out = {}
    for line in (PKG / "environment" / "inputs.sha256").read_text().splitlines():
        digest, rel = line.split(None, 1)
        out[Path(rel).name] = digest
    return out


def verify_inputs(names):
    pins = pinned_hashes()
    bad = []
    for name in names:
        h = hashlib.sha256((RESULTS_DIR / name).read_bytes()).hexdigest()
        if pins.get(name) != h:
            bad.append(name)
    if bad:
        raise RuntimeError(f"input hash mismatch: {bad}")


def load(name):
    """One row per theorem, in file order, keyed like replicate.results_to_df."""
    with open(RESULTS_DIR / name) as f:
        data = json.load(f)
    rows = []
    for pos, r in enumerate(data["results"]):
        thm = r["thm"]
        t = r["time"]
        rows.append({
            "project": thm["project"]["dir_name"],
            "path": thm["path"],
            "line": thm["theorem_start_pos"]["line"],
            "pos": pos,
            "proof": r["proof"],
            "time": float("nan") if t is None else float(t),
        })
    df = pd.DataFrame(rows)
    df["proved"] = proved(df["proof"], df["time"])
    if df.duplicated(KEY).any():
        raise ValueError(f"{name}: duplicate (project, path, line) keys")
    return df


def proved(proof, time):
    # NaN < 600 is False, matching "time is not None and time < timeout"
    return proof.notna().to_numpy() & (time.to_numpy() < TIMEOUT)


def py_min(a, b):
    # Python's builtin min returns the first argument when the comparison is False, so NaN order matters
    return b if b < a else a


def joint(df1, df2):
    """create_joint_eval(normalize=False): outer merge, min time, either proved and time under the cap."""
    m = df1[KEY + ["proved", "time"]].merge(
        df2[KEY + ["proved", "time"]], on=KEY, how="outer", suffixes=("_1", "_2"))
    m["time"] = [py_min(a, b) for a, b in zip(m["time_1"], m["time_2"])]
    either = m["proved_1"].fillna(False).astype(bool) | m["proved_2"].fillna(False).astype(bool)
    m["proved"] = either & (m["time"] < TIMEOUT)
    return m


def restrict(df, keys_df):
    out = keys_df[KEY].merge(df, on=KEY, how="left", validate="one_to_one")
    if out["proved"].isna().any():
        raise ValueError("restriction key missing from the source file")
    return out


def by_project(df):
    return df.groupby("project")["proved"].agg(["sum", "count"]).sort_values("count", ascending=False)


def proof_length(s):
    s = s.replace("Proof.", "").replace("Qed.", "")
    return len(re.split(r"[.;]\s+", s.strip()))


def human_lengths(human_df):
    return human_df.assign(human_len=[proof_length(p) for p in human_df["proof"]])[KEY + ["human_len"]]


def fig5_bin(n):
    for lo, hi in ((1, 4), (5, 8), (9, 12), (13, 16), (17, 20)):
        if lo <= n <= hi:
            return f"{lo}-{hi}"
    return "21+"


def mcnemar_exact(b, c):
    """Two-sided exact McNemar p value from the discordant counts."""
    n = b + c
    if n == 0:
        return 1.0
    return float(min(1.0, 2 * stats.binom.cdf(min(b, c), n, 0.5)))


def sign_test(wins, losses):
    n = wins + losses
    if n == 0:
        return 1.0
    return float(stats.binomtest(wins, n, 0.5).pvalue)


def paired(a, b):
    """Pair two aligned 0/1 vectors: both, a only, b only, neither."""
    a = np.asarray(a, bool)
    b = np.asarray(b, bool)
    return {"both": int((a & b).sum()), "a_only": int((a & ~b).sum()),
            "b_only": int((~a & b).sum()), "neither": int((~a & ~b).sum())}


def file_cluster_bootstrap(cohort, columns, n_boot, seed):
    """Resample files with replacement inside each project; return replicate totals of each column.

    cohort: DataFrame with project, path and numeric columns. Projects are fixed strata, so the
    interval is conditional on these 12 projects; files are the resampling unit because theorems
    in one file share definitions and retrieved proofs.
    """
    rng = np.random.default_rng(seed)
    per_file = cohort.groupby(["project", "path"])[columns].sum()
    totals = np.zeros((n_boot, len(columns)), dtype=np.int64)
    for _, block in per_file.groupby(level="project"):
        # integer matmul skips BLAS, which raises spurious floating-point warnings on this machine
        vals = block.to_numpy(dtype=np.int64)
        nf = len(vals)
        draws = rng.integers(0, nf, size=(n_boot, nf))
        flat = (draws + nf * np.arange(n_boot)[:, None]).ravel()
        counts = np.bincount(flat, minlength=n_boot * nf).reshape(n_boot, nf)
        totals += counts @ vals
    return pd.DataFrame(totals.astype(float), columns=columns)


def percentile_ci(x, level=0.95):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    lo, hi = np.quantile(x, [(1 - level) / 2, 1 - (1 - level) / 2])
    return [float(lo), float(hi)]


def ratio(a, b):
    return a / b if b else math.nan
