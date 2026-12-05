"""Open reference ESOP backend.

Provides two operations, both exact (equivalence preserving):

1. **Minterm expansion** of don't-care cubes (already done by parsers).
2. **ESOP cube merging**: two cubes that differ in exactly one variable
   polarity — ``a·b`` and ``a·b'`` — XOR to ``a``. Iterating this rule
   to a fixed point is the classic "exorlink-1" style reduction and is
   cheap enough for the small/medium oracles used in tests and demos.

This backend is intentionally simple: it exists so the whole pipeline is
reproducible with zero external dependencies. Large-scale minimization is
delegated to :class:`ExactorCoreAdapter`.
"""

from __future__ import annotations

from ..core.spec import Cube, LogicSpec
from .base import SolverBackend


def _lits_dict(cube: Cube) -> dict[int, int]:
    return dict(cube.literals)


def _merge_pair(a: Cube, b: Cube) -> Cube | None:
    """Return the merged cube if ``a XOR b`` collapses to a single cube.

    Two cubes merge iff they mention exactly the same variables and
    differ in exactly one polarity (ESOP rule ``ab ^ ab' = a``).
    """
    da, db = _lits_dict(a), _lits_dict(b)
    if da.keys() != db.keys():
        return None
    diff = [v for v in da if da[v] != db[v]]
    if len(diff) != 1:
        return None
    v = diff[0]
    merged = tuple(sorted((var, val) for var, val in da.items() if var != v))
    return Cube(merged)


def esop_reduce(cubes: list[Cube]) -> list[Cube]:
    """Greedy fixed-point ESOP reduction by pairwise cube merging."""
    cubes = list(dict.fromkeys(cubes))  # dedupe, keep order
    changed = True
    while changed:
        changed = False
        for i in range(len(cubes)):
            for j in range(i + 1, len(cubes)):
                merged = _merge_pair(cubes[i], cubes[j])
                if merged is not None:
                    cubes = [c for k, c in enumerate(cubes) if k not in (i, j)]
                    cubes.append(merged)
                    changed = True
                    break
            if changed:
                break
    return cubes


class OpenESOPBackend(SolverBackend):
    name = "open-esop"

    def minimize(self, spec: LogicSpec) -> list[list[Cube]]:
        return [esop_reduce(cover) for cover in spec.esop]
