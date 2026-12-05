# Metriq benchmark table — exactor-quantum v0.1.0

**Task:** boolean oracle synthesis (ESOP → reversible MCX circuit)
**Method:** each ESOP product term → one multi-controlled Toffoli on the
output qubit; MCX decomposed with the Barenco clean-ancilla AND ladder
(`2k−3` Toffolis per k-control gate, shared ancilla pool). Toffoli cost
model: `standard` (exact 7-T Clifford+T expansion, ASAP T-depth).
**Dataset:** built-in oracle suite (`benchmarks/suite.py`), every oracle
verified end-to-end.
**Reproduce:** `python benchmarks/run_benchmarks.py --json out.json`

| Oracle           | In | Out | ESOP cubes | Toffoli-count | CNOT-count | T-count | T-depth | Qubits |
|------------------|----|-----|-----------|---------------|------------|---------|---------|--------|
| and-3            | 3  | 1   | 1         | 3             | 0          | 21      | 14      | 5      |
| and-5            | 5  | 1   | 1         | 7             | 0          | 49      | 32      | 9      |
| and-6            | 6  | 1   | 1         | 9             | 0          | 63      | 41      | 11     |
| or-3             | 3  | 1   | 7         | 6             | 0          | 42      | 28      | 5      |
| parity-4         | 4  | 1   | 8         | 40            | 0          | 280     | 194     | 7      |
| parity-6         | 6  | 1   | 32        | 288           | 0          | 2016    | 1410    | 11     |
| majority-3       | 3  | 1   | 3         | 3             | 0          | 21      | 15      | 4      |
| half-adder       | 2  | 2   | 3         | 3             | 0          | 21      | 15      | 4      |
| full-adder       | 3  | 2   | 7         | 15            | 0          | 105     | 73      | 6      |
| toric-plaquette-4| 4  | 1   | 8         | 40            | 0          | 280     | 194     | 7      |
| surface-d3       | 9  | 1   | 256       | 3840          | 0          | 26880   | 18946   | 17     |

Notes:

- The parity oracles run on unminimized minterm covers. Parity's ESOP
  size is `2^(n-1)` anyway, so these are worst-case numbers.
- `surface-d3` is a distance-3 surface-code round modeled as a 9-input
  parity check — a stress test, not a production QEC circuit.
- CNOT-count is 0 throughout because every cube here has ≥2 literals.
  A single-literal cube would emit a plain CNOT.
- `--toffoli-model gidney` gives the analytical 4-T alternative.
