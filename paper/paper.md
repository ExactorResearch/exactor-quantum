---
title: "exactor-quantum: Verified ESOP Logic Synthesis for Fault-Tolerant Quantum Resource Estimation"
authors:
  - name: Exactor  # TODO: replace with author name before submission
    orcid: 0000-0000-0000-0000  # TODO: replace with real ORCID
date: 2026-12-05
repository: https://github.com/exactor/exactor-quantum  # TODO: update to real repo URL
archive: https://github.com/exactor/exactor-quantum/archive/v0.1.0.zip  # TODO: update to tagged release
license: MIT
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

`exactor-quantum` turns minimized boolean expressions into quantum
oracle circuits and checks them. It reads ESOP covers (xespresso,
`.esop`), Espresso PLA files and BLIF netlists, minimizes the covers
through a pluggable backend, compiles each product term into a
multi-controlled Toffoli (MCX) gate on the output qubit, and decomposes
those into X/CNOT/Toffoli with clean ancillas. It then reports
T-count, T-depth, Toffoli-count, CNOT-count and qubit usage under two
Toffoli cost models: an exact 7-T Clifford+T expansion and Gidney's
4-T temporary-AND model. A bit-parallel verifier checks the circuit
against the spec on all `2^n` inputs and returns a constructive
counterexample when it fails. Circuits export to OpenQASM 2.0, OpenQASM
3.0 and Qiskit source. The package is pure Python with no runtime
dependencies.

# Statement of need

Fault-tolerant resource estimates come down to one question: how many
non-Clifford gates does each boolean oracle inside the algorithm cost?
Two things make that harder than it should be.

The first is synthesis overhead. An SOP cover mapped to reversible
logic needs an OR-accumulation step per term — an extra Toffoli, two X
gates and a clean ancilla each time. ESOP doesn't have this problem:
XOR accumulation is native to the Toffoli target, so each product term
is just one MCX gate. On our benchmarks the SOP mapping costs roughly
three times more T gates for the same function.

The second is correctness. A wrong cube in a minimized cover gives a
circuit that looks reasonable and computes the wrong function. That
error class is silent, and it quietly invalidates downstream estimates.
Practitioners don't need another minimizer; they need an auditable
pipeline — minimized cover in, verified oracle out, exact resource
table, standard export. That is what this tool does. Verification is on
by default, and every benchmark number in the repo comes from scripts
that verify each oracle before reporting anything.

# State of the field

Each piece exists somewhere, but no single open tool covers the whole
path from minimized cover to verified resource table:

- **RevKit / RevLib** gives us the standard benchmark functions and
  mature reversible-synthesis flows, including an ESOP-based synthesis
  method and SAT-based equivalence checking. What it doesn't do is
  report Clifford+T resource tables (T-count, T-depth) under FT cost
  models, and its ESOP path targets reversible gates rather than
  verified oracle circuits.
- **Tweedledum** (part of the EPFL logic synthesis libraries, alongside
  the fault-tolerant-oriented `caterpillar`) offers strong
  SAT-based synthesis and T-count optimization, but doesn't consume
  minimized ESOP covers as input and doesn't verify equivalence against
  the source specification.
- **ABC / ESPRESSO** are the reference minimizers and the upstream of
  our file formats. They stop at the two-level cover — no circuits, no
  resource numbers.
- **Qiskit** transpiles unitaries but doesn't accept ESOP covers and
  doesn't prove oracle equivalence.

`exactor-quantum` sits in the gap: ESOP in, verified reversible oracle
out, exact FT table, QASM export. The `SolverBackend` interface lets
stronger minimizers (including proprietary ones) plug in without
breaking openness — the verifier re-checks whatever the backend returns.

# Architecture, synthesis and formal verification

The pipeline is `parsers → LogicSpec (ESOP) → SolverBackend →
synthesizer → Circuit (MCX level) → {verifier, estimator, exporters}`.

Parsers handle `.esop`/xespresso, `.pla` and BLIF `.names`. SOP inputs
are converted to an exact minterm ESOP: covered assignments are
deduplicated first, so OR semantics survive the XOR representation.

Synthesis maps each product term to one MCX gate on its output qubit.
Negative literals are X-wrapped and kept explicit in the gate record.
MCX gates with `k ≥ 3` controls are decomposed with a Barenco-style
clean-ancilla AND ladder (`2k − 3` Toffolis, `k − 2` shared ancillas);
`k ≤ 2` maps directly to X/CNOT/Toffoli.

The verifier simulates the circuit on all `2^n` assignments at once with
big-integer bitmasks (comfortable to ~20 inputs) and decodes the first
mismatching assignment into a counterexample. The estimator expands
Toffolis into the standard 7-T Clifford+T sequence for exact counts and
ASAP-scheduled T-depth, or applies the Gidney 4-T model as an estimate.

# Resource estimation benchmarks

Numbers come from `benchmarks/run_benchmarks.py` and live in
`benchmarks/results.json`. The suite covers classical functions
(AND-k, OR-3, parity, majority), adders and surface-code-motivated
parity checks. All 11 oracles verify end-to-end (`verified=True`).

| oracle       | inputs | cubes | Toffoli | T-count | T-depth | qubits |
|--------------|--------|-------|---------|---------|---------|--------|
| and-6        | 6      | 1     | 9       | 63      | 41      | 11     |
| parity-6     | 6      | 32    | 288     | 2016    | 1410    | 11     |
| majority-3   | 3      | 3     | 3       | 21      | 15      | 4      |
| half-adder   | 2      | 3     | 3       | 21      | 15      | 4      |
| full-adder   | 3      | 7     | 15      | 105     | 73      | 6      |

Parity benchmarks use unminimized minterm covers — parity's ESOP size
is inherently `2^(n-1)`, so these numbers are the worst case and a good
argument for stronger backends. The table ships with the repo, CI
regenerates it, and it's already formatted for Metriq.

# Acknowledgements

Independent research project. Thanks to the Unitary Foundation
microgrant program for supporting this work, and to the Qiskit/OpenQASM
and RevKit communities for the open specs it builds on.

# References

See `paper.bib`.
