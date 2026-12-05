# Metriq benchmark table — exactor-quantum v0.1.0

**Task:** Boolean oracle synthesis (ESOP → reversible MCX circuit)
**Method:** ESOP product term → multi-controlled Toffoli; Barenco
clean-ancilla AND-ladder decomposition (`2k−3` Toffolis per k-control
MCX, shared clean ancilla pool); Toffoli cost model `standard` (7-T
Clifford+T expansion, ASAP-scheduled T-depth).
**Dataset:** built-in oracle suite (`benchmarks/suite.py`), all oracles
formally verified end-to-end.
**Reproduce:** `python benchmarks/run_benchmarks.py --json out.json`
(or `exactor-quantum bench --json out.json` after `pip install -e .`).

| Oracle        | In | Out | ESOP cubes | Toffoli-count | CNOT-count | T-count | T-depth | Qubits |
|---------------|----|-----|-----------|---------------|------------|---------|---------|--------|
| and-3         | 3  | 1   | 1         | 3             | 0          | 21      | 14      | 5      |
| and-5         | 5  | 1   | 1         | 7             | 0          | 49      | 32      | 9      |
| and-6         | 6  | 1   | 1         | 9             | 0          | 63      | 41      | 11     |
| or-3          | 3  | 1   | 7         | 6             | 0          | 42      | 28      | 5      |
| parity-4      | 4  | 1   | 8         | 40            | 0          | 280     | 194     | 7      |
| parity-6      | 6  | 1   | 32        | 288           | 0          | 2016    | 1410    | 11     |
| majority-3    | 3  | 1   | 3         | 3             | 0          | 21      | 15      | 4      |
| half-adder    | 2  | 2   | 3         | 3             | 0          | 21      | 15      | 4      |
| full-adder    | 3  | 2   | 7         | 15            | 0          | 105     | 73      | 6      |
| toric-plaquette-4 | 4 | 1 | 8         | 40            | 0          | 280     | 194     | 7      |
| surface-d3    | 9  | 1   | 256       | 3840          | 0          | 26880   | 18946   | 17     |

Notes:

- Parity oracles use unminimized minterm covers (ESOP size `2^(n-1)` is
  inherent for parity under this cover style); they represent the
  worst-case synthesis cost.
- `surface-d3` models a distance-3 surface-code round as a 9-input
  parity check — a stress benchmark, not a production QEC circuit.
- CNOT-count is 0 because all ESOP cubes here have ≥2 literals; single-
  literal cubes would emit CNOTs directly.
- Alternative `gidney` cost model available via
  `--toffoli-model gidney` (4 T / Toffoli, measurement-assisted).
