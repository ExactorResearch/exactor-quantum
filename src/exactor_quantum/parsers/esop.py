"""Parser for ESOP / xespresso files.

Format (per output, whitespace separated):

    .i 3
    .o 1
    1-0 0-1 111
    .e

Each token is a cube string of length ``n_inputs`` over ``0``/``1``
(literals) and ``-``/``x``/``X`` (don't care). Terms on a line are XORed.
"""

from __future__ import annotations

from ..core.spec import Cube, LogicSpec


def _parse_cube_token(tok: str) -> Cube:
    lits = []
    for i, ch in enumerate(tok):
        if ch in "01":
            lits.append((i, int(ch)))
    return Cube(tuple(lits))


def parse_esop(path: str) -> LogicSpec:
    n_inputs = n_outputs = None
    covers: list[list[Cube]] = []
    current: list[Cube] | None = None
    out_idx = 0

    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            stripped = raw.strip()
            # Section separator for multi-output files: a comment line
            # containing "output" or a bare "---" advances to the next
            # output cover.
            if stripped.startswith("#") or stripped == "---":
                if covers and ("output" in stripped.lower() or stripped == "---"):
                    out_idx += 1
                    if out_idx < len(covers):
                        current = covers[out_idx]
                continue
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
                    covers = [[] for _ in range(n_outputs)]
                    out_idx = 0
                    current = covers[0]
                elif cmd in (".ilb", ".ob", ".p", ".e", ".type"):
                    continue
                continue
            tokens = line.split()
            if current is None:
                # Implicit single-output file: first data line starts it.
                covers = [[]]
                current = covers[0]
            current.extend(_parse_cube_token(t) for t in tokens)

    if n_inputs is None:
        # Infer input count from the longest cube token seen.
        maxlen = 0
        with open(path, "r", encoding="utf-8") as fh:
            for raw in fh:
                line = raw.split("#", 1)[0].strip()
                if line and not line.startswith("."):
                    for tok in line.split():
                        maxlen = max(maxlen, len(tok))
        n_inputs = maxlen
    if n_outputs is None:
        n_outputs = 1
    if not covers:
        covers = [[] for _ in range(n_outputs)]

    return LogicSpec(
        n_inputs=n_inputs,
        n_outputs=n_outputs,
        esop=covers,
        source_format="esop",
        name=path,
    )
