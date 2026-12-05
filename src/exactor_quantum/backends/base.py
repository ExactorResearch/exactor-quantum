"""Solver backend interface."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..core.spec import Cube, LogicSpec


class SolverBackend(ABC):
    """A boolean minimizer producing an ESOP cover per output.

    Implementations must return ``list[list[Cube]]`` of length
    ``spec.n_outputs``. The returned ESOP must be *functionally
    equivalent* to ``spec``; equivalence is checked independently by the
    verifier, never trusted from the backend.
    """

    name: str = "abstract"

    @abstractmethod
    def minimize(self, spec: LogicSpec) -> list[list[Cube]]:
        """Return a minimized ESOP cover for every output of ``spec``."""
        ...

    def minimize_spec(self, spec: LogicSpec) -> LogicSpec:
        """Convenience wrapper returning a new :class:`LogicSpec`."""
        return LogicSpec(
            n_inputs=spec.n_inputs,
            n_outputs=spec.n_outputs,
            esop=self.minimize(spec),
            source_format=f"{spec.source_format}+{self.name}",
            name=spec.name,
        )
