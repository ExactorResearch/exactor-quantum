# Benchmarks

Two backends are benchmarked on the same oracle suite
(`exactor_quantum.benchmarks.suite`):

- **open** — `OpenESOPBackend` (minterm expansion + pairwise ESOP cube
  merging). Zero dependencies, fully reproducible.
- **exactor** — `ExactorCoreAdapter`, which shells out to the
  `esop_minimize` binary built from the private `exactor-core` crate.
  Exactor Core minimizes **SOP** covers; the adapter expands the result
  to an exact minterm ESOP, so numbers are comparable but reflect the
  SOP→ESOP conversion cost.

Run::

    python benchmarks/run_benchmarks.py                    # open backend
    EXACTOR_CORE_BIN=/path/to/esop_minimize \
        python benchmarks/run_benchmarks.py --backend exactor

Raw outputs: `results.json` (open), `results_exactor.json` (exactor).
Every row was produced with `verify=True` (exhaustive equivalence check).

## Results (standard Toffoli model)

| oracle       | backend | Toffoli | T-count | T-depth | qubits |
|--------------|---------|---------|---------|---------|--------|
| and-3        | open    | 3       | 21      | 14      | 5      |
| and-3        | exactor | 3       | 21      | 14      | 5      |
| and-6        | open    | 9       | 63      | 41      | 11     |
| and-6        | exactor | 9       | 63      | 41      | 11     |
| majority-3   | open    | 3       | 21      | 15      | 4      |
| majority-3   | exactor | 12      | 84      | 58      | 5      |
| half-adder   | open    | 3       | 21      | 15      | 4      |
| half-adder   | exactor | 3       | 21      | 15      | 4      |
| full-adder   | open    | 15      | 105     | 73      | 6      |
| full-adder   | exactor | 24      | 168     | 116     | 6      |
| or-3         | open    | 6       | 42      | 28      | 5      |
| or-3         | exactor | 21      | 147     | 103     | 5      |
| parity-6     | open    | 288     | 2016    | 1410    | 11     |
| parity-6     | exactor | 288     | 2016    | 1410    | 11     |
| surface-d3   | open    | 3840    | 26880   | 18946   | 17     |
| surface-d3   | exactor | 3840    | 26880   | 18946   | 17     |

## Takeaway

For functions whose ESOP cover is already compact (AND-k, parity,
adders' carry terms), both backends converge. Where ESOP structure
matters — majority, OR-3 — the SOP→minterm expansion inside the
exactor adapter loses the XOR cancellations and costs up to 4x more
Toffolis. This is exactly the gap a native ESOP minimizer in Exactor
Core would close; the `SolverBackend` interface is designed for that.
