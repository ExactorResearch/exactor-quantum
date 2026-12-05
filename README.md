# exactor-quantum

Verified logic synthesis of **quantum oracles** for **fault-tolerant
resource estimation**. The tool compiles minimized boolean expressions
(ESOP / SOP covers from `.esop`, `.pla`, `.blif` or xespresso files)
into reversible oracle circuits built from CNOT and multi-controlled
Toffoli (MCX) gates, then reports exact deterministic resource counts —
T-count, T-depth, Toffoli-count, CNOT-count and qubit usage — and
*formally verifies* that the generated circuit is logically equivalent
to the specification.

> Scope: this project targets **fault-tolerant** quantum computing
> (surface-code era). It does not target or claim NISQ execution.

## Architecture

```
            .esop / .pla / .blif / xespresso
                          |
                   [ parsers ]
                          v
                  LogicSpec (ESOP)
                          |
              [ SolverBackend ]  <-- pluggable minimizer
                |            \
        OpenESOPBackend   ExactorCoreAdapter (optional, external CLI)
                          v
               [ synthesizer ]   ESOP cube -> MCX(target=output)
                          v
                    Circuit (MCX level)
              /          |            \
     [ verifier ]  [ estimator ]   [ exporters ]
   bit-parallel        T-count,      OpenQASM 2.0/3.0,
   equivalence +       T-depth,      Qiskit source
   counterexamples     Toffoli, ...
```

The whole pipeline — parsers, open reference backend, synthesizer,
decomposer, estimator, exporters and verifier — is 100% open source
(MIT) with **zero runtime dependencies**. `Exactor Core` is a
proprietary minimizer that plugs in through the `SolverBackend`
interface; it is never required.

## Installation

```bash
pip install -e .
# optional extras
pip install -e ".[dev]"       # pytest + rich (demo)
pip install -e ".[qiskit]"    # validate exported circuits with Qiskit
```

## Quickstart

```bash
# 1. Synthesize and estimate a 3-input AND oracle
exactor-quantum synth examples/and3.esop -o and3.circuit.json

# 2. Formal verification (exhaustive, reports counterexample on failure)
exactor-quantum verify examples/and3.esop
# -> VERIFIED: 0 logical discrepancies (8 assignments)

# 3. Export to OpenQASM 3.0
exactor-quantum export examples/and3.esop --format qasm3 > and3.qasm

# 4. Run the benchmark suite
exactor-quantum bench
```

### ESOP input format

```
.i 3          # number of inputs
o 1           # number of outputs
111           # one product term per line (0/1 literals, - or x = don't care)
1-1
.e
```

Terms are XORed. `.pla` (Espresso SOP) and `.blif` (`.names` gates) are
also accepted; SOP covers are converted to an exact minterm ESOP.

## Resource estimation models

MCX gates with `k >= 3` controls are decomposed with a Barenco-style
clean-ancilla AND ladder (`2k - 3` Toffolis, `k - 2` ancillas). Two
Toffoli cost models are available via `--toffoli-model`:

| model      | T per Toffoli | T-depth per Toffoli | notes                        |
|------------|---------------|---------------------|------------------------------|
| `standard` | 7             | exact (Clifford+T)  | default; unitary             |
| `gidney`   | 4             | 2 (estimate)        | measurement-assisted AND     |

See `docs/decompositions.md` for the exact gate sequences.

## Formal verification

`exactor-quantum verify` simulates the MCX-level circuit on **all**
`2^n` input assignments simultaneously (big-integer bitmasks) and
compares each output qubit against the spec truth table. Practical up to
~20 inputs; larger circuits should use the estimator plus spot-checks.
On mismatch, a constructive counterexample (input assignment, expected
vs. actual output bit) is printed.

## Development

```bash
pytest            # full suite (< 1 s)
python benchmarks/run_benchmarks.py --verify
```

## License

MIT — see `LICENSE`.
