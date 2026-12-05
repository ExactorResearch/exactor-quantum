"""Synthesis of a :class:`LogicSpec` into a reversible oracle circuit.

Mapping
-------
Each ESOP product term ``x_{i1}^{p1} ··· x_{ik}^{pk}`` for output ``j``
becomes one multi-controlled X (MCX) gate targeting output qubit ``j``.
Because ESOP terms are XORed and the MCX target is flipped, XOR
accumulation is native — no extra OR-accumulation logic is needed.

Negative literals are handled with ``X`` gates around the MCX (polarity is
kept in the gate record so exporters may alternatively emit OpenQASM 3
control modifiers).

An empty cube (constant 1) emits a bare ``X`` on the output qubit.
"""

from __future__ import annotations

from ..backends.base import SolverBackend
from ..backends.open_esop import OpenESOPBackend
from ..core.circuit import Circuit, Gate
from ..core.spec import LogicSpec


def synthesize_esop(
    spec: LogicSpec,
    backend: SolverBackend | None = None,
) -> Circuit:
    """Compile ``spec`` into a :class:`Circuit` at MCX level.

    ``backend`` minimizes the ESOP before synthesis; defaults to the open
    reference backend. Pass ``None``-equivalent identity by using
    ``OpenESOPBackend`` — minimization is always applied because parsers
    may produce minterm covers.
    """
    backend = backend or OpenESOPBackend()
    min_spec = backend.minimize_spec(spec)

    n = spec.n_inputs
    m = spec.n_outputs
    circ = Circuit(
        n_qubits=n + m,
        n_inputs=n,
        n_outputs=m,
        name=spec.name,
    )

    for j, cover in enumerate(min_spec.esop):
        target = n + j
        for cube in cover:
            if not cube.literals:
                circ.add(Gate.x(target))
                continue
            controls = tuple(v for v, _ in cube.literals)
            polarity = tuple(p for _, p in cube.literals)
            circ.add(Gate.mcx(controls, target, polarity))

    return circ
