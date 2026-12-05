"""Deterministic resource estimation for synthesized oracle circuits.

Metrics
-------
* ``toffoli_count`` / ``cnot_count`` / ``x_count`` — gate counts at the
  {X, CNOT, Toffoli} level after MCX decomposition (Barenco clean-ancilla
  AND ladder, see :mod:`exactor_quantum.synthesizer.decompose`).
* ``t_count`` — number of ``T``/``Tdg`` gates.
* ``t_depth`` — number of scheduling layers that contain at least one
  ``T``/``Tdg`` gate under ASAP scheduling of the primitive
  Clifford+T circuit.
* ``depth`` — total ASAP depth of the primitive circuit (every gate
  occupies one layer).
* ``qubits`` — total qubits including inputs, outputs and clean ancillas.

Toffoli cost models (``toffoli_model`` parameter)
--------------------------------------------------
* ``"standard"`` (default): each Toffoli is expanded with the 7-T
  Clifford+T decomposition above; all metrics are computed exactly on
  the expanded circuit. A Toffoli costs **7 T**, T-depth contribution 3.
* ``"gidney"``: analytical model following Gidney's *temporary logical
  AND* construction with measurement-based uncomputation. Each Toffoli
  is costed at **4 T** and 2 T-depth layers. This assumes destructive
  measurement of the ancilla AND with classically controlled phase
  fixups; it is an estimate, not a unitary gate count, and is reported
  as such.
"""

from __future__ import annotations

from ..core.circuit import Circuit
from ..synthesizer.decompose import decompose_mcx_into_ccx
from ..synthesizer.toffoli import toffoli_clifford_t

T_MODELS = ("standard", "gidney")
GIDNEY_T_PER_TOFFOLI = 4
GIDNEY_T_DEPTH_PER_TOFFOLI = 2


def _asap_depth(ops: list[tuple], qubits: int) -> tuple[int, int]:
    """ASAP layer schedule. Returns ``(depth, t_layers)``.

    ``ops`` are primitive tuples ``(name, *qubits)``. ``t_layers`` counts
    distinct layers containing a ``t``/``tdg`` gate.
    """
    avail = [0] * qubits
    t_layers: set[int] = set()
    depth = 0
    for op in ops:
        name = op[0]
        qs = op[1:]
        start = max((avail[q] for q in qs), default=0)
        for q in qs:
            avail[q] = start + 1
        depth = max(depth, start + 1)
        if name in ("t", "tdg"):
            t_layers.add(start)
    return depth, len(t_layers)


def estimate(
    circuit: Circuit,
    toffoli_model: str = "standard",
) -> dict:
    """Estimate resources of ``circuit`` (MCX level).

    See module docstring for metric definitions and cost models.
    """
    if toffoli_model not in T_MODELS:
        raise ValueError(f"unknown toffoli_model '{toffoli_model}'")

    ccx_gates, total_qubits = decompose_mcx_into_ccx(circuit)

    x_count = cx_count = toffoli_count = 0
    for g in ccx_gates:
        if g.n_controls == 0:
            x_count += 1
        elif g.n_controls == 1:
            cx_count += 1
        else:
            toffoli_count += 1

    base = {
        "qubits": total_qubits,
        "inputs": circuit.n_inputs,
        "outputs": circuit.n_outputs,
        "ancillas": total_qubits - circuit.n_inputs - circuit.n_outputs,
        "x_count": x_count,
        "cnot_count": cx_count,
        "toffoli_count": toffoli_count,
        "mcx_gates": sum(
            1 for g in circuit.gates if g.n_controls >= 3
        ),
        "toffoli_model": toffoli_model,
    }

    if toffoli_model == "gidney":
        # Analytical model: see module docstring.
        base.update(
            {
                "t_count": toffoli_count * GIDNEY_T_PER_TOFFOLI,
                "t_depth": toffoli_count * GIDNEY_T_DEPTH_PER_TOFFOLI,
                "depth": None,  # not unitary-exact under this model
            }
        )
        return base

    # standard: expand every Toffoli into Clifford+T primitives.
    ops: list[tuple] = []
    for g in ccx_gates:
        if g.n_controls == 0:
            ops.append(("x", g.target))
        elif g.n_controls == 1:
            ops.append(("cx", g.controls[0], g.target))
        else:
            ops.extend(
                toffoli_clifford_t(g.controls[0], g.controls[1], g.target)
            )

    depth, t_layers = _asap_depth(ops, total_qubits)
    t_count = sum(1 for op in ops if op[0] in ("t", "tdg"))
    cx_prim = sum(1 for op in ops if op[0] == "cx")
    h_count = sum(1 for op in ops if op[0] == "h")

    base.update(
        {
            "t_count": t_count,
            "t_depth": t_layers,
            "depth": depth,
            "primitive_gates": len(ops),
            "h_count": h_count,
            "primitive_cnot_count": cx_prim,
        }
    )
    return base
