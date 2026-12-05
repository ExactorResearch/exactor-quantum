# Usage

## Input formats

### `.esop` / xespresso

```
.i 4
o 1
11-- 1-1-
.e
```

- `.i n` sets the input count, `.o m` the output count. Both are
  optional and get inferred if missing.
- Each line lists cube strings; `-`, `x` or `X` means don't care.
- Terms are XORed. For multi-output files, put a comment line containing
  "output" or a bare `---` between output sections.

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

`.names` blocks with several inputs take a binary truth-table body.
SOP covers are converted to an exact minterm ESOP — covered assignments
are deduplicated first so the OR semantics survive the XOR form.

## Commands

```bash
exactor-quantum synth spec.esop -o circ.json     # circuit as JSON
exactor-quantum verify spec.esop                  # exhaustive check
exactor-quantum estimate spec.esop                # resource table
exactor-quantum export spec.esop --format qasm3   # OpenQASM 3.0
exactor-quantum export spec.esop --format qiskit  # Python/Qiskit source
exactor-quantum bench                             # built-in suite
```

Flags: `--backend open|exactor|none`,
`--toffoli-model standard|gidney`.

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
        return spec.esop   # list[list[Cube]], one cover per output
```

Whatever a backend returns gets checked independently by the verifier,
so a broken minimizer can't quietly produce a wrong circuit.
