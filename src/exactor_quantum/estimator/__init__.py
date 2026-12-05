"""Resource estimation (T-count, T-depth, Toffoli, CNOT, qubits)."""

from .estimator import T_MODELS, estimate

__all__ = ["T_MODELS", "estimate"]
