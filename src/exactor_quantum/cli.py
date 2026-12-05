"""Command-line interface for exactor-quantum.

Commands
--------
``synth``    Parse a spec, minimize via a backend, emit a circuit (JSON).
``verify``   Formally verify a spec against its synthesized circuit.
``estimate`` Print the resource table (T-count, T-depth, Toffoli, ...).
``export``   Write OpenQASM 2.0 / 3.0 / Qiskit source for a spec.
``bench``    Run the built-in oracle benchmark suite.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core.circuit import Circuit, Gate
from .core.spec import LogicSpec
from .parsers import parse_file
from .backends import OpenESOPBackend, ExactorCoreAdapter
from .synthesizer.esop import synthesize_esop
from .estimator import estimate, T_MODELS
from .verifier import verify_circuit, verify_spec_equiv
from .exporters import export


def _load_spec(path: str) -> LogicSpec:
    return parse_file(path)


def _get_backend(name: str):
    if name == "open":
        return OpenESOPBackend()
    if name == "exactor":
        return ExactorCoreAdapter()
    if name == "none":
        from .backends.base import SolverBackend

        class _Identity(SolverBackend):
            name = "identity"
            def minimize(self, spec):
                return spec.esop

        return _Identity()
    raise ValueError(f"unknown backend '{name}'")


def _circuit_to_dict(c: Circuit) -> dict:
    return {
        "name": c.name,
        "n_qubits": c.n_qubits,
        "n_inputs": c.n_inputs,
        "n_outputs": c.n_outputs,
        "gates": [
            {
                "controls": list(g.controls),
                "polarity": list(g.polarity),
                "target": g.target,
            }
            for g in c.gates
        ],
    }


def _circuit_from_dict(d: dict) -> Circuit:
    c = Circuit(
        n_qubits=d["n_qubits"],
        n_inputs=d["n_inputs"],
        n_outputs=d["n_outputs"],
        name=d.get("name", "circuit"),
    )
    for g in d["gates"]:
        c.add(Gate.mcx(tuple(g["controls"]), g["target"], tuple(g["polarity"])))
    return c


def _print_estimate(est: dict) -> None:
    keys = [
        ("qubits", "Qubits"),
        ("inputs", "Inputs"),
        ("outputs", "Outputs"),
        ("ancillas", "Ancillas"),
        ("toffoli_count", "Toffoli-count"),
        ("cnot_count", "CNOT-count"),
        ("x_count", "X-count"),
        ("mcx_gates", "MCX gates (k>=3)"),
        ("t_count", "T-count"),
        ("t_depth", "T-depth"),
        ("depth", "Depth"),
    ]
    width = max(len(label) for _, label in keys)
    for key, label in keys:
        val = est.get(key)
        if val is None:
            val = "n/a (gidney model)"
        print(f"  {label:<{width}} : {val}")
    print(f"  {'Toffoli model':<{width}} : {est['toffoli_model']}")


def cmd_synth(args) -> int:
    spec = _load_spec(args.input)
    backend = _get_backend(args.backend)
    circ = synthesize_esop(spec, backend)
    out = args.output or (Path(args.input).stem + ".circuit.json")
    Path(out).write_text(json.dumps(_circuit_to_dict(circ), indent=2))
    print(f"spec     : {spec.name} ({spec.n_inputs} in / {spec.n_outputs} out, "
          f"{spec.cube_count()} cubes)")
    print(f"backend  : {backend.name}")
    print(f"circuit  : {len(circ.gates)} MCX-level gates -> {out}")
    _print_estimate(estimate(circ, args.toffoli_model))
    return 0


def cmd_verify(args) -> int:
    spec = _load_spec(args.input)
    if args.circuit:
        circ = _circuit_from_dict(json.loads(Path(args.circuit).read_text()))
    else:
        circ = synthesize_esop(spec, _get_backend(args.backend))
    res = verify_circuit(spec, circ)
    print(res.summary())
    if not res.ok:
        print(json.dumps(res.counterexample, indent=2))
        return 1
    return 0


def cmd_estimate(args) -> int:
    spec = _load_spec(args.input)
    circ = synthesize_esop(spec, _get_backend(args.backend))
    _print_estimate(estimate(circ, args.toffoli_model))
    return 0


def cmd_export(args) -> int:
    spec = _load_spec(args.input)
    circ = synthesize_esop(spec, _get_backend(args.backend))
    text = export(circ, args.format)
    if args.output:
        Path(args.output).write_text(text)
        print(f"wrote {args.output}")
    else:
        sys.stdout.write(text)
    return 0


def cmd_bench(args) -> int:
    from .benchmarks.suite import run_benchmarks

    rows = run_benchmarks(names=args.oracles, backend_name=args.backend,
                          toffoli_model=args.toffoli_model)
    print(f"{'oracle':<22}{'in':>3}{'out':>4}{'cubes':>6}"
          f"{'Toff':>6}{'CNOT':>6}{'T':>7}{'T-depth':>8}{'qubits':>7}")
    for r in rows:
        print(f"{r['name']:<22}{r['inputs']:>3}{r['outputs']:>4}"
              f"{r['cubes']:>6}{r['toffoli_count']:>6}{r['cnot_count']:>6}"
              f"{r['t_count']:>7}{r['t_depth']:>8}{r['qubits']:>7}")
    if args.json:
        Path(args.json).write_text(json.dumps(rows, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="exactor-quantum",
        description="Verified ESOP logic synthesis for FT quantum oracles",
    )
    sub = p.add_subparsers(dest="command", required=True)

    def common(sp):
        sp.add_argument("input", help="spec file (.esop/.pla/.blif)")
        sp.add_argument("--backend", default="open",
                        choices=["open", "exactor", "none"],
                        help="ESOP minimizer backend")
        sp.add_argument("--toffoli-model", default="standard",
                        choices=list(T_MODELS),
                        help="Toffoli cost model for T-count/T-depth")

    sp = sub.add_parser("synth", help="synthesize spec -> circuit JSON")
    common(sp)
    sp.add_argument("-o", "--output", default=None)
    sp.set_defaults(fn=cmd_synth)

    sp = sub.add_parser("verify", help="verify spec <-> circuit equivalence")
    common(sp)
    sp.add_argument("--circuit", default=None,
                    help="circuit JSON (default: synthesize on the fly)")
    sp.set_defaults(fn=cmd_verify)

    sp = sub.add_parser("estimate", help="print resource estimates")
    common(sp)
    sp.set_defaults(fn=cmd_estimate)

    sp = sub.add_parser("export", help="export OpenQASM/Qiskit source")
    common(sp)
    sp.add_argument("--format", default="qasm3",
                    choices=["qasm2", "qasm3", "qiskit"])
    sp.add_argument("-o", "--output", default=None)
    sp.set_defaults(fn=cmd_export)

    sp = sub.add_parser("bench", help="run built-in benchmark suite")
    sp.add_argument("--backend", default="open",
                    choices=["open", "exactor", "none"])
    sp.add_argument("--oracles", nargs="*", default=None,
                    help="subset of oracle names (default: all)")
    sp.add_argument("--toffoli-model", default="standard",
                    choices=list(T_MODELS))
    sp.add_argument("--json", default=None, help="write JSON results")
    sp.set_defaults(fn=cmd_bench)

    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except (ValueError, RuntimeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
