"""Run one expensive command and keep a gzip receipt of the call (command, exit code, seconds, output, input hashes).

Usage: python scripts/receipt_call.py --receipt results/amendment-1/receipts/a1.json.gz -- <command ...>
The receipt is never overwritten. The input hashes cover the amendment's sealed files.
"""
import argparse
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG.parents[1] / "toolkit"))

from prt import integrity  # noqa: E402

SEALED = ["AMENDMENT-1.md", "PROTOCOL.md", "scripts/run_amendment_1.py", "scripts/run_extension.py",
          "src/amendment1.py", "src/rango_reanalysis.py", "environment/inputs.sha256"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--receipt", required=True)
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("command", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    cmd = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not cmd:
        raise SystemExit("no command given")
    receipt = (PKG / args.receipt).resolve()
    if receipt.exists():
        raise SystemExit(f"refusing to overwrite receipt {args.receipt}")
    rec = integrity.run_with_receipt(cmd, str(receipt), cwd=str(PKG), timeout=args.timeout,
                                     inputs=[str(PKG / p) for p in SEALED])
    sys.stdout.write(rec["stdout"])
    sys.stderr.write(rec["stderr"])
    print(f"receipt: {args.receipt} returncode={rec['returncode']} seconds={rec['seconds']}")
    sys.exit(1 if rec["returncode"] is None else rec["returncode"])


if __name__ == "__main__":
    main()
