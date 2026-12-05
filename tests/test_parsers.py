import textwrap
from pathlib import Path

import pytest

from exactor_quantum.parsers import parse_esop, parse_pla, parse_blif, parse_file
from exactor_quantum.core.spec import Cube


def _write(tmp_path: Path, name: str, text: str) -> str:
    p = tmp_path / name
    p.write_text(textwrap.dedent(text))
    return str(p)


def test_parse_esop(tmp_path):
    p = _write(tmp_path, "f.esop", """
        .i 3
        .o 1
        11- 1-1
        .e
    """)
    spec = parse_esop(p)
    assert spec.n_inputs == 3 and spec.n_outputs == 1
    assert spec.cube_count() == 2
    # cubes: "11-" -> {3,7}; "1-1" -> {5,7}; XOR -> {3,5}
    assert spec.output_bit(0, 0b011) == 1
    assert spec.output_bit(0, 0b101) == 1
    assert spec.output_bit(0, 0b111) == 0
    assert spec.output_bit(0, 0b110) == 0


def test_parse_pla(tmp_path):
    p = _write(tmp_path, "f.pla", """
        .i 3
        .o 1
        .ilb x0 x1 x2
        .ob f
        .p 2 4
        11- 1
        1-1 1
        .e
    """)
    spec = parse_pla(p)
    assert spec.n_inputs == 3 and spec.n_outputs == 1
    # SOP cubes "11-" and "1-1" cover minterms {3,5,7} under OR semantics
    tt = spec.truth_table(0)
    for a in (0b011, 0b101, 0b111):
        assert (tt >> a) & 1 == 1
    for a in (0b000, 0b001, 0b010, 0b100, 0b110):
        assert (tt >> a) & 1 == 0


def test_parse_blif(tmp_path):
    p = _write(tmp_path, "f.blif", """
        .model f
        .inputs a b
        .outputs f
        .names a b f
        11 1
        10 1
        01 1
        .end
    """)
    spec = parse_blif(p)
    assert spec.n_inputs == 2 and spec.n_outputs == 1
    tt = spec.truth_table(0)
    # f = a OR b
    for a in range(4):
        assert ((tt >> a) & 1) == (1 if a else 0)


def test_parse_file_dispatch(tmp_path):
    p = _write(tmp_path, "f.esop", ".i 1\n.o 1\n1\n")
    assert parse_file(p).n_inputs == 1
