"""Core boolean-function model shared by parsers, backends and the synthesizer.

A :class:`LogicSpec` describes a multi-output boolean oracle in **ESOP**
(Exclusive-OR Sum of Products) form: for each output bit, a list of cubes
(product terms) whose values are XORed together. ESOP is the canonical
internal representation because a product term maps directly onto a
multi-controlled Toffoli (MCX) gate whose target is XOR-accumulated.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Cube:
    """A product term: conjunction of literals ``(var_index, value)``.

    ``value`` is 1 for a positive literal and 0 for a negative literal.
    An empty cube is the constant-1 term.
    """

    literals: tuple[tuple[int, int], ...] = ()

    @staticmethod
    def from_string(s: str, n_inputs: int | None = None) -> "Cube":
        """Parse a cube string of ``0``/``1``/``-``/``x`` characters.

        ``-`` and ``x``/``X`` denote don't-care positions. When ``n_inputs``
        is given the string is padded/truncated to that length.
        """
        lits = []
        for i, ch in enumerate(s.strip()):
            if ch in "01":
                lits.append((i, int(ch)))
        if n_inputs is not None and len(s.strip()) != n_inputs:
            raise ValueError(
                f"cube '{s}' has length {len(s.strip())}, expected {n_inputs}"
            )
        return Cube(tuple(lits))

    def covers(self, assignment: int) -> bool:
        """True iff the cube covers the input assignment (bitmask)."""
        for var, val in self.literals:
            if ((assignment >> var) & 1) != val:
                return False
        return True

    def __str__(self) -> str:  # pragma: no cover - debug helper
        if not self.literals:
            return "1"
        parts = []
        for var, val in self.literals:
            parts.append(("" if val else "!") + f"x{var}")
        return " ".join(parts)


@dataclass
class LogicSpec:
    """Multi-output boolean oracle in ESOP form.

    ``esop[j]`` is the list of cubes XORed to produce output ``j``.
    """

    n_inputs: int
    n_outputs: int
    esop: list[list[Cube]] = field(default_factory=list)
    source_format: str = "esop"
    name: str = "oracle"

    def __post_init__(self) -> None:
        if len(self.esop) != self.n_outputs:
            raise ValueError(
                f"expected {self.n_outputs} output covers, got {len(self.esop)}"
            )

    # ------------------------------------------------------------------ #
    # Evaluation / truth tables                                        #
    # ------------------------------------------------------------------ #

    def output_bit(self, output: int, assignment: int) -> int:
        acc = 0
        for cube in self.esop[output]:
            acc ^= 1 if cube.covers(assignment) else 0
        return acc

    def truth_table(self, output: int) -> int:
        """Return the truth table of ``output`` as a bitmask of length 2**n.

        Bit ``i`` of the returned integer is the function value at the
        assignment whose bits are ``i`` (bit 0 = variable x0).
        """
        n = 1 << self.n_inputs
        tt = 0
        for a in range(n):
            if self.output_bit(output, a):
                tt |= 1 << a
        return tt

    def cube_count(self) -> int:
        return sum(len(c) for c in self.esop)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "n_inputs": self.n_inputs,
            "n_outputs": self.n_outputs,
            "source_format": self.source_format,
            "esop": [
                [[list(lit) for lit in cube.literals] for cube in cover]
                for cover in self.esop
            ],
        }

    @staticmethod
    def from_dict(d: dict) -> "LogicSpec":
        esop = [
            [Cube(tuple((int(v), int(p)) for v, p in cube)) for cube in cover]
            for cover in d["esop"]
        ]
        return LogicSpec(
            n_inputs=d["n_inputs"],
            n_outputs=d["n_outputs"],
            esop=esop,
            source_format=d.get("source_format", "esop"),
            name=d.get("name", "oracle"),
        )
