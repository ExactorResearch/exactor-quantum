import json
import textwrap
from pathlib import Path

from exactor_quantum.cli import main


def _write(tmp_path: Path, name: str, text: str) -> str:
    p = tmp_path / name
    p.write_text(textwrap.dedent(text))
    return str(p)


def test_cli_end_to_end(tmp_path, capsys):
    spec = _write(tmp_path, "and3.esop", """
        .i 3
        .o 1
        111
    """)
    rc = main(["synth", spec, "-o", str(tmp_path / "c.json")])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Toffoli-count" in out

    rc = main(["verify", spec])
    assert rc == 0
    assert "VERIFIED" in capsys.readouterr().out

    rc = main(["export", spec, "--format", "qasm3"])
    assert rc == 0
    assert "OPENQASM 3.0" in capsys.readouterr().out


def test_cli_estimate_gidney(tmp_path, capsys):
    spec = _write(tmp_path, "and3.esop", ".i 3\n.o 1\n111\n")
    rc = main(["estimate", spec, "--toffoli-model", "gidney"])
    assert rc == 0
    assert "T-count" in capsys.readouterr().out


def test_cli_bench(tmp_path, capsys):
    rc = main(["bench"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "and-3" in out and "Toffoli-count" in out or "Toff" in out
