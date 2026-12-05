# Discord intro — Unitary Foundation #projects

> Paste-ready message for the projects channel. Peer tone, no pitch.

---

Been working on **exactor-quantum** — MIT, zero deps, pure Python. It
takes minimized boolean functions (ESOP, also `.pla`/`.blif`) and turns
them into reversible oracle circuits, then proves they compute the right
function and prints exact T-count / T-depth / Toffoli numbers. Exports
to OpenQASM 2/3 and Qiskit.

Pipeline is `parsers → pluggable ESOP minimizer → MCX synthesis →
Barenco clean-ancilla decomposition → estimator + verifier → exporters`.
The verifier simulates all `2^n` inputs bit-parallel and hands you a
counterexample (exact input, expected vs actual bit) if anything
disagrees — so a buggy cover can't slip through silently.

Numbers from the built-in suite (standard 7-T Toffoli model, all
oracles verified):

| oracle      | Toffoli | T-count | T-depth | qubits |
|-------------|---------|---------|---------|--------|
| majority-3  | 3       | 21      | 15      | 4      |
| full-adder  | 15      | 105     | 73      | 6      |
| parity-6    | 288     | 2016    | 1410    | 11     |

Same majority-3 through naive SOP synthesis: 9 Toffolis / 63 T. ESOP
wins because XOR accumulation is free on a Toffoli target.

Repo: https://github.com/ExactorResearch/exactor-quantum — JOSS submission is on
the roadmap.

Two questions:

1. For FT resource estimation, is everyone still leading with T-count,
   or has spacetime volume / T-depth taken over as the headline metric?
2. Anyone else feeding ESOP covers into reversible synthesis? Wondering
   if exorlink-style cube merging is worth it at oracle sizes ≤10
   inputs or if minterm covers are good enough.
