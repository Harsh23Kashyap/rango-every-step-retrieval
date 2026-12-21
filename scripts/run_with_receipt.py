"""Run the sealed extension runner once and keep a gzip receipt of that call.

Usage: python scripts/run_with_receipt.py --label primary
The receipt goes to results/extension/receipts/<label>.json.gz and is never overwritten.
This wrapper is not part of the seal; it only records the call to scripts/run_extension.py.
"""
import argparse
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG.parents[1] / "toolkit"))

from prt import integrity  # noqa: E402

SEALED = ["PROTOCOL.md", "scripts/run_extension.py", "src/rango_reanalysis.py", "environment/inputs.sha256"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    args = ap.parse_args()
    receipt = PKG / "results" / "extension" / "receipts" / f"{args.label}.json.gz"
    if receipt.exists():
        raise SystemExit(f"refusing to overwrite receipt {receipt}")
    cmd = [sys.executable, str(PKG / "scripts" / "run_extension.py"), "--label", args.label]
    rec = integrity.run_with_receipt(cmd, str(receipt), cwd=str(PKG), timeout=3600,
                                     inputs=[str(PKG / p) for p in SEALED])
    sys.stdout.write(rec["stdout"])
    sys.stderr.write(rec["stderr"])
    print(f"receipt: {receipt.relative_to(PKG)} returncode={rec['returncode']} seconds={rec['seconds']}")
    sys.exit(1 if rec["returncode"] is None else rec["returncode"])


if __name__ == "__main__":
    main()
