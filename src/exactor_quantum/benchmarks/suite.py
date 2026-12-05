"""Benchmark oracle suite: classics, arithmetic, and surface-code stabilizers.

All oracles are generated programmatically as ESOP specs so results are
fully reproducible. Functions are single-output unless noted.
"""

from __future__ import annotations

from ..backends.open_esop import OpenESOPBackend
from ..core.spec import Cube, LogicSpec
from ..estimator import estimate
from ..synthesizer.esop import synthesize_esop


def _cube(lits: list[tuple[int, int]]) -> Cube:
    return Cube(tuple(sorted(lits)))


def _esop_spec(name: str, n: int, covers: list[list[Cube]], outputs: int = 1):
    while len(covers) < outputs:
        covers.append([])
    return LogicSpec(n_inputs=n, n_outputs=outputs, esop=covers,
                     source_format="builtin", name=name)


def and_k(k: int) -> LogicSpec:
    return _esop_spec(f"and-{k}", k, [[_cube([(i, 1) for i in range(k)])]])


def or_k(k: int) -> LogicSpec:
    # OR via ESOP is not a single cube; use minterm cover of "at least one 1".
    cubes = []
    for a in range(1, 1 << k):
        cubes.append(_cube([(i, (a >> i) & 1) for i in range(k)]))
    return _esop_spec(f"or-{k}", k, [cubes])


def parity(k: int) -> LogicSpec:
    cubes = []
    for a in range(1 << k):
        if bin(a).count("1") % 2 == 1:
            cubes.append(_cube([(i, (a >> i) & 1) for i in range(k)]))
    return _esop_spec(f"parity-{k}", k, [cubes])


def majority3() -> LogicSpec:
    cubes = [
        _cube([(0, 1), (1, 1)]),
        _cube([(0, 1), (2, 1)]),
        _cube([(1, 1), (2, 1)]),
    ]
    return _esop_spec("majority-3", 3, [cubes])


def toffoli_oracle() -> LogicSpec:
    """Toffoli as a 3->4 reversible oracle is not ESOP-native; instead we
    expose the AND-3 function whose MCX synthesis IS a Toffoli."""
    return and_k(3)


def half_adder() -> LogicSpec:
    """2-bit adder outputs: sum (parity-2) and carry (and-2)."""
    n = 2
    sum_cubes = []
    for a in range(4):
        if bin(a).count("1") % 2 == 1:
            sum_cubes.append(_cube([(i, (a >> i) & 1) for i in range(n)]))
    carry_cubes = [_cube([(0, 1), (1, 1)])]
    return _esop_spec("half-adder", n, [sum_cubes, carry_cubes], outputs=2)


def full_adder() -> LogicSpec:
    """3-bit ripple: sum = parity-3, carry = maj-3."""
    n = 3
    sum_cubes = []
    for a in range(8):
        if bin(a).count("1") % 2 == 1:
            sum_cubes.append(_cube([(i, (a >> i) & 1) for i in range(n)]))
    maj = majority3().esop[0]
    return _esop_spec("full-adder", n, [sum_cubes, maj], outputs=2)


def toric_code_stabilizer(weight: int = 4) -> LogicSpec:
    """Z-stabilizer of a weight-w plaquette on a 2D toric code patch.

    The stabilizer is a product of X operators; measuring it is a
    parity-check oracle. We model the *parity* of w data qubits as the
    boolean function (XOR of all w inputs) — the classical shadow of the
    stabilizer measurement circuit.
    """
    return parity(weight)


def surface_code_round(d: int = 3) -> LogicSpec:
    """Combined X+Z stabilizer parity for one round of a d x d surface
    code: parity over d^2 data qubits approximates the joint
    commutativity check used in lattice-surgery resource estimates.
    """
    n = d * d
    return parity(n)


ORACLES = {
    "and-3": lambda: and_k(3),
    "and-5": lambda: and_k(5),
    "and-6": lambda: and_k(6),
    "or-3": lambda: or_k(3),
    "parity-4": lambda: parity(4),
    "parity-6": lambda: parity(6),
    "majority-3": majority3,
    "half-adder": half_adder,
    "full-adder": full_adder,
    "toric-plaquette-4": lambda: toric_code_stabilizer(4),
    "surface-d3": lambda: surface_code_round(3),
}


def build_spec(name: str) -> LogicSpec:
    if name not in ORACLES:
        raise ValueError(f"unknown oracle '{name}'; choose from {sorted(ORACLES)}")
    return ORACLES[name]()


def run_benchmarks(
    names: list[str] | None = None,
    backend_name: str = "open",
    toffoli_model: str = "standard",
    verify: bool = False,
) -> list[dict]:
    """Synthesize + estimate every oracle; optionally verify each."""
    from ..verifier import verify_circuit

    if backend_name == "open":
        backend = OpenESOPBackend()
    elif backend_name == "none":
        backend = None
    elif backend_name == "exactor":
        from ..backends.exactor import ExactorCoreAdapter
        backend = ExactorCoreAdapter()
    else:
        raise ValueError(
            f"unknown backend {backend_name!r}; "
            "choose open/none/exactor"
        )

    rows = []
    for name in (names or list(ORACLES)):
        spec = build_spec(name)
        circ = synthesize_esop(spec, backend)
        est = estimate(circ, toffoli_model)
        row = {
            "name": name,
            "inputs": spec.n_inputs,
            "outputs": spec.n_outputs,
            "cubes": spec.cube_count(),
            **{k: est[k] for k in (
                "qubits", "toffoli_count", "cnot_count", "x_count",
                "t_count", "t_depth", "depth", "ancillas",
            )},
        }
        if verify:
            from ..verifier import verify_circuit
            res = verify_circuit(spec, circ)
            row["verified"] = res.ok
        rows.append(row)
    return rows
