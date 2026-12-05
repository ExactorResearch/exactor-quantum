"""Toffoli (CCX) -> Clifford+T primitive expansion.

The decomposition below is the standard 7-T construction
(Nielsen & Chuang; Amy–Mosca style)::

    H(t); CX(c2,t); Tdg(t); CX(c1,t); T(t); CX(c2,t); Tdg(t);
    CX(c1,t); T(c2); T(t); H(t); CX(c1,c2); T(c1); Tdg(c2); CX(c1,c2)

Primitive ops are tuples ``(name, *qubits)`` with name in
``{"x", "h", "t", "tdg", "cx"}``.
"""

from __future__ import annotations

Primitive = tuple


def toffoli_clifford_t(c1: int, c2: int, t: int) -> list[Primitive]:
    return [
        ("h", t),
        ("cx", c2, t),
        ("tdg", t),
        ("cx", c1, t),
        ("t", t),
        ("cx", c2, t),
        ("tdg", t),
        ("cx", c1, t),
        ("t", c2),
        ("t", t),
        ("h", t),
        ("cx", c1, c2),
        ("t", c1),
        ("tdg", c2),
        ("cx", c1, c2),
    ]


def expand_ccx(gate_controls: tuple[int, int], target: int) -> list[Primitive]:
    return toffoli_clifford_t(gate_controls[0], gate_controls[1], target)
