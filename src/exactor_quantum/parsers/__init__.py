"""Input parsers for boolean oracle specifications.

Supported formats
-----------------
* ``.esop`` / xespresso — one product term per line; each line is a
  space-separated list of cube strings over ``0``/``1``/``-``/``x``.
  Terms are XORed (ESOP semantics). Optional ``.i <n>`` / ``.o <m>``
  header lines are honoured.
* ``.pla`` — Espresso PLA (SOP semantics). Header lines ``.i``, ``.o``,
  ``.ilb``, ``.ob``, ``.p`` and the ``.e`` terminator are supported.
* ``.blif`` — Berkeley Logic Interchange Format, ``.names`` gates only.
  Each ``.names`` block is evaluated as a truth table over its inputs;
  the final output cover is converted to minterms (a valid ESOP).

All parsers return a :class:`~exactor_quantum.core.LogicSpec` in ESOP
form. SOP inputs (PLA, BLIF) are expanded to minterms, which is an exact
ESOP because distinct minterms are disjoint and therefore XOR = OR.
"""

from __future__ import annotations

from .esop import parse_esop
from .pla import parse_pla
from .blif import parse_blif


def parse_file(path: str) -> "object":
    """Dispatch on file extension."""
    lower = path.lower()
    if lower.endswith((".esop", ".xesp")):
        return parse_esop(path)
    if lower.endswith(".pla"):
        return parse_pla(path)
    if lower.endswith(".blif"):
        return parse_blif(path)
    raise ValueError(f"unsupported input format: {path}")


__all__ = ["parse_esop", "parse_pla", "parse_blif", "parse_file"]
