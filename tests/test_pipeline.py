from exactor_quantum.core.spec import Cube, LogicSpec
from exactor_quantum.synthesizer.esop import synthesize_esop
from exactor_quantum.verifier import verify_circuit, verify_spec_equiv
from exactor_quantum.estimator import estimate
from exactor_quantum.backends.open_esop import OpenESOPBackend
from exactor_quantum.benchmarks.suite import build_spec


def test_and3_synthesis_verified():
    spec = build_spec("and-3")
    circ = synthesize_esop(spec)
    res = verify_circuit(spec, circ)
    assert res.ok, res.summary()


def test_half_adder_verified():
    spec = build_spec("half-adder")
    circ = synthesize_esop(spec)
    res = verify_circuit(spec, circ)
    assert res.ok, res.summary()


def test_full_adder_verified():
    spec = build_spec("full-adder")
    circ = synthesize_esop(spec)
    res = verify_circuit(spec, circ)
    assert res.ok, res.summary()


def test_counterexample_reported():
    # Build a deliberately wrong circuit: output = NOT of spec.
    spec = LogicSpec(2, 1, [[Cube(((0, 1), (1, 1)))]])
    from exactor_quantum.core.circuit import Circuit, Gate
    circ = Circuit(n_qubits=3, n_inputs=2, n_outputs=1)
    # wrong: implements x0 AND NOT x1 -> flip polarity of control 1
    circ.add(Gate.mcx((0, 1), 2, (1, 0)))
    res = verify_circuit(spec, circ)
    assert not res.ok
    assert res.counterexample is not None
    ce = res.counterexample
    # assignment bits x0..x1; find one where they differ
    assert ce["expected"] != ce["got"]


def test_decomposed_circuit_verified():
    """The {X,CX,Toffoli} decomposition must preserve functionality,
    including negative-polarity controls."""
    from exactor_quantum.core.circuit import Circuit
    from exactor_quantum.synthesizer.decompose import decompose_mcx_into_ccx

    spec = LogicSpec(3, 1, [[Cube(((0, 1), (1, 0), (2, 1)))]])
    circ = synthesize_esop(spec)
    gates, nq = decompose_mcx_into_ccx(circ)
    dec = Circuit(n_qubits=nq, n_inputs=3, n_outputs=1)
    dec.gates = gates
    res = verify_circuit(spec, dec)
    assert res.ok, res.summary()


def test_estimate_and3():
    spec = build_spec("and-3")
    circ = synthesize_esop(spec)
    est = estimate(circ)
    # and-3 = one 3-controlled MCX -> decomp: 3 Toffolis, 1 ancilla
    assert est["toffoli_count"] == 3
    assert est["ancillas"] == 1
    assert est["qubits"] == 5  # 3 in + 1 out + 1 anc
    assert est["t_count"] == 3 * 7


def test_estimate_gidney_model():
    spec = build_spec("and-3")
    circ = synthesize_esop(spec)
    est = estimate(circ, "gidney")
    assert est["t_count"] == 3 * 4
    assert est["t_depth"] == 3 * 2
