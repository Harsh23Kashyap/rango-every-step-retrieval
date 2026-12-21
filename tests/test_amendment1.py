"""Tests for the Amendment 1 analyses on synthetic data; the released outputs are never read here."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
import amendment1 as am  # noqa: E402
import rango_reanalysis as rr  # noqa: E402


@pytest.mark.parametrize("proof,steps", [
    ("\nProof.\nintros; auto.\nQed.", 1),
    ("\nProof with eauto.\nintros A R H' l; elim l; auto.\nQed.", 1),
    ("\nintros x p.\nrewrite (f p (x :: nil)); auto.\nQed.", 2),
    ("Proof. intros. apply Nat.add_comm. Qed.", 2),
    ("Proof.\n(* first. then. *)\nlia.\nDefined.", 1),
    ("Proof.\n  induction l.\n  - auto.\n  - simpl. auto.\nQed.", 4),
    ("Proof using H.\nintros...\nQed.", 1),
])
def test_generated_steps(proof, steps):
    assert am.generated_steps(proof) == steps


def test_line_count_matches_one_step_per_line():
    p = "\nProof.\n  intros A R H l.\n  induction l.\n  apply H.\nQed."
    assert am.line_steps(p) == am.generated_steps(p) == 3


def test_step_counts_nan_for_unproved():
    out = am.step_counts([None, "Proof.\nauto.\nQed.", float("nan")])
    assert np.isnan(out[0]) and out[1] == 1 and np.isnan(out[2])


def test_decompose_identity_and_cells():
    rng = np.random.default_rng(5)
    a = rng.integers(0, 2, 400)
    b = rng.integers(0, 2, 400)
    la = np.where(a == 1, rng.integers(0, 6, 400), np.nan)
    lb = np.where(b == 1, rng.integers(0, 6, 400), np.nan)
    d = am.decompose(a, b, la, lb)
    assert (d["a1"].sum() - d["b1"].sum()) + (d["a2"].sum() - d["b2"].sum()) == a.sum() - b.sum()
    d = am.decompose([1, 1, 0, 0, 1], [0, 0, 1, 1, 1], [1, 3, np.nan, np.nan, 1], [np.nan, np.nan, 1, 2, 1])
    assert list(d["a1"]) == [1, 0, 0, 0, 0] and list(d["a2"]) == [0, 1, 0, 0, 0]
    assert list(d["b1"]) == [0, 0, 1, 0, 0] and list(d["b2"]) == [0, 0, 0, 1, 0]


def test_sign_flip_p():
    assert am.sign_flip_p([1] * 30, 5000, 1)["p"] < 0.001
    assert am.sign_flip_p([1, -1] * 15, 5000, 1)["p"] > 0.9
    assert am.sign_flip_p([0, 0], 100, 1)["p"] == 1.0
    one = am.sign_flip_p([3], 2000, 2)
    assert one["nonzero_files"] == 1 and one["p"] == 1.0


def test_theorem_level_units():
    c = pd.DataFrame({"project": ["x", "x", "y"], "path": ["f", "f", "g"], "a": [1, 0, 1], "b": [0, 0, 1], "n": 1})
    t = am.theorem_level(c)
    assert t["path"].nunique() == 3
    s = am.strata_table(c)
    assert s["files"] == 2 and s["single_file_projects"] == ["x", "y"]


def test_label():
    assert am.label([0.1, 2], "x") == "x present"
    assert am.label([-2, -0.1], "x") == "reverse x"
    assert am.label([-1, 1], "x") == "no x resolved"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_preflight_refuses(tmp_path):
    runner = _load("run_amendment_1_pf", PKG / "scripts" / "run_amendment_1.py")
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("x")
    sys.path.insert(0, str(PKG.parents[1] / "toolkit"))
    from prt import integrity
    integrity.seal(str(tmp_path), ["a.txt"])
    with pytest.raises(SystemExit, match="no seal"):
        runner.preflight(tmp_path, tmp_path / "results" / "amendment-1" / "r")
    integrity.seal(str(tmp_path), ["a.txt"], out="results/freeze-amendment-1.json", label="amendment-1")
    (tmp_path / "a.txt").write_text("changed")
    with pytest.raises(SystemExit, match="broken"):
        runner.preflight(tmp_path, tmp_path / "results" / "amendment-1" / "r")


def write_results(path, keys, rng, rate):
    res = []
    for proj, file, line in keys:
        ok = rng.random() < rate
        proof = "Proof.\nauto.\nQed." if rng.random() < 0.4 else "Proof.\nintros.\nauto.\nQed."
        res.append({"thm": {"project": {"dir_name": proj}, "path": file, "theorem_start_pos": {"line": line}},
                    "proof": proof if ok else None, "time": float(rng.uniform(1, 599)) if ok else 600.5})
    path.write_text(json.dumps({"hardware": "synthetic", "results": res}))


def test_runner_end_to_end(tmp_path, monkeypatch):
    rng = np.random.default_rng(3)
    projects = ["compcert", "fourcolor", "poltac"]
    bench = [(p, f"{p}/f{f}.v", line) for p in projects for f in range(8) for line in range(10)]
    abl, t5 = bench[::3], bench[1::3]
    cutoff = [(p, f"{p}/g{f}.v", line) for p in ("bb5", "pnv") for f in range(5) for line in range(6)]
    d = tmp_path / "results_src"
    d.mkdir()
    for name, keys, rate in (("rango.json", bench, 0.35), ("tactician.json", bench, 0.28), ("proverbot.json", bench, 0.2),
                             ("rango-abl-tfidf.json", bench, 0.33), ("rango-abl-prefix.json", bench, 0.32),
                             ("rango-abl-no-lemmas.json", abl, 0.3), ("rango-abl-first-step.json", abl, 0.25),
                             ("rango-abl-no-proofs.json", abl, 0.2), ("rango-abl-intersect-final.json", t5, 0.33),
                             ("rango-abl-intersect-no-lemma-final.json", t5, 0.32),
                             ("rango-cutoff.json", cutoff, 0.3), ("tactician-cutoff.json", cutoff, 0.28)):
        write_results(d / name, keys, rng, rate)
    human = [{"thm": {"project": {"dir_name": p}, "path": f, "theorem_start_pos": {"line": line}},
              "proof": "Proof.\n" + " ".join(["auto."] * int(rng.integers(1, 15))) + "\nQed.", "time": 0}
             for p, f, line in bench]
    (d / "human.json").write_text(json.dumps({"results": human}))
    monkeypatch.setattr(rr, "RESULTS_DIR", d)
    monkeypatch.setattr(rr, "verify_inputs", lambda names: None)

    v1 = _load("run_extension_e2e", PKG / "scripts" / "run_extension.py")
    monkeypatch.setattr(v1, "PKG", tmp_path)
    monkeypatch.setattr(v1, "preflight", lambda pkg, out: None)
    monkeypatch.setattr(v1, "N_BOOT", 50)
    monkeypatch.setattr(sys, "argv", ["run_extension.py", "--label", "primary"])
    v1.main()

    runner = _load("run_amendment_1_e2e", PKG / "scripts" / "run_amendment_1.py")
    monkeypatch.setattr(runner, "PKG", tmp_path)
    monkeypatch.setattr(runner, "preflight", lambda pkg, out: None)
    monkeypatch.setattr(runner, "load_v1_runner", lambda: v1)
    monkeypatch.setattr(runner, "N_BOOT", 50)
    monkeypatch.setattr(runner, "N_FLIP", 500)
    monkeypatch.setattr(sys, "argv", ["run_amendment_1.py", "--run-id", "smoke"])
    runner.main()
    out = json.loads((tmp_path / "results" / "amendment-1" / "smoke" / "amendment-1-results.json").read_text())
    a = out["part_a_generated_length"]
    assert round(a["one_step_cell"]["diff_pp"] + a["multi_step_cell"]["diff_pp"], 2) == a["primary_diff_pp"]
    assert out["step_count_diagnostic"]["cell_changes"] == 0
    m = out["part_b_multiplicity"]
    assert m["k"] == 22 and m["all_95_match_v1_file"]
    assert set(out["part_b_inference"]) == {"primary", "one_step_cell", "multi_step_cell", "table2_rango_vs_tactician",
                                            "table2_rango_vs_tactician_no_compcert", "cutoff_rango_vs_tactician"}
    assert sum(out["part_b_three_way"]["cells"].values()) == len(abl)
    with pytest.raises(FileExistsError):
        with __import__("prt.integrity", fromlist=["open_new"]).open_new(
                tmp_path / "results" / "amendment-1" / "smoke" / "amendment-1-results.json"):
            pass
