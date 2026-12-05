# Contributing

A few ground rules:

- Keep the public pipeline dependency-free (stdlib only) unless a
  feature really needs an optional extra.
- Add tests under `tests/` — the suite should stay green and fast
  (well under 30 s).
- Don't commit benchmark numbers you didn't get from
  `benchmarks/run_benchmarks.py`. If a number needs Exactor Core,
  mark it `[PENDING_EXACTOR_CORE_BENCHMARK]`.
- Docs and comments in clear technical English.

Run `pytest` before opening a PR.
