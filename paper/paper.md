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
practical problems persist. First, classical SOP (sum-of-products)
synthesis is wasteful when mapped to reversible logic: each product term
needs an explicit OR-accumulation step (an extra Toffoli, two X gates and
a clean ancilla per term). On our benchmark suite this costs roughly
three times more T gates than an ESOP mapping, where XOR accumulation is
native to the Toffoli target. Second, a wrong cube in a minimized cover
produces a plausible-looking but incorrect oracle — a silent error class
that existing toolchains do not detect. `exactor-quantum` addresses both:
ESOP-native synthesis plus an exhaustive verifier that returns
constructive counterexamples, all feeding a reproducible resource table
suitable for Metriq submission.

# State of the field

- **RevKit / RevLib** provides the standard benchmark functions and
  reversible-synthesis flows, but targets reversible gate counts rather
  than Clifford+T resource metrics, and offers no ESOP-to-oracle path
  with formal verification.
- **Tweedledum** synthesizes reversible circuits from classical
  functions but does not minimize in ESOP form nor verify against the
  specification.
- **ABC / ESPRESSO** are the reference logic minimizers; they stop at
  the two-level cover and do not emit quantum circuits or resource
  estimates.
- **Qiskit** provides transpilation and synthesis passes, but consumes
  high-level descriptions rather than minimized ESOP covers and does
  not perform oracle-level equivalence proofs.
- **exactor-quantum** occupies the intersection: minimized ESOP in,
  verified reversible oracle out, exact FT resource table, standard
  QASM export. The `SolverBackend` interface additionally allows
  plugging in stronger proprietary minimizers without affecting
  openness.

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

All numbers are produced by `benchmarks/run_benchmarks.py` and stored
in `benchmarks/results.json`; the suite covers classical functions
(AND-k, OR-3, parity, majority), arithmetic (half/full adder) and
surface-code-motivated parity oracles. Every oracle is formally
verified end-to-end (`verified=True`). Example (standard model):
majority-3 synthesizes to 3 Toffolis / 21 T / T-depth 15 on 4 qubits,
versus 9 Toffolis / 63 T / T-depth 45 on 7 qubits for naive SOP
synthesis — a 67% T-count reduction. The full table ships with the
repository and is resubmitted to Metriq.

# Acknowledgements

Developed as an independent research project. The author thanks the
Unitary Foundation microgrant program for supporting this work, and the
Qiskit/OpenQASM and RevKit communities for the open specifications this
tool builds on.

# References

See `paper.bib`.
