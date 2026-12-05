# Gate decompositions and cost models

## MCX → {X, CNOT, Toffoli}: Barenco clean-ancilla AND ladder

An MCX with `k` controls `c1..ck` and target `t`:

- `k = 0` → `X(t)`
- `k = 1` → `CNOT(c1, t)`
- `k = 2` → `CCX(c1, c2, t)`
- `k ≥ 3` → allocate `k − 2` clean ancillas `a1..a_{k−2}`:

```
a1  = c1 AND c2               CCX(c1, c2, a1)
a_i = a_{i-1} AND c_{i+1}     CCX(a_{i-1}, c_{i+1}, a_i)   i = 2..k-2
t  ^= a_{k-2} AND c_k         CCX(a_{k-2}, c_k, t)
# uncompute the ladder in reverse
```

Cost: `2k − 3` Toffolis, `k − 2` clean ancillas, no CNOTs. Ancillas are
shared across all MCX gates in the circuit because each ladder is
uncomputed back to `|0>`.

Negative-polarity controls get `X` gates wrapped around the whole MCX —
the literal still acts as a control, the X just flips the qubit's
polarity for the duration of the gate.

## Toffoli → Clifford+T ("standard" model)

```
H(t)
CX(c2,t); Tdg(t)
CX(c1,t); T(t)
CX(c2,t); Tdg(t)
CX(c1,t); T(c2); T(t)
H(t)
CX(c1,c2); T(c1); Tdg(c2); CX(c1,c2)
```

- T-count: 7 (T and Tdg each count once)
- CNOT count: 6, H count: 2
- Checked by exhaustive state-vector simulation in
  `tests/test_toffoli.py`.

## "gidney" model

This one's analytical, not a gate list. Gidney's temporary logical AND
computes an AND into an ancilla with 4 T gates; uncomputation uses
measurement plus classical feed-forward, so it costs no T. We therefore
price each Toffoli at 4 T with an estimated 2 T-depth layers. It's a
comparison estimate, not a unitary decomposition — the circuits we
export are always the unitary `standard`-model ones.

## Metrics

- `t_count` — number of `T`/`Tdg` gates after expansion.
- `t_depth` — ASAP scheduling layers containing at least one T/Tdg.
- `depth` — total ASAP layers of the primitive circuit.
- `qubits` — inputs + outputs + clean ancillas.
