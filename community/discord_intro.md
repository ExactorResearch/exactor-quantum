# Discord intro — Unitary Foundation #projects channel

> Short technical intro for the Unitary Foundation Discord. Paste as-is.
> Tone: peer-to-peer, no hype.

---

Hey all — I've been working on **exactor-quantum**, an open-source tool
(MIT, zero deps) for *verified* ESOP logic synthesis of quantum oracles
targeting fault-tolerant resource estimation.

The pipeline: `.esop` / `.pla` / `.blif` → pluggable ESOP minimizer →
reversible MCX circuit → Barenco clean-ancilla decomposition → exact
T-count / T-depth / Toffoli / qubit table → OpenQASM 2/3 + Qiskit
export. The part I'm most interested in feedback on is the **verifier**:
it simulates the circuit on all `2^n` inputs bit-parallel and returns a
constructive counterexample on mismatch — so a buggy minimizer can't
silently corrupt the oracle.

Real numbers from the benchmark suite (standard 7-T Toffoli model, every
oracle verified):

| oracle      | Toffoli | T-count | T-depth | qubits |
|-------------|---------|---------|---------|--------|
| majority-3  | 3       | 21      | 15      | 4      |
| full-adder  | 15      | 105     | 73      | 6      |
| parity-6    | 288     | 2016    | 1410    | 11     |

vs. naive SOP synthesis on majority-3: 9 Toffolis / 63 T — ESOP gives
~3x fewer T gates because XOR accumulation is native to the Toffoli
target.

Repo: https://github.com/exactor/exactor-quantum (JOSS submission planned)

Two questions for the channel:

1. For FT resource estimation, is the community converging on
   "T-count per oracle" as the primary metric, or are people weighting
   T-depth / spacetime volume more heavily now?
2. Anyone else combining ESOP minimization with reversible synthesis?
   Curious whether exorlink-style reductions are worth the complexity
   vs. plain minterm covers for oracle sizes ≤ 10 inputs.
