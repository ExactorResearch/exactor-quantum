# Contributing

Contributions welcome. Please:

1. Keep the public pipeline dependency-free (stdlib only) unless a
   feature strictly requires an optional extra.
2. Add tests under `tests/` — the suite must stay green and fast (<30 s).
3. Never commit benchmark numbers that were not produced by
   `benchmarks/run_benchmarks.py` (or mark them
   `[PENDING_EXACTOR_CORE_BENCHMARK]`).
4. Write docs and comments in clear technical English.

Run `pytest` before opening a PR.
