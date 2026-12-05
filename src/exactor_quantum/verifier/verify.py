"""Formal equivalence checking between a LogicSpec and a Circuit.

The checker simulates the MCX-level circuit on *all* ``2**n_inputs``
assignments simultaneously using big-integer bitmasks (one bit per
assignment per qubit). For each output qubit the resulting bitmask must
equal the spec truth table. On mismatch, the lowest differing assignment
is decoded and returned as a constructive counterexample.

Complexity: ``O(n_qubits * 2**n_inputs / wordsize)`` bit operations per
gate — practical up to ~20 inputs.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..core.circuit import Circuit
from ..core.spec import LogicSpec

MAX_VERIFY_INPUTS = 20


@dataclass
class VerifyResult:
    ok: bool
    n_inputs: int
    checked: int = 0
    counterexample: dict | None = None
    mismatched_outputs: list[int] = field(default_factory=list)

    def summary(self) -> str:
        if self.ok:
            return f"VERIFIED: 0 logical discrepancies ({self.checked} assignments)"
        ce = self.counterexample or {}
        bits = "".join(str(b) for b in ce.get("assignment", []))
        return (
            f"FAILED: mismatch on outputs {self.mismatched_outputs} "
            f"at assignment {bits} (x0..x{self.n_inputs - 1})"
        )


def _input_masks(n: int) -> list[int]:
    """Bitmask of length 2**n where bit a = value of variable v."""
    size = 1 << n
    masks = []
    for v in range(n):
        m = 0
        # bit a of m = (a >> v) & 1
        for a in range(size):
            if (a >> v) & 1:
                m |= 1 << a
        masks.append(m)
    return masks


def verify_circuit(spec: LogicSpec, circuit: Circuit) -> VerifyResult:
    """Check that ``circuit`` implements ``spec`` on all inputs."""
    n = spec.n_inputs
    if n > MAX_VERIFY_INPUTS:
        raise ValueError(
            f"verification supports at most {MAX_VERIFY_INPUTS} inputs "
            f"(got {n}); use resource estimation for larger specs"
        )
    if circuit.n_inputs != n:
        raise ValueError(
            f"circuit has {circuit.n_inputs} inputs, spec has {n}"
        )

    size = 1 << n
    full = (1 << size) - 1
    state = [0] * circuit.n_qubits
    in_masks = _input_masks(n)
    for v in range(n):
        state[v] = in_masks[v]

    for gate in circuit.gates:
        if gate.n_controls == 0:
            state[gate.target] ^= full
            continue
        sat = full
        for c, p in zip(gate.controls, gate.polarity):
            sat &= state[c] if p else (full ^ state[c])
            if not sat:
                break
        state[gate.target] ^= sat

    mismatched = []
    for j in range(spec.n_outputs):
        expected = spec.truth_table(j)
        got = state[n + j] & full
        if got != expected:
            mismatched.append(j)

    result = VerifyResult(
        ok=not mismatched,
        n_inputs=n,
        checked=size,
        mismatched_outputs=mismatched,
    )
    if mismatched:
        j = mismatched[0]
        diff = (state[n + j] ^ spec.truth_table(j)) & full
        a = (diff & -diff).bit_length() - 1
        assignment = [(a >> v) & 1 for v in range(n)]
        got_bit = (state[n + j] >> a) & 1
        exp_bit = spec.output_bit(j, a)
        result.counterexample = {
            "output": j,
            "assignment": assignment,
            "expected": exp_bit,
            "got": got_bit,
        }
    return result


def verify_spec_equiv(a: LogicSpec, b: LogicSpec) -> VerifyResult:
    """Check two specs are functionally equivalent (truth-table compare)."""
    if a.n_inputs != b.n_inputs or a.n_outputs != b.n_outputs:
        return VerifyResult(ok=False, n_inputs=a.n_inputs)
    n = a.n_inputs
    mismatched = []
    for j in range(a.n_outputs):
        if a.truth_table(j) != b.truth_table(j):
            mismatched.append(j)
    result = VerifyResult(ok=not mismatched, n_inputs=n, checked=1 << n,
                          mismatched_outputs=mismatched)
    if mismatched:
        j = mismatched[0]
        diff = a.truth_table(j) ^ b.truth_table(j)
        a_bit = (diff & -diff).bit_length() - 1
        assignment = [(a_bit >> v) & 1 for v in range(n)]
        result.counterexample = {
            "output": j,
            "assignment": assignment,
            "expected": b.output_bit(j, a_bit),
            "got": a.output_bit(j, a_bit),
        }
    return result
