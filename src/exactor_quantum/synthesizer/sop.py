"""Naive SOP -> reversible-oracle synthesis (demo/benchmark baseline).

For each product term ``p_i`` of an OR-of-products cover:

1. Compute ``p_i`` into a clean ancilla ``a`` (MCX with the cube's
   literals as controls — same as ESOP).
2. OR-accumulate ``a`` into the output ``o``::

       X(o); CCX(a, o, o); X(o)

   which implements ``o <- o OR a`` reversibly (``o' = ¬o``; flip ``o'``
   iff ``a=1`` and ``o'=1`` i.e. ``o=0``).
3. Uncompute ``a`` (repeat the MCX).

This is deliberately *not* optimized — it exists to quantify the
advantage of native ESOP XOR accumulation, which needs no ancilla and
no OR step per term.
"""

from __future__ import annotations

from ..core.circuit import Circuit, Gate
from ..core.spec import Cube


def synthesize_sop(
    n_inputs: int,
    sop: list[list[Cube]],
    name: str = "sop-circuit",
) -> Circuit:
    """Compile OR-of-products covers (one per output) into a Circuit."""
    m = len(sop)
    circ = Circuit(n_qubits=n_inputs + m, n_inputs=n_inputs,
                   n_outputs=m, name=name)
    next_anc = circ.n_qubits

    for j, cover in enumerate(sop):
        target = n_inputs + j
        for cube in cover:
            if not cube.literals:
                circ.add(Gate.x(target))  # constant-1 term
                continue
            controls = tuple(v for v, _ in cube.literals)
            polarity = tuple(p for _, p in cube.literals)
            anc = next_anc
            next_anc += 1
            mcx = Gate.mcx(controls, anc, polarity)
            # compute term into anc, OR into target, uncompute
            circ.add(mcx)
            circ.add(Gate.x(target))
            circ.add(Gate.mcx((anc, target), target, (1, 1)))
            circ.add(Gate.x(target))
            circ.add(mcx)
    circ.n_qubits = next_anc
    return circ
