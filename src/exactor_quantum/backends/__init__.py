"""Solver backends: pluggable ESOP minimizers.

The open-source repository ships a reference backend; proprietary or
external minimizers (e.g. Exactor Core) plug in through the same
:class:`SolverBackend` interface.
"""

from .base import SolverBackend
from .open_esop import OpenESOPBackend
from .exactor import ExactorCoreAdapter

__all__ = ["SolverBackend", "OpenESOPBackend", "ExactorCoreAdapter"]
