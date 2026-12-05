# exactor-quantum

A small open-source tool for synthesizing quantum oracle circuits from
minimized boolean expressions, with formal verification and exact
fault-tolerant resource counts.

It reads ESOP covers (xespresso/`.esop`), Espresso PLA (`.pla`) and
BLIF netlists, runs them through a pluggable minimizer backend, compiles
each product term into a multi-controlled Toffoli (MCX) gate on the
output qubit, decomposes the MCX gates into X/CNOT/Toffoli with clean
ancillas, and reports T-count, T-depth, Toffoli-count, CNOT-count and
qubit usage under two Toffoli cost models. A verifier then checks the
circuit against the spec on every input assignment and prints a
counterexample if anything disagrees. Output goes to OpenQASM 2.0,
OpenQASM 3.0 or Qiskit source.

This is aimed at fault-tolerant quantum computing (surface-code era).
Nothing here claims NISQ execution.

## How it fits together

```
.esop / .pla / .blif / xespresso
        |
   [ parsers ]
        v
 LogicSpec (ESOP)
        |
 [ SolverBackend ]      <- pluggable minimizer
   |            \
OpenESOP    ExactorCoreAdapter (optional, external CLI)
        v
 [ synthesizer ]   ESOP cube -> MCX on the output qubit
        v
   Circuit (MCX level)
   /      |        \
verify  estimate  export
        |        |
 exhaustive   T-count,    OpenQASM 2.0/3.0,
 equivalence  T-depth,    Qiskit source
 + counterexample Toffoli
```

The whole pipeline is MIT licensed and has zero runtime dependencies.
Exactor Core is a proprietary minimizer that can plug in through the
`SolverBackend` interface; it is never required.

## Install

```bash
pip install -e .
pip install -e ".[dev]"       # pytest + rich (demo)
pip install -e ".[qiskit]"    # validate exported circuits with Qiskit
```

## Quickstart

```bash
# synthesize and estimate a 3-input AND oracle
exactor-quantum synth examples/and3.esop -o and3.circuit.json

# formal check (exhaustive, prints a counterexample on failure)
exactor-quantum verify examples/and3.esop
# -> VERIFIED: 0 logical discrepancies (8 assignments)

# export to OpenQASM 3.0
exactor-quantum export examples/and3.esop --format qasm3 > and3.qasm

# full benchmark suite
exactor-quantum bench
```

### ESOP input format

```
.i 3          # number of inputs
.o 1           # number of outputs
111           # one product term per line
1-1            # 0/1 are literals, - or x means don't care
.e
```

Terms are XORed. `.pla` (Espresso SOP) and `.blif` (`.names` gates) are
also accepted; SOP covers are expanded to an exact minterm ESOP.

## Resource estimation

MCX gates with `k >= 3` controls get decomposed with a Barenco-style
clean-ancilla AND ladder (`2k - 3` Toffolis, `k - 2` ancillas, shared
pool). `--toffoli-model` picks how each Toffoli is costed:

| model      | T per Toffoli | notes                                     |
|------------|---------------|-------------------------------------------|
| `standard` | 7             | exact 7-T Clifford+T expansion (default)  |
| `gidney`   | 4             | analytical, measurement-assisted AND      |

Gate sequences are written out in `docs/decompositions.md`.

## Verification

`exactor-quantum verify` simulates the circuit on all `2^n` inputs at
once using big-integer bitmasks. That is fine up to roughly 20 inputs;
beyond that, use the estimator. When the circuit disagrees with the
spec, the tool prints the failing assignment plus expected vs. actual
output bit.

## Development

```bash
pytest
python benchmarks/run_benchmarks.py --verify
```

## License

MIT. See `LICENSE`.
