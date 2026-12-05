from exactor_quantum.core.spec import Cube, LogicSpec
from exactor_quantum.synthesizer.esop import synthesize_esop
from exactor_quantum.exporters import to_qasm2, to_qasm3, to_qiskit
from exactor_quantum.benchmarks.suite import build_spec


def _spec():
    return LogicSpec(
        3, 1,
        [[Cube(((0, 1), (1, 1))), Cube(((0, 1), (2, 0)))]],
        name="t",
    )


def test_qasm2_syntax():
    q = to_qasm2(synthesize_esop(_spec()))
    assert q.startswith("OPENQASM 2.0;")
    assert 'include "qelib1.inc";' in q
    assert "qreg q[" in q
    # gates only x/cx/ccx
    for line in q.splitlines():
        s = line.strip()
        if not s or s.startswith(("OPENQASM", "include", "qreg")):
            continue
        assert s.split()[0] in ("x", "cx", "ccx"), s


def test_qasm3_syntax():
    q = to_qasm3(synthesize_esop(_spec()))
    assert q.startswith("OPENQASM 3.0;")
    assert 'include "stdgates.inc";' in q
    assert "qubit[" in q


def test_qiskit_source():
    src = to_qiskit(synthesize_esop(_spec()))
    assert "QuantumCircuit(" in src
    assert "qc.ccx(" in src or "qc.cx(" in src
    # output qubit comment lists index 3
    assert "3" in src.splitlines()[-1]


def test_negative_polarity_wraps_x():
    # spec uses a negative literal -> X wrappers must appear
    q = to_qasm3(synthesize_esop(_spec()))
    assert "x q[2];" in q
