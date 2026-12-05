# Gate decompositions and cost models

## MCX -> {X, CNOT, Toffoli} (Barenco clean-ancilla AND ladder)

An MCX with `k` positive controls `c1..ck` and target `t`:

- `k = 0` -> `X(t)`
- `k = 1` -> `CNOT(c1, t)`
- `k = 2` -> `CCX(c1, c2, t)` (Toffoli)
- `k >= 3` -> allocate `k-2` clean ancillas `a1..a_{k-2}`:

```
a1  = c1 AND c2          CCX(c1, c2, a1)
a_i = a_{i-1} AND c_{i+1}  CCX(a_{i-1}, c_{i+1}, a_i)   for i = 2..k-2
t  ^= a_{k-2} AND c_k    CCX(a_{k-2}, c_k, t)
# uncompute in reverse order
```

Cost: `2k - 3` Toffolis, `k - 2` clean ancillas, 0 CNOTs.
Negative-polarity controls are wrapped in `X` gates (self-inverse).

## Toffoli -> Clifford+T ("standard" model)

```
H(t)
CX(c2,t); Tdg(t)
CX(c1,t); T(t)
CX(c2,t); Tdg(t)
CX(c1,t); T(c2); T(t)
H(t)
CX(c1,c2); T(c1); Tdg(c2); CX(c1,c2)
```

- T-count: 7 (each `T`/`Tdg` counts as one)
- CNOT count: 6, H count: 2
- Verified by exhaustive state-vector simulation in
  `tests/test_toffoli.py`.

## "gidney" model (analytical)

Follows Gidney's *temporary logical AND* construction: computing an AND
into an ancilla costs 4 T; uncomputation uses measurement + classical
feed-forward (no T). Each Toffoli is therefore costed at **4 T** with an
estimated **2 T-depth layers**. This is an estimate for comparison
purposes, not a unitary gate decomposition — the generated circuits
remain the unitary `standard`-model circuits.

## Metrics

- `t_count`: number of `T`/`Tdg` gates in the expanded primitive circuit.
- `t_depth`: ASAP scheduling layers containing at least one `T`/`Tdg`.
- `depth`: total ASAP layers of the primitive circuit.
- `qubits`: inputs + outputs + clean ancillas.
