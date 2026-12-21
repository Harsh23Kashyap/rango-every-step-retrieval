"""End-to-end run of the extension runner on synthetic result files; never touches the released outputs."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
import rango_reanalysis as rr  # noqa: E402


def write_results(path, keys, rng, rate):
    res = []
    for proj, file, line in keys:
        ok = rng.random() < rate
        res.append({"thm": {"project": {"dir_name": proj}, "path": file, "theorem_start_pos": {"line": line}},
                    "proof": "Proof.\nintros. auto.\nQed." if ok else None,
                    "time": float(rng.uniform(1, 599)) if ok else 600.5})
    path.write_text(json.dumps({"hardware": "synthetic", "results": res}))


def test_main_end_to_end(tmp_path, monkeypatch):
    rng = np.random.default_rng(3)
    projects = ["compcert", "fourcolor", "poltac"]
    bench = [(p, f"{p}/f{f}.v", line) for p in projects for f in range(8) for line in range(10)]
    abl = bench[::3]
    t5 = bench[1::3]
    cutoff = [(p, f"{p}/g{f}.v", line) for p in ("bb5", "pnv") for f in range(5) for line in range(6)]
    d = tmp_path / "results_src"
    d.mkdir()
    for name, keys, rate in (("rango.json", bench, 0.35), ("tactician.json", bench, 0.28), ("proverbot.json", bench, 0.2),
                             ("rango-abl-tfidf.json", bench, 0.33), ("rango-abl-prefix.json", bench, 0.32),
                             ("rango-abl-no-lemmas.json", abl, 0.3), ("rango-abl-first-step.json", abl, 0.3),
                             ("rango-abl-intersect-final.json", t5, 0.33),
                             ("rango-abl-intersect-no-lemma-final.json", t5, 0.32),
                             ("rango-cutoff.json", cutoff, 0.3), ("tactician-cutoff.json", cutoff, 0.28)):
        write_results(d / name, keys, rng, rate)
    human = [{"thm": {"project": {"dir_name": p}, "path": f, "theorem_start_pos": {"line": line}},
              "proof": "Proof.\n" + " ".join(["auto."] * int(rng.integers(1, 15))) + "\nQed.", "time": 0}
             for p, f, line in bench]
    (d / "human.json").write_text(json.dumps({"results": human}))

    monkeypatch.setattr(rr, "RESULTS_DIR", d)
    monkeypatch.setattr(rr, "verify_inputs", lambda names: None)
    spec = importlib.util.spec_from_file_location("run_extension_smoke", PKG / "scripts" / "run_extension.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    monkeypatch.setattr(runner, "PKG", tmp_path)
    monkeypatch.setattr(runner, "preflight", lambda pkg, out: None)
    monkeypatch.setattr(runner, "N_BOOT", 50)
    monkeypatch.setattr(sys, "argv", ["run_extension.py", "--label", "smoke"])
    runner.main()
    out = json.loads((tmp_path / "results" / "extension" / "smoke" / "extension-results.json").read_text())
    prim = out["primary_every_step_vs_first_step"]
    assert prim["diff"]["n"] == len(abl)
    assert prim["decision"] in {"every-step better", "every-step better, smaller than the margin", "tie within the margin",
                                "first-step-only better", "inconclusive"}
    assert "interaction_long_minus_short_pp" in prim
    for k in ("table2_rango_vs_tactician", "table2_rango_vs_proverbot", "cutoff_rango_vs_tactician",
              "noise_rango_vs_second_run_table5_set", "table4_rango_vs_no_lemmas", "table6_bm25_vs_tfidf",
              "table7_rango_vs_pre"):
        assert k in out
    assert out["table2_rango_vs_tactician"]["diff"]["n"] == len(bench)
