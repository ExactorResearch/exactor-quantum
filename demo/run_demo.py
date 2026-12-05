"""2-minute demo script for exactor-quantum.

Runs in < 60 s, no external services. Requires only the package itself;
`rich` is used for pretty output when available.

    python demo/run_demo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from exactor_quantum.core.spec import Cube, LogicSpec          # noqa: E402
from exactor_quantum.synthesizer.esop import synthesize_esop   # noqa: E402
from exactor_quantum.synthesizer.sop import synthesize_sop     # noqa: E402
from exactor_quantum.estimator import estimate                 # noqa: E402
from exactor_quantum.verifier import verify_circuit             # noqa: E402
from exactor_quantum.exporters import to_qasm3                 # noqa: E402
from exactor_quantum.backends.open_esop import OpenESOPBackend # noqa: E402

try:
    from rich.console import Console
    from rich.table import Table
    console = Console()
except ImportError:  # pragma: no cover
    class _C:
        def print(self, *a, **k):
            print(*a)
        def rule(self, *a, **k):
            print("-" * 60)
    console = _C()
    Table = None


def banner(text: str) -> None:
    console.rule(text)


def majority3_spec() -> LogicSpec:
    """maj(a,b,c): SOP cover {ab, ac, bc} == ESOP {ab, ac, bc}."""
    cubes = [Cube(((0, 1), (1, 1))), Cube(((0, 1), (2, 1))),
             Cube(((1, 1), (2, 1)))]
    return LogicSpec(3, 1, [cubes], name="majority-3")


def main() -> int:
    banner("exactor-quantum demo — verified oracle synthesis")

    # 1. Load a real boolean oracle ------------------------------------ #
    spec = majority3_spec()
    print(f"Oracle: majority-3  f(a,b,c) = ab + ac + bc")
    print(f"ESOP cover: {spec.cube_count()} product terms "
          f"(XOR-accumulated, no ancillas)\n")

    # 2. SOP vs ESOP synthesis ----------------------------------------- #
    sop_cover = [list(spec.esop[0])]  # same cubes, OR semantics
    circ_sop = synthesize_sop(3, sop_cover, name="maj-sop")
    circ_esop = synthesize_esop(spec)  # OpenESOPBackend minimization

    est_sop = estimate(circ_sop)
    est_esop = estimate(circ_esop)

    if Table:
        t = Table(title="SOP vs ESOP resource comparison (standard Toffoli model)")
        t.add_column("Metric")
        t.add_column("SOP (naive)", justify="right")
        t.add_column("ESOP", justify="right")
        t.add_column("Reduction", justify="right")
        for key, label in [
            ("toffoli_count", "Toffoli-count"),
            ("t_count", "T-count"),
            ("t_depth", "T-depth"),
            ("qubits", "Qubits"),
        ]:
            s, e = est_sop[key], est_esop[key]
            pct = f"{100 * (s - e) / s:.0f}%" if s else "-"
            t.add_row(label, str(s), str(e), pct)
        console.print(t)
    else:
        print(f"{'metric':<16}{'SOP':>8}{'ESOP':>8}{'reduction':>12}")
        for key in ("toffoli_count", "t_count", "t_depth", "qubits"):
            s, e = est_sop[key], est_esop[key]
            pct = f"{100 * (s - e) / s:.0f}%" if s else "-"
            print(f"{key:<16}{s:>8}{e:>8}{pct:>12}")

    # 3. Formal verification --------------------------------------------- #
    banner("Formal verification")
    res = verify_circuit(spec, circ_esop)
    print(res.summary())
    if not res.ok:
        print(res.counterexample)
        return 1

    # 4. OpenQASM 3.0 export -------------------------------------------- #
    banner("OpenQASM 3.0 export (first lines)")
    qasm = to_qasm3(circ_esop).splitlines()
    for line in qasm[:12]:
        print("   " + line)
    print(f"   ... ({len(qasm)} lines total)")

    banner("Done — circuit is verified and export-ready")
    return 0


if __name__ == "__main__":
    sys.exit(main())
