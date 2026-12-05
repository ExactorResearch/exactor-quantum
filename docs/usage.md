# Usage guide

## Input formats

### `.esop` / xespresso

```
.i 4
o 1
11-- 1-1- 1111
.e
```

- `.i n` inputs, `.o m` outputs (optional; inferred otherwise).
- Each subsequent line lists cube strings; `-`, `x`, `X` = don't care.
- Terms are XORed (ESOP semantics). For multi-output files, blocks are
  separated by `# output` comments (see `exactor` adapter format).

### `.pla` (Espresso SOP)

```
.i 3
.o 1
.ilb a b c
.ob f
.p 2 4
11- 1
1-1 1
.e
```

### `.blif`

```
.model f
.inputs a b
.outputs f
.names a b f
11 1
10 1
01 1
.end
```

`.names` with multiple inputs uses a binary truth-table body. SOP covers
are converted to an exact minterm ESOP (OR semantics preserved by
deduplicating covered minterms before XOR emission).

## Commands

```bash
exactor-quantum synth spec.esop -o circ.json     # circuit JSON
exactor-quantum verify spec.esop                  # exhaustive check
exactor-quantum estimate spec.esop                # resource table
exactor-quantum export spec.esop --format qasm3   # OpenQASM 3.0
exactor-quantum export spec.esop --format qiskit  # Python/Qiskit source
exactor-quantum bench                             # full suite
```

Options: `--backend open|exactor|none`, `--toffoli-model standard|gidney`.

## Python API

```python
from exactor_quantum.parsers import parse_file
from exactor_quantum.synthesizer.esop import synthesize_esop
from exactor_quantum.estimator import estimate
from exactor_quantum.verifier import verify_circuit
from exactor_quantum.exporters import to_qasm3

spec = parse_file("examples/and3.esop")
circ = synthesize_esop(spec)          # OpenESOPBackend by default
print(estimate(circ))
print(verify_circuit(spec, circ).summary())
open("out.qasm", "w").write(to_qasm3(circ))
```

## SolverBackend

```python
from exactor_quantum.backends.base import SolverBackend

class MyBackend(SolverBackend):
    name = "my-minimizer"
    def minimize(self, spec):
        return spec.esop  # list[list[Cube]] per output
```

The verifier independently checks every backend's output — a buggy
minimizer can never silently corrupt the circuit.
