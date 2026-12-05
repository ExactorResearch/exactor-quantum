"""Export circuits to OpenQASM 2.0, OpenQASM 3.0 and Qiskit.

All exporters emit the decomposed {X, CNOT, Toffoli} gate set (with
``X`` wrappers for negative-polarity controls), which is valid in both
``qelib1.inc`` (QASM 2) and ``stdgates.inc`` (QASM 3). The Qiskit exporter
emits *source code* that builds a ``QuantumCircuit`` using only
``x``, ``cx`` and ``ccx`` — no exotic gates, no external deps required
to generate the file.
"""

from __future__ import annotations

from ..core.circuit import Circuit
from ..synthesizer.decompose import decompose_mcx_into_ccx


def _decomposed(circuit: Circuit):
    return decompose_mcx_into_ccx(circuit)


def to_qasm2(circuit: Circuit) -> str:
    gates, n_qubits = _decomposed(circuit)
    lines = [
        'OPENQASM 2.0;',
        'include "qelib1.inc";',
        f"qreg q[{n_qubits}];",
    ]
    for g in gates:
        if g.n_controls == 0:
            lines.append(f"x q[{g.target}];")
        elif g.n_controls == 1:
            lines.append(f"cx q[{g.controls[0]}],q[{g.target}];")
        else:
            c = g.controls
            lines.append(f"ccx q[{c[0]}],q[{c[1]}],q[{g.target}];")
    return "\n".join(lines) + "\n"


def to_qasm3(circuit: Circuit) -> str:
    gates, n_qubits = _decomposed(circuit)
    lines = [
        "OPENQASM 3.0;",
        'include "stdgates.inc";',
        f"qubit[{n_qubits}] q;",
    ]
    for g in gates:
        if g.n_controls == 0:
            lines.append(f"x q[{g.target}];")
        elif g.n_controls == 1:
            lines.append(f"cx q[{g.controls[0]}],q[{g.target}];")
        else:
            c = g.controls
            lines.append(f"ccx q[{c[0]}],q[{c[1]}],q[{g.target}];")
    return "\n".join(lines) + "\n"


def to_qiskit(circuit: Circuit) -> str:
    """Return Python source that builds the circuit with Qiskit."""
    gates, n_qubits = _decomposed(circuit)
    lines = [
        "from qiskit import QuantumCircuit",
        "",
        f"qc = QuantumCircuit({n_qubits})",
    ]
    for g in gates:
        if g.n_controls == 0:
            lines.append(f"qc.x({g.target})")
        elif g.n_controls == 1:
            lines.append(f"qc.cx({g.controls[0]}, {g.target})")
        else:
            c = g.controls
            lines.append(f"qc.ccx({c[0]}, {c[1]}, {g.target})")
    lines.append("")
    lines.append("# Output qubits: "
                 f"{list(range(circuit.n_inputs, circuit.n_inputs + circuit.n_outputs))}")
    return "\n".join(lines) + "\n"


def export(circuit: Circuit, fmt: str) -> str:
    fmt = fmt.lower()
    if fmt in ("qasm2", "openqasm2", "qasm"):
        return to_qasm2(circuit)
    if fmt in ("qasm3", "openqasm3"):
        return to_qasm3(circuit)
    if fmt in ("qiskit", "py", "python"):
        return to_qiskit(circuit)
    raise ValueError(f"unknown export format '{fmt}'")
