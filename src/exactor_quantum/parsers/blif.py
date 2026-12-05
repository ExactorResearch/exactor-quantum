"""Parser for Berkeley Logic Interchange Format (BLIF), ``.names`` only.

Each ``.names`` block defines a single-output boolean function of its
input nets via a truth-table body. Nets are evaluated in file order, so
later blocks may reference earlier ones. The cover of each primary output
is expanded to minterms (exact ESOP).
"""

from __future__ import annotations

from ..core.spec import Cube, LogicSpec


def _expand_minsets(cube: Cube, n_inputs: int) -> list[Cube]:
    covered = {v for v, _ in cube.literals}
    free = [i for i in range(n_inputs) if i not in covered]
    minterms = []
    for mask in range(1 << len(free)):
        lits = list(cube.literals)
        for j, var in enumerate(free):
            lits.append((var, (mask >> j) & 1))
        minterms.append(Cube(tuple(sorted(lits))))
    return minterms


def parse_blif(path: str) -> LogicSpec:
    inputs: list[str] = []
    outputs: list[str] = []
    # net -> python function: assignment tuple (over primary inputs) -> bit
    env: dict[str, object] = {}

    lines = []
    with open(path, "r", encoding="utf-8") as fh:
        for raw in fh:
            line = raw.split("#", 1)[0].strip()
            if line:
                lines.append(line)

    i = 0
    while i < len(lines):
        parts = lines[i].split()
        cmd = parts[0].lower() if parts else ""
        i += 1
        if cmd == ".inputs":
            inputs.extend(parts[1:])
        elif cmd == ".outputs":
            outputs.extend(parts[1:])
        elif cmd == ".names":
            nets = parts[1:]
            if not nets:
                continue
            out = nets[-1]
            in_nets = nets[:-1]
            table: dict[str, int] = {}
            default = "0"
            while i < len(lines):
                tok = lines[i]
                i += 1
                if tok.startswith("."):
                    i -= 1
                    break
                if " " in tok:
                    lhs, rhs = tok.split(None, 1)
                    table[lhs] = int(rhs)
                else:
                    default = tok
            env[out] = (tuple(in_nets), table, default)
        # .gate / .latch / .subckt unsupported -> skipped silently

    if not outputs:
        raise ValueError(f"no .outputs declared in {path}")
    n_inputs = len(inputs)
    input_index = {name: idx for idx, name in enumerate(inputs)}

    def eval_net(name: str, assignment: tuple[int, ...]) -> int:
        if name in input_index:
            return assignment[input_index[name]]
        node = env.get(name)
        if node is None:
            raise ValueError(f"undefined net '{name}' in {path}")
        in_nets, table, default = node  # type: ignore[misc]
        key = "".join(str(eval_net(n, assignment)) for n in in_nets)
        return table.get(key, int(default))

    esop: list[list[Cube]] = []
    for out in outputs:
        cubes: list[Cube] = []
        for a in range(1 << n_inputs):
            assignment = tuple((a >> b) & 1 for b in range(n_inputs))
            if eval_net(out, assignment):
                cubes.append(
                    Cube(tuple((v, assignment[v]) for v in range(n_inputs)))
                )
        esop.append(cubes)

    return LogicSpec(
        n_inputs=n_inputs,
        n_outputs=len(outputs),
        esop=esop,
        source_format="blif",
        name=path,
    )
