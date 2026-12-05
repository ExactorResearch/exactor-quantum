"""Built-in benchmark oracles and reproducible benchmark runner."""

from .suite import ORACLES, build_spec, run_benchmarks

__all__ = ["ORACLES", "build_spec", "run_benchmarks"]
