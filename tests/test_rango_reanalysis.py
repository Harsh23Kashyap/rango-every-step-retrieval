import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import stats

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
import rango_reanalysis as rr  # noqa: E402

spec = importlib.util.spec_from_file_location("run_extension", PKG / "scripts" / "run_extension.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def frame(rows):
    df = pd.DataFrame(rows, columns=["project", "path", "line", "proof", "time"])
    df["time"] = df["time"].astype(float)
    df["proved"] = rr.proved(df["proof"], df["time"])
    return df


def test_proved_rule_boundaries():
    df = frame([("p", "a.v", 1, "x", 599.99), ("p", "a.v", 2, "x", 600.0), ("p", "a.v", 3, None, 5.0),
                ("p", "a.v", 4, "x", float("nan"))])
    assert df["proved"].tolist() == [True, False, False, False]


def test_py_min_matches_builtin_nan_order():
    nan = float("nan")
    for a, b in ((nan, 5.0), (5.0, nan), (3.0, 4.0), (4.0, 3.0)):
        x, y = rr.py_min(a, b), min(a, b)
        assert (math.isnan(x) and math.isnan(y)) or x == y


def test_joint_rule():
    d1 = frame([("p", "a.v", 1, "x", 10.0), ("p", "a.v", 2, None, 600.5), ("p", "a.v", 3, None, float("nan"))])
    d2 = frame([("p", "a.v", 1, None, 600.1), ("p", "a.v", 2, "y", 50.0), ("p", "a.v", 3, "y", 40.0)])
    j = rr.joint(d1, d2).sort_values("line")
    # line 3: min(nan, 40) is nan under Python's builtin, so the replicate rule does not count it
    assert j["proved"].tolist() == [True, True, False]


def test_proof_length_rule():
    assert rr.proof_length("Proof.\nintros. auto.\nQed.") == 2
    assert rr.proof_length("\nProof.\nintros A R H' l; elim l; auto.\nQed.") == 3
    assert rr.fig5_bin(4) == "1-4" and rr.fig5_bin(5) == "5-8" and rr.fig5_bin(21) == "21+"


def test_mcnemar_and_sign_test():
    assert rr.mcnemar_exact(0, 0) == 1.0
    assert rr.mcnemar_exact(13, 19) == pytest.approx(stats.binomtest(13, 32, 0.5).pvalue)
    assert rr.sign_test(10, 1) == pytest.approx(stats.binomtest(10, 11, 0.5).pvalue)


def test_paired_counts():
    assert rr.paired([1, 1, 0, 0], [1, 0, 1, 0]) == {"both": 1, "a_only": 1, "b_only": 1, "neither": 1}


def synthetic(n_files=30, per_file=5, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for f in range(n_files):
        proj = "big" if f < 20 else "small"
        for i in range(per_file):
            rows.append({"project": proj, "path": f"f{f}.v", "line": i, "a": int(rng.random() < 0.4),
                         "b": int(rng.random() < 0.3), "human_len": int(rng.integers(1, 12))})
    c = pd.DataFrame(rows)
    c["n"] = 1
    return c


def test_bootstrap_is_seeded_and_keeps_strata_sizes():
    c = synthetic()
    b1 = rr.file_cluster_bootstrap(c, ["a", "b", "n"], 200, 7)
    b2 = rr.file_cluster_bootstrap(c, ["a", "b", "n"], 200, 7)
    assert b1.equals(b2)
    # equal-size files, so every replicate keeps the cohort size
    assert (b1["n"] == len(c)).all()


def test_bootstrap_identical_systems_give_zero_interval():
    c = synthetic()
    c["b"] = c["a"]
    reps = [rr.file_cluster_bootstrap(c, ["a", "b", "n"], 100, s) for s in (1, 2)]
    out = runner.diff_summary(c, "a", "b", reps)
    assert out["diff_pp"] == 0 and out["ci95_pp"] == [0.0, 0.0]


def test_runner_pieces_on_synthetic_data(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "N_BOOT", 200)
    c = synthetic()
    out = runner.two_system(c.copy(), tmp_path / "p.jsonl", "t", with_ratio=True,
                            strata={"long": c["human_len"] >= 5})
    assert out["diff"]["n"] == len(c)
    assert out["stratum_long"]["n"] == int((c["human_len"] >= 5).sum())
    lo, hi = out["diff"]["ci95_pp"]
    assert lo <= out["diff"]["diff_pp"] <= hi
    pp = runner.per_project(c)
    assert set(pp["by_project"]) == {"big", "small"}
    assert runner.short_win_share(c)["a"]["exclusive_wins"] == int(((c.a == 1) & (c.b == 0)).sum())


def test_decision_rule():
    m = runner.MARGIN_PP
    assert runner.decide([0.5, m + 1]) == "every-step better"
    assert runner.decide([0.5, m - 1]).endswith("smaller than the margin")
    assert runner.decide([-m - 1, -0.2]) == "first-step-only better"
    assert runner.decide([-m + 0.5, m - 0.5]) == "tie within the margin"
    assert runner.decide([-m - 1, m + 1]) == "inconclusive"


def test_preflight_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no protocol seal"):
        runner.preflight(tmp_path, tmp_path / "results" / "extension" / "x")


def test_preflight_refuses_broken_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("v1")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal broken"):
        runner.preflight(tmp_path, tmp_path / "results" / "extension" / "x")


def test_preflight_refuses_overwrite(tmp_path):
    import hashlib
    (tmp_path / "results" / "extension" / "x").mkdir(parents=True)
    (tmp_path / "PROTOCOL.md").write_text("v1")
    digest = hashlib.sha256(b"v1").hexdigest()
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": digest}}))
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        runner.preflight(tmp_path, tmp_path / "results" / "extension" / "x")
