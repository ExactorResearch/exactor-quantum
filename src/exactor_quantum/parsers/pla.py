"""Parser for Espresso ``.pla`` files (SOP semantics).

Body rows look like::

    1-0 1        # input cube "1-0" -> output bit 0 = 1
    01- 010      # with .o 3, output part has one char per output

SOP covers are expanded to minterms, yielding an equivalent ESOP
(disjoint cubes XOR = OR).
"""

from __future__ import annotations

from ..core.spec import Cube, LogicSpec


def _covered_assignments(cube_str: str, n_inputs: int) -> set[int]:
    """All assignments covered by a PLA cube string (OR semantics)."""
    lits = [(i, int(ch)) for i, ch in enumerate(cube_str) if ch in "01"]
    covered_vars = {v for v, _ in lits}
    free = [i for i in range(n_inputs) if i not in covered_vars]
    base = 0
    for v, val in lits:
        if val:
            base |= 1 << v
    out = set()
    for mask in range(1 << len(free)):
        a = base
        for j, var in enumerate(free):
            if (mask >> j) & 1:
                a |= 1 << var
        out.add(a)
    return out


def parse_pla(path: str) -> LogicSpec:
    n_inputs = n_outputs = None
    body_started = False
    sop: list[list[str]] = []  # raw input-cube strings per output

    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            if line.startswith("."):
                parts = line.split()
                cmd = parts[0].lower()
                if cmd == ".i" and len(parts) > 1:
                    n_inputs = int(parts[1])
                elif cmd == ".o" and len(parts) > 1:
                    n_outputs = int(parts[1])
                    sop = [[] for _ in range(n_outputs)]
                elif cmd == ".p":
                    body_started = True
                elif cmd == ".e":
                    break
                continue
            if not body_started:
                continue
            toks = line.split()
            if len(toks) < 2:
                continue
            in_cube, out_cube = toks[0], toks[-1]
            for o in range(n_outputs):
                if o < len(out_cube) and out_cube[o] == "1":
                    sop[o].append(in_cube)

    if n_inputs is None or n_outputs is None:
        raise ValueError(f"could not determine dimensions of {path}")

    # SOP -> ESOP: collect the *set* of covered assignments per output
    # (OR semantics), then emit each covered minterm exactly once so the
    # XOR cover equals the SOP function.
    esop: list[list[Cube]] = []
    for o in range(n_outputs):
        covered: set[int] = set()
        for tok in sop[o]:
            covered |= _covered_assignments(tok, n_inputs)
        esop.append(
            [
                Cube(tuple((v, (a >> v) & 1) for v in range(n_inputs)))
                for a in sorted(covered)
            ]
        )

    return LogicSpec(
        n_inputs=n_inputs,
        n_outputs=n_outputs,
        esop=esop,
        source_format="pla",
        name=path,
    )
