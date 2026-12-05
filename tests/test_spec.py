import pytest

from exactor_quantum.core.spec import Cube, LogicSpec


def test_cube_covers():
    c = Cube(((0, 1), (2, 0)))
    assert c.covers(0b101) is False  # x0=1? assignment bit0=1,bit2=1 -> x2 should be 0
    assert c.covers(0b001) is True   # x0=1, x2=0
    assert Cube(()).covers(12345) is True


def test_cube_from_string():
    c = Cube.from_string("10-")
    assert c.literals == ((0, 1), (1, 0))


def test_truth_table_and3():
    spec = LogicSpec(
        n_inputs=3, n_outputs=1,
        esop=[[Cube(((0, 1), (1, 1), (2, 1)))]],
    )
    tt = spec.truth_table(0)
    assert tt == 1 << 0b111


def test_spec_dict_roundtrip():
    spec = LogicSpec(
        n_inputs=2, n_outputs=2,
        esop=[[Cube(((0, 1),))], [Cube(((1, 0),))]],
        name="t",
    )
    spec2 = LogicSpec.from_dict(spec.to_dict())
    assert spec2.n_inputs == 2 and spec2.n_outputs == 2
    assert spec2.truth_table(0) == spec.truth_table(0)
    assert spec2.truth_table(1) == spec.truth_table(1)
