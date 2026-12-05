"""Reversible-circuit data model.

A :class:`Circuit` is an ordered list of gates acting on ``n_qubits``
qubits. Gates are kept at the **MCX level** (multi-controlled NOT);
lower-level decomposition into Toffoli/CNOT/X is performed by
:mod:`exactor_quantum.synthesizer.decompose` and consumed by the
exporters and the estimator.

Qubit layout convention for oracle synthesis:

* qubits ``0 .. n_inputs-1``  — inputs
* qubits ``n_inputs .. n_inputs+n_outputs-1`` — outputs (initialised to |0>)
* qubits beyond that — clean ancillas (initialised to |0>)
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Gate:
    """A multi-controlled X gate.

    ``controls`` are qubit indices; ``polarity`` (same length) is 1 for a
    positive control (fires when the control qubit is |1>) and 0 for a
    negative control (fires when the control qubit is |0>). ``target``
    is the qubit flipped when all controls are satisfied.
    """

    controls: tuple[int, ...]
    polarity: tuple[int, ...]
    target: int

    @staticmethod
    def x(target: int) -> "Gate":
        return Gate((), (), target)

    @staticmethod
    def cx(control: int, target: int, control_polarity: int = 1) -> "Gate":
        return Gate((control,), (control_polarity,), target)

    @staticmethod
    def mcx(
        controls: tuple[int, ...],
        target: int,
        polarity: tuple[int, ...] | None = None,
    ) -> "Gate":
        if polarity is None:
            polarity = (1,) * len(controls)
        return Gate(tuple(controls), tuple(polarity), target)

    @property
    def n_controls(self) -> int:
        return len(self.controls)


@dataclass
class Circuit:
    n_qubits: int
    n_inputs: int
    n_outputs: int
    gates: list[Gate] = field(default_factory=list)
    name: str = "circuit"

    # ------------------------------------------------------------- #
    # Construction helpers                                          #
    # ------------------------------------------------------------- #

    def add(self, gate: Gate) -> Gate:
        self.gates.append(gate)
        return gate

    @property
    def n_ancillas(self) -> int:
        return self.n_qubits - self.n_inputs - self.n_outputs

    def qubit_role(self, q: int) -> str:
        if q < self.n_inputs:
            return "input"
        if q < self.n_inputs + self.n_outputs:
            return "output"
        return "ancilla"

    # ------------------------------------------------------------- #
    # Statistics                                                   #
    # ------------------------------------------------------------- #

    def counts(self) -> dict[str, int]:
        """Gate counts at the MCX level."""
        c = {"x": 0, "cx": 0, "mcx": 0, "total": len(self.gates)}
        for g in self.gates:
            if g.n_controls == 0:
                c["x"] += 1
            elif g.n_controls == 1:
                c["cx"] += 1
            else:
                c["mcx"] += 1
        return c
