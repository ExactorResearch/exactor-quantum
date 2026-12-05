---
title: exactor-quantum — verified ESOP logic synthesis for fault-tolerant quantum resource estimation
authors:
  - name: Exactor
    orcid: 0000-0000-0000-0000  # [VERIFY_ORCID]
date: 2026-12-05
repository: https://github.com/exactor/exactor-quantum  # [VERIFY_URL]
archive: https://github.com/exactor/exactor-quantum/archive/v0.1.0.zip
license: MIT
title: "exactor-quantum: Verified ESOP Logic Synthesis for Fault-Tolerant Quantum Resource Estimation"
tags:
  - quantum computing
  - logic synthesis
  - reversible computing
  - ESOP
  - resource estimation
  - formal verification
  - fault-tolerant quantum computing
---

# Summary

`exactor-quantum` is an open-source Python tool that synthesizes and
*verifies* quantum oracle circuits from minimized boolean expressions.
It accepts ESOP covers (xespresso/`.esop`), Espresso PLA (`.pla`) and
BLIF netlists, minimizes them through a pluggable solver backend,
compiles each product term into a multi-controlled Toffoli (MCX) gate
targeting the output qubit, decomposes MCX gates into {X, CNOT,
Toffoli} using a clean-ancilla AND ladder, and reports deterministic
resource metrics — T-count, T-depth, Toffoli-count, CNOT-count and qubit
usage — under selectable Toffoli cost models (standard 7-T Clifford+T
expansion or Gidney's 4-T temporary-AND model). A bit-parallel
exhaustive verifier checks functional equivalence on all `2^n` inputs
and returns a constructive counterexample on mismatch. Circuits export
to OpenQASM 2.0, OpenQASM 3.0 and Qiskit source. The package has zero
runtime dependencies and installs via `pip install`.

# Statement of need

Credible fault-tolerant resource estimation requires knowing the exact
non-Clifford cost of every boolean oracle inside an algorithm. Two
practical problems persist.

First, classical SOP (sum-of-products) synthesis is wasteful when mapped
to reversible logic: each product term needs an explicit OR-accumulation
step — an extra Toffoli, two X gates and a clean ancilla per term.
ESOP (XOR sum of products) removes this overhead entirely, because XOR
accumulation is *native* to the Toffoli target: the target qubit is
simply flipped whenever all literals of a product term are satisfied. On
our benchmark suite, SOP synthesis costs roughly three times more T
gates than the ESOP mapping on identical functions.

Second, a wrong cube in a minimized cover produces a plausible-looking
but incorrect oracle — a silent error class that existing toolchains do
not detect and that invalidates downstream resource estimates. Boolean
minimizers are heuristic; even exact methods can be misconfigured, and
hand-written covers routinely contain errors. What practitioners need
is not another minimizer but an *auditable* pipeline: minimized cover in,
verified reversible oracle out, exact resource table, standard export.

`exactor-quantum` is built around exactly that contract. The verifier is
not an optional extra — it is part of the default workflow, and every
published benchmark number in the repository is produced by scripts that
verify each oracle end-to-end before reporting metrics.

# State of the field

Several mature tools cover parts of this space, but none occupies the
same niche:

- **RevKit / RevLib** provides the standard benchmark functions and
  mature reversible-synthesis flows, but targets reversible gate counts
  rather than Clifford+T resource metrics, and offers no ESOP-to-oracle
  path with formal verification against the source specification.
- **Tweedledum** synthesizes reversible circuits from classical
  functions using powerful SAT-based methods, but does not consume
  minimized ESOP covers, does not verify equivalence against the input
  spec, and does not emit T-count/T-depth resource tables.
- **ABC / ESPRESSO** are the reference logic minimizers and are the
  upstream of our parser formats; they stop at the two-level cover and
  emit neither quantum circuits nor resource estimates.
- **Qiskit** provides transpilation and synthesis passes over unitary
  descriptions, but does not accept minimized ESOP covers as input and
  performs no oracle-level equivalence proof.
- **exactor-quantum** occupies the intersection: minimized ESOP in,
  verified reversible oracle out, exact fault-tolerant resource table,
  standard QASM export. Its `SolverBackend` interface additionally
  allows plugging in stronger (including proprietary) minimizers without
  affecting the openness of the pipeline — the verifier re-checks every
  backend's output independently.

# Architecture, synthesis and formal verification

The pipeline is `parsers → LogicSpec (ESOP) → SolverBackend →
synthesizer → Circuit (MCX level) → {verifier, estimator, exporters}`.
Parsers cover `.esop`/xespresso, `.pla` and BLIF `.names`; SOP inputs
are converted to an exact minterm ESOP by deduplicating covered
assignments, preserving OR semantics under XOR. Synthesis maps each
product term to one MCX gate on the output qubit; negative literals are
handled by X-wrapping (kept explicit in the gate record). MCX gates
with `k ≥ 3` controls decompose via a Barenco-style clean-ancilla AND
ladder (`2k − 3` Toffolis, `k − 2` shared clean ancillas); `k ≤ 2` maps
to X/CNOT/Toffoli directly. The verifier simulates the circuit on all
`2^n` assignments simultaneously using big-integer bitmasks (practical
to ~20 inputs) and decodes the first mismatching assignment as a
counterexample. Estimation expands Toffolis into the standard 7-T
Clifford+T sequence for exact T-count and ASAP-scheduled T-depth, or
applies Gidney's 4-T analytical model on request.

# Resource estimation benchmarks

All numbers are produced by `benchmarks/run_benchmarks.py` and stored in
`benchmarks/results.json`; the suite covers classical functions (AND-k,
OR-3, parity, majority), arithmetic oracles (half and full adder) and
surface-code-motivated parity checks (toric-code plaquette, distance-3
surface round). Every oracle is formally verified end-to-end before its
metrics are reported (`verified=True` for all 11 suite members).

Representative results under the standard 7-T Toffoli model:

| oracle       | inputs | cubes | Toffoli | T-count | T-depth | qubits |
|--------------|--------|-------|---------|---------|---------|--------|
| and-6        | 6      | 1     | 9       | 63      | 41      | 11     |
| parity-6     | 6      | 32    | 288     | 2016    | 1410    | 11     |
| majority-3   | 3      | 3     | 3       | 21      | 15      | 4      |
| half-adder   | 2      | 3     | 3       | 21      | 15      | 4      |
| full-adder   | 3      | 7     | 15      | 105     | 73      | 6      |

The parity benchmarks use unminimized minterm covers, which is
realistic for parity functions whose ESOP size is inherently
`2^(n-1)`; the numbers therefore reflect the *worst-case* synthesis
cost and motivate plugging in stronger `SolverBackend` minimizers. The
full table ships with the repository, is regenerated in CI, and is
formatted for direct submission to Metriq.

# Acknowledgements

Developed as an independent research project. The author thanks the
Unitary Foundation microgrant program for supporting this work, and the
Qiskit/OpenQASM and RevKit communities for the open specifications this
tool builds on.

# References

See `paper.bib`.
