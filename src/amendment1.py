"""Amendment 1 analyses: generated-proof-length decomposition, file-level sign-flip test, unclustered intervals."""
import re

import numpy as np
import pandas as pd

import rango_reanalysis as rr

OPENER = re.compile(r"^Proof\b")
CLOSER = re.compile(r"^(Qed|Defined|Admitted|Abort)\.$")
COMMENT = re.compile(r"\(\*.*?\*\)", re.S)


def sentences(proof):
    text = COMMENT.sub(" ", proof).strip()
    return [p.strip() for p in re.split(r"(?<=\.)\s+", text) if p.strip()]


def _trim(items):
    if items and OPENER.match(items[0]):
        items = items[1:]
    if items and CLOSER.match(items[-1]):
        items = items[:-1]
    return items


def generated_steps(proof):
    """Tactic sentences in a found proof, without the opening Proof sentence and the closing Qed."""
    return len(_trim(sentences(proof)))


def line_steps(proof):
    """Diagnostic count: non-empty lines, same opening and closing lines dropped."""
    return len(_trim([ln.strip() for ln in COMMENT.sub(" ", proof).splitlines() if ln.strip()]))


def step_counts(proofs):
    """Step count per found proof; NaN where no proof was found."""
    out = []
    for p in proofs:
        if p is None or (isinstance(p, float) and np.isnan(p)):
            out.append(np.nan)
        else:
            n = generated_steps(p)
            if n < 0:
                raise ValueError("negative step count")
            out.append(n)
    return np.array(out, dtype=float)


def decompose(a, b, la, lb, short_max=1):
    """Per-theorem contributions of discordant wins to the one-step and multi-step cells.

    a, b: 0/1 outcomes; la, lb: step counts of each system's own proof (NaN when unproved).
    A win by A only goes to the one-step cell when la <= short_max; a win by B only when lb <= short_max.
    """
    a = np.asarray(a, int)
    b = np.asarray(b, int)
    la = np.asarray(la, float)
    lb = np.asarray(lb, float)
    a_only = (a == 1) & (b == 0)
    b_only = (a == 0) & (b == 1)
    a_short = a_only & (np.nan_to_num(la, nan=np.inf) <= short_max)
    b_short = b_only & (np.nan_to_num(lb, nan=np.inf) <= short_max)
    return {"a1": a_short.astype(int), "b1": b_short.astype(int),
            "a2": (a_only & ~a_short).astype(int), "b2": (b_only & ~b_short).astype(int)}


def sign_flip_p(file_diffs, n_flip, seed, chunk=20000):
    """Two-sided p for the total of file-level net differences, flipping each file's sign at random."""
    d = np.asarray([x for x in file_diffs if x != 0], dtype=np.int64)
    obs = abs(int(d.sum()))
    if len(d) == 0:
        return {"observed_total": 0, "nonzero_files": 0, "n_flip": n_flip, "p": 1.0}
    rng = np.random.default_rng(seed)
    hits, done = 0, 0
    while done < n_flip:
        m = min(chunk, n_flip - done)
        signs = rng.integers(0, 2, size=(m, len(d)), dtype=np.int64) * 2 - 1
        hits += int((np.abs(signs @ d) >= obs).sum())
        done += m
    return {"observed_total": int(d.sum()), "nonzero_files": int(len(d)), "n_flip": n_flip,
            "p": (1 + hits) / (1 + n_flip)}


def file_diffs(cohort, a="a", b="b"):
    g = cohort.groupby(["project", "path"])[[a, b]].sum()
    return (g[a] - g[b]).to_numpy()


def theorem_level(cohort):
    """Same frame with every theorem as its own resampling unit inside its project."""
    c = cohort.copy()
    c["path"] = [f"{p}#{i}" for i, p in enumerate(c["path"])]
    return c


def strata_table(cohort):
    g = cohort.groupby("project").agg(files=("path", "nunique"), theorems=("path", "size"))
    rows = {p: {"files": int(r.files), "theorems": int(r.theorems)} for p, r in g.iterrows()}
    return {"by_project": rows, "projects": len(rows), "files": int(sum(r["files"] for r in rows.values())),
            "single_file_projects": sorted(p for p, r in rows.items() if r["files"] == 1)}


def pooled_diff_ci(reps, a, b, n="n", level=0.95):
    pooled = pd.concat(reps, ignore_index=True)
    return [round(100 * x, 2) for x in rr.percentile_ci((pooled[a] - pooled[b]) / pooled[n], level)]


def label(ci, what):
    lo, hi = ci
    if lo > 0:
        return f"{what} present"
    if hi < 0:
        return f"reverse {what}"
    return f"no {what} resolved"


def length_bin(n):
    if np.isnan(n):
        return "unproved"
    n = int(n)
    return "1 or less" if n <= 1 else "2" if n == 2 else "3 to 4" if n <= 4 else "5 or more"
