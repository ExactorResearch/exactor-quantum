import cmath

import pytest

from exactor_quantum.synthesizer.toffoli import toffoli_clifford_t

# --- tiny state-vector simulator for 3-qubit primitive ops --------- #

def _apply(state, op):
    name = op[0]
    if name == "x":
        q = op[1]
        for i in range(8):
            if (i >> q) & 1:
                j = i ^ (1 << q)
                state[i], state[j] = state[j], state[i]
    elif name == "cx":
        c, t = op[1], op[2]
        for i in range(8):
            if ((i >> c) & 1) and not ((i >> t) & 1):
                j = i | (1 << t)
                state[i], state[j] = state[j], state[i]
    elif name == "h":
        q = op[1]
        s = 1 / 2**0.5
        for i in range(8):
            if not ((i >> q) & 1):
                j = i | (1 << q)
                a, b = state[i], state[j]
                state[i] = (a + b) * s
                state[j] = (a - b) * s
    elif name in ("t", "tdg"):
        q = op[1]
        phase = cmath.exp(1j * (1 if name == "t" else -1) * 3.141592653589793 / 4)
        for i in range(8):
            if (i >> q) & 1:
                state[i] *= phase
    return state


def _simulate(ops):
    """Run ops on each basis state; return {basis: out_basis}."""
    results = {}
    for basis in range(8):
        st = [0j] * 8
        st[basis] = 1 + 0j
        for op in ops:
            _apply(st, op)
        idx = max(range(8), key=lambda i: abs(st[i]))
        results[basis] = idx
    return results


def test_toffoli_decomposition():
    """The 7-T expansion must implement CCX(c1=qubit0, c2=qubit1, t=qubit2)."""
    ops = toffoli_clifford_t(0, 1, 2)
    res = _simulate(ops)
    for basis in range(8):
        c1, c2, t = basis & 1, (basis >> 1) & 1, (basis >> 2) & 1
        expected = basis ^ (1 << 2) if (c1 and c2) else basis
        assert res[basis] == expected, (
            f"basis {basis}: got {res[basis]}, want {expected}"
        )
