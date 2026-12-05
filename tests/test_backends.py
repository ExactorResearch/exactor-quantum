import pytest

from exactor_quantum.core.spec import Cube, LogicSpec
from exactor_quantum.core.circuit import Circuit
from exactor_quantum.backends.open_esop import OpenESOPBackend, esop_reduce, _merge_pair
from exactor_quantum.verifier import verify_spec_equiv


def test_merge_pair():
    a = Cube(((0, 1), (1, 1)))
    b = Cube(((0, 1), (1, 0)))
    m = _merge_pair(a, b)
    assert m == Cube(((0, 1),))
    # ab ^ a'b = b
    assert _merge_pair(a, Cube(((0, 0), (1, 1)))) == Cube(((1, 1),))
    # different variable sets cannot merge
    assert _merge_pair(a, Cube(((0, 1), (2, 1)))) is None


def test_esop_reduce_equivalence():
    # f = ab ^ ab' = a  (plus an extra term to make it interesting)
    cubes = [Cube(((0, 1), (1, 1))), Cube(((0, 1), (1, 0))), Cube(((2, 1),))]
    reduced = esop_reduce(cubes)
    spec_a = LogicSpec(3, 1, [list(cubes)])
    spec_b = LogicSpec(3, 1, [reduced])
    assert verify_spec_equiv(spec_a, spec_b).ok


def test_backend_minimize_spec():
    backend = OpenESOPBackend()
    spec = LogicSpec(
        3, 1,
        [[Cube(((0, 1), (1, 1))), Cube(((0, 1), (1, 0)))]],
    )
    out = backend.minimize_spec(spec)
    assert out.cube_count() == 1
    assert verify_spec_equiv(spec, out).ok
