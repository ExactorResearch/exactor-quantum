"""Decomposition of multi-controlled X gates into {X, CNOT, Toffoli}.

Scheme: **Barenco-style clean-ancilla AND ladder** (also the structure used
by Maslov's constructions).

For an MCX with ``k >= 3`` positive controls ``c1..ck`` and target ``t``:

1. Allocate ``k-2`` clean ancillas ``a1..a_{k-2}`` (all |0>).
2. Compute AND ladder:
   ``a1 = c1 AND c2``          (Toffoli)
   ``a_i = a_{i-1} AND c_{i+1}`` (Toffoli, i = 2..k-2)
   ``t ^= a_{k-2} AND c_k``    (Toffoli on the target — the functional part)
3. Uncompute the ladder in reverse order.

Gate cost per k-control MCX: ``2k - 3`` Toffolis, ``k - 2`` clean ancillas,
zero CNOTs, zero T gates directly (Toffoli cost is accounted by the
estimator).

Negative-polarity controls are handled by wrapping the whole MCX in ``X``
gates on those controls (self-inverse, exact).

``k <= 2`` maps directly: k=0 -> X, k=1 -> CNOT, k=2 -> Toffoli.
"""

from __future__ import annotations

from ..core.circuit import Circuit, Gate


def decompose_mcx_into_ccx(
    circ: Circuit,
) -> tuple[list[Gate], int]:
    """Return ``(primitive_gates, total_qubits)``.

    ``primitive_gates`` contain only gates with ``n_controls <= 2``
    (X, CNOT, Toffoli). Ancillas required by the decomposition are
    counted in ``total_qubits`` but gates referencing them use indices
    ``>= circ.n_qubits``.
    """
    out: list[Gate] = []
    # Shared clean-ancilla pool: AND-ladder ancillas are uncomputed to
    # |0> after every MCX, so any MCX may reuse them regardless of k.
    pool: list[int] = []
    next_anc = circ.n_qubits

    for g in circ.gates:
        # Every literal is a control; negative polarity is implemented by
        # X-wrapping that control qubit around the whole MCX.
        neg = [c for c, p in zip(g.controls, g.polarity) if p == 0]
        for c in neg:
            out.append(Gate.x(c))
        controls = g.controls
        k = len(controls)

        if k <= 2:
            if k == 0:
                out.append(Gate.x(g.target))
            elif k == 1:
                out.append(Gate((controls[0],), (1,), g.target))
            else:
                out.append(Gate.mcx(controls, g.target, (1, 1)))
        else:
            # AND ladder with k-2 clean ancillas (shared pool).
            n_anc = k - 2
            while len(pool) < n_anc:
                pool.append(next_anc)
                next_anc += 1
            anc = pool[:n_anc]
            # a1 = c1 AND c2
            out.append(Gate.mcx((controls[0], controls[1]), anc[0], (1, 1)))
            # a_i = a_{i-1} AND c_{i+2}
            for i in range(1, n_anc):
                out.append(
                    Gate.mcx((anc[i - 1], controls[i + 1]), anc[i], (1, 1))
                )
            # target ^= last_anc AND c_k
            out.append(
                Gate.mcx((anc[-1], controls[-1]), g.target, (1, 1))
            )
            # uncompute ladder in reverse
            for i in range(n_anc - 1, 0, -1):
                out.append(
                    Gate.mcx((anc[i - 1], controls[i + 1]), anc[i], (1, 1))
                )
            out.append(Gate.mcx((controls[0], controls[1]), anc[0], (1, 1)))

        for c in neg:
            out.append(Gate.x(c))

    return out, next_anc
