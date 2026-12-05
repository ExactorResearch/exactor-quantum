"""Reproducible benchmark scripts.

Usage::

    python benchmarks/run_benchmarks.py                 # console table
    python benchmarks/run_benchmarks.py --json out.json  # JSON dump
    python benchmarks/run_benchmarks.py --verify         # also formally verify
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from exactor_quantum.benchmarks.suite import run_benchmarks  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--backend", default="open",
                   choices=["open", "none", "exactor"])
    p.add_argument("--toffoli-model", default="standard",
                   choices=["standard", "gidney"])
    p.add_argument("--verify", action="store_true")
    p.add_argument("--json", default=None)
    p.add_argument("--oracles", nargs="*", default=None)
    args = p.parse_args()

    rows = run_benchmarks(
        names=args.oracles,
        backend_name=args.backend,
        toffoli_model=args.toffoli_model,
        verify=args.verify,
    )
    cols = ["name", "inputs", "outputs", "cubes", "toffoli_count",
            "cnot_count", "t_count", "t_depth", "qubits", "ancillas"]
    print(("{:<20}" + "{:>7}" * (len(cols) - 1)).format(*cols))
    for r in rows:
        print(("{:<20}" + "{:>7}" * (len(cols) - 1)).format(
            *[r[c] for c in cols]))
    if args.json:
        Path(args.json).write_text(json.dumps(rows, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
