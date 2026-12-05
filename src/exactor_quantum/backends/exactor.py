"""Optional adapter for the proprietary Exactor Core minimizer.

Exactor Core is **not** part of this repository. This adapter shells out
to an external ``exactor-core`` CLI (or a user-provided command) that
accepts an ESOP file path and prints a minimized ESOP on stdout.

Wire format (documented contract)::

    Input  : xespresso-style file, ``.i n`` / ``.o m`` header, then one
             block of cube strings per output separated by a line ``---``.
    Output : same format — ``.i n`` / ``.o m`` header followed by one
             block of cube strings per output separated by ``---``.

Configuration::

    backend = ExactorCoreAdapter(command=["exactor-core", "minimize"])

The adapter is never invoked unless explicitly instantiated, so the
public pipeline remains 100% open-source and reproducible.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from ..core.spec import Cube, LogicSpec
from .base import SolverBackend

_SEPARATOR = "---"


def _cube_to_token(cube: Cube, n: int) -> str:
    lits = dict(cube.literals)
    return "".join(str(lits[v]) if v in lits else "-" for v in range(n))


def spec_to_esop_text(spec: LogicSpec) -> str:
    """Serialise a spec to the adapter wire format."""
    lines = [f".i {spec.n_inputs}", f".o {spec.n_outputs}"]
    for cover in spec.esop:
        lines.append(_SEPARATOR)
        for cube in cover:
            lines.append(_cube_to_token(cube, spec.n_inputs))
    return "\n".join(lines) + "\n"


def esop_text_to_covers(text: str, n_inputs: int, n_outputs: int) -> list[list[Cube]]:
    """Parse the adapter wire format into per-output cube lists."""
    covers: list[list[Cube]] = []
    current: list[Cube] | None = None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("."):
            continue
        if line == _SEPARATOR:
            current = []
            covers.append(current)
            continue
        if current is None:
            current = []
            covers.append(current)
        for tok in line.split():
            lits = tuple(
                (i, int(ch)) for i, ch in enumerate(tok[:n_inputs]) if ch in "01"
            )
            current.append(Cube(lits))
    if len(covers) == 1 and n_outputs > 1:
        raise RuntimeError(
            "exactor-core output has 1 cover but spec has "
            f"{n_outputs} outputs"
        )
    if len(covers) != n_outputs:
        raise RuntimeError(
            f"exactor-core output has {len(covers)} covers, expected {n_outputs}"
        )
    return covers


class ExactorCoreAdapter(SolverBackend):
    name = "exactor-core"

    def __init__(self, command: list[str] | None = None, timeout: int = 300):
        # Default: `exactor-core minimize <input.esop>` prints ESOP to stdout.
        self.command = command or ["exactor-core", "minimize"]
        self.timeout = timeout

    def minimize(self, spec: LogicSpec) -> list[list[Cube]]:
        text = spec_to_esop_text(spec)
        with tempfile.NamedTemporaryFile(
            "w", suffix=".esop", delete=False, encoding="utf-8"
        ) as fh:
            fh.write(text)
            in_path = fh.name
        try:
            cmd = [c.replace("{input}", in_path) for c in self.command] + [in_path]
            proc = subprocess.run(
                cmd, capture_output=True, text=True, timeout=self.timeout
            )
            if proc.returncode != 0:
                raise RuntimeError(
                    f"exactor-core failed ({proc.returncode}): {proc.stderr.strip()}"
                )
            return esop_text_to_covers(
                proc.stdout, spec.n_inputs, spec.n_outputs
            )
        finally:
            Path(in_path).unlink(missing_ok=True)
