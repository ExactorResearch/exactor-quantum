"""Optional adapter for the proprietary Exactor Core minimizer.

Exactor Core is **not** part of this repository. This adapter talks to an
external ``esop_minimize`` binary (built from the private ``exactor-core``
crate) over stdin/stdout.

Wire format (documented contract)::

    Input  : ``.i n`` / ``.o m`` header, then one block of cube strings
             per output separated by a line ``---``. Cubes use ``0``/``1``
             literals and ``-``/``x`` for don't care; ESOP covers are XORed.
    Output : same format, but the cover is **SOP** (OR of products) —
             exactor-core minimizes two-level covers. The adapter expands
             each SOP cube to its covered minterms (deduplicated) so the
             returned cover is a valid ESOP.

The binary path is taken from ``EXACTOR_CORE_BIN`` or defaults to
``esop_minimize`` on PATH. The adapter is never invoked unless
explicitly instantiated, so the public pipeline remains 100% open-source
and reproducible.
"""

from __future__ import annotations

import os
import subprocess

from ..core.spec import Cube, LogicSpec
from .base import SolverBackend

_SEPARATOR = "---"
_MAX_EXPAND_INPUTS = 16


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


def _sop_cover_to_esop(cover: list[Cube], n: int) -> list[Cube]:
    """Expand an SOP cover (OR semantics) to an exact minterm ESOP."""
    covered: set[int] = set()
    for cube in cover:
        for a in range(1 << n):
            if cube.covers(a):
                covered.add(a)
    return [
        Cube(tuple((v, (a >> v) & 1) for v in range(n)))
        for a in sorted(covered)
    ]


def esop_text_to_covers(
    text: str, n_inputs: int, n_outputs: int
) -> list[list[Cube]]:
    """Parse wire format -> per-output cube lists, SOP expanded to ESOP."""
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
                (i, int(ch))
                for i, ch in enumerate(tok[:n_inputs])
                if ch in "01"
            )
            current.append(Cube(lits))
    if len(covers) != n_outputs:
        raise RuntimeError(
            f"exactor-core output has {len(covers)} covers, "
            f"expected {n_outputs}"
        )
    if n_inputs > _MAX_EXPAND_INPUTS:
        raise RuntimeError(
            f"SOP->ESOP expansion needs n <= {_MAX_EXPAND_INPUTS} "
            f"(got {n_inputs}); pipe through a dedicated ESOP minimizer"
        )
    return [_sop_cover_to_esop(c, n_inputs) for c in covers]


class ExactorCoreAdapter(SolverBackend):
    name = "exactor-core"

    def __init__(
        self,
        command: list[str] | None = None,
        timeout: int = 300,
    ):
        # Default: `esop_minimize` reads the wire format on stdin and
        # writes the minimized SOP cover on stdout.
        self.command = command or [
            os.environ.get("EXACTOR_CORE_BIN", "esop_minimize")
        ]
        self.timeout = timeout

    def minimize(self, spec: LogicSpec) -> list[list[Cube]]:
        text = spec_to_esop_text(spec)
        proc = subprocess.run(
            self.command,
            input=text,
            capture_output=True,
            text=True,
            timeout=self.timeout,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"exactor-core failed ({proc.returncode}): "
                f"{proc.stderr.strip()}"
            )
        return esop_text_to_covers(proc.stdout, spec.n_inputs, spec.n_outputs)
