from exactor_quantum.backends.exactor import (
    esop_text_to_covers,
    spec_to_esop_text,
)
from exactor_quantum.benchmarks.suite import build_spec
from exactor_quantum.verifier import verify_spec_equiv
from exactor_quantum.core.spec import LogicSpec


def test_wire_roundtrip():
    spec = build_spec("majority-3")
    text = spec_to_esop_text(spec)
    assert ".i 3" in text and ".o 1" in text and "---" in text


def test_sop_output_expanded_to_esop():
    # Simulated esop_minimize output for majority-3 (SOP cubes with
    # don't cares): covers minterms {3,5,6,7}.
    out = ".i 3\n.o 1\n---\n011\n1-1\n110\n"
    covers = esop_text_to_covers(out, 3, 1)
    spec = LogicSpec(3, 1, covers, name="maj")
    ref = build_spec("majority-3")
    assert verify_spec_equiv(ref, spec).ok


def test_empty_cover_is_constant_zero():
    out = ".i 2\n.o 1\n---\n"
    covers = esop_text_to_covers(out, 2, 1)
    spec = LogicSpec(2, 1, covers)
    assert spec.truth_table(0) == 0


def test_multi_output_covers():
    out = ".i 2\n.o 2\n---\n11\n---\n10\n01\n"
    covers = esop_text_to_covers(out, 2, 2)
    assert len(covers) == 2
    # out0 = AND, out1 = XOR
    s0 = LogicSpec(2, 1, [covers[0]])
    s1 = LogicSpec(2, 1, [covers[1]])
    assert s0.truth_table(0) == 1 << 0b11
    assert s1.truth_table(0) == (1 << 0b10) | (1 << 0b01)
