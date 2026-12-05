# API reference

## `exactor_quantum.core`

- `Cube(literals)` — a product term, literals are `(var, value)` pairs.
  `Cube.from_string("10-")`, `cube.covers(assignment)`.
- `LogicSpec(n_inputs, n_outputs, esop, ...)` —
  `truth_table(output) -> int` bitmask, `output_bit(output, a)`,
  `cube_count()`, `to_dict()/from_dict()`.
- `Circuit(n_qubits, n_inputs, n_outputs, gates, name)` —
  `add(Gate)`, `counts()`.
- `Gate(controls, polarity, target)` — `Gate.x(t)`, `Gate.cx(c,t)`,
  `Gate.mcx(controls, target, polarity)`.

## `exactor_quantum.parsers`

`parse_esop(path)`, `parse_pla(path)`, `parse_blif(path)`,
`parse_file(path)`. All return a `LogicSpec`.

## `exactor_quantum.backends`

- `SolverBackend` — `minimize(spec) -> list[list[Cube]]`,
  `minimize_spec(spec) -> LogicSpec`.
- `OpenESOPBackend` — minterm expansion plus fixed-point pairwise ESOP
  cube merging (`esop_reduce`).
- `ExactorCoreAdapter(command=[...])` — external CLI adapter; wire
  format documented in `backends/exactor.py`.

## `exactor_quantum.synthesizer`

- `synthesize_esop(spec, backend=None) -> Circuit`
- `synthesize_sop(n_inputs, sop, name) -> Circuit` — naive OR-accumulate
  baseline used for comparisons.
- `decompose_mcx_into_ccx(circuit) -> (gates, n_qubits)`
- `toffoli_clifford_t(c1, c2, t) -> [Primitive]`

## `exactor_quantum.estimator`

`estimate(circuit, toffoli_model="standard"|"gidney") -> dict` with keys
`qubits, inputs, outputs, ancillas, x_count, cnot_count,
toffoli_count, mcx_gates, t_count, t_depth, depth` (plus
`primitive_*` counts under the standard model).

## `exactor_quantum.verifier`

- `verify_circuit(spec, circuit) -> VerifyResult`
- `verify_spec_equiv(a, b) -> VerifyResult`
- `VerifyResult(ok, checked, counterexample, mismatched_outputs)`

## `exactor_quantum.exporters`

`to_qasm2(circuit)`, `to_qasm3(circuit)`, `to_qiskit(circuit)`,
`export(circuit, fmt)` with `fmt` in `{qasm2, qasm3, qiskit}`.

## `exactor_quantum.benchmarks`

`ORACLES`, `build_spec(name)`, `run_benchmarks(...)`.
