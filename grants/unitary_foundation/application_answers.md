# Unitary Foundation Microgrant — Application Answers

> Paste-ready answers for the microgrant application form. Written for an
> independent researcher (no institutional affiliation assumed). All
> technical claims are backed by the public repository and reproducible
> benchmarks.

## Project Title

**exactor-quantum** — Verified ESOP Logic Synthesis for Fault-Tolerant
Quantum Resource Estimation

## One-liner

An open-source tool that compiles minimized boolean expressions (ESOP)
into reversible quantum oracles, formally verifies equivalence
exhaustively, and reports exact T-count / T-depth / Toffoli resource
estimates for fault-tolerant quantum computing.

## Problem Statement

Fault-tolerant quantum algorithms (Shor, quantum simulation, QEC
lattices) rely on large classical oracle subroutines. Estimating their
real cost — specifically the number of **non-Clifford T gates**, T-depth,
Toffoli-count and clean ancillas — is the bottleneck of credible
fault-tolerant resource estimation:

- **SOP synthesis is wasteful.** Compiling an OR-of-products cover into
  a reversible oracle requires an explicit OR-accumulation step per term
  (extra Toffoli + X gates + a clean ancilla per term). On our benchmark
  oracles this costs roughly **3x more T gates** than necessary.
- **ESOP is the right algebraic target** (XOR accumulation maps natively
  onto Toffoli targets), but existing open tooling does not connect ESOP
  minimization to reversible synthesis *and* formal verification in one
  reproducible pipeline.
- **Silent logic errors are unacceptable.** A single wrong cube in a
  minimized cover produces a plausible-looking but incorrect oracle —
  exactly the class of bug that invalidates published resource estimates.
  Existing flows offer no deterministic, constructive counterexample.

## Proposed Solution & Technical Differentiator

`exactor-quantum` is a zero-dependency Python pipeline:

1. **Parsers** for `.esop`/xespresso, Espresso `.pla` and `.blif`.
2. **Pluggable `SolverBackend`** — an open reference ESOP minimizer ships
  in-repo; a proprietary engine (Exactor Core) can be attached via a
  documented CLI adapter without compromising openness.
3. **ESOP → MCX synthesis**: each product term becomes one
  multi-controlled Toffoli targeting the output qubit (XOR is native).
4. **Barenco-style clean-ancilla decomposition** of MCX into
  {X, CNOT, Toffoli} with a shared ancilla pool.
5. **Deterministic estimator** with selectable Toffoli cost models:
  `standard` (exact 7-T Clifford+T expansion, ASAP-scheduled T-depth) and
  `gidney` (analytical 4-T temporary-AND model).
6. **Formal verifier**: bit-parallel exhaustive simulation of *all*
  `2^n` assignments; on mismatch it returns a constructive
  counterexample (assignment, expected vs. actual output bit).
7. **Standard exports**: OpenQASM 2.0, OpenQASM 3.0 and Qiskit source.

**Differentiators vs. state of the art:** Tweedledum/RevKit synthesize
reversible circuits but do not verify against a spec nor emit FT resource
metrics; Qiskit synthesis does not consume minimized ESOP covers; ABC/ESPRESSO
minimize but stop at the cover. We are, to our knowledge, the first
open tool chaining *minimized ESOP → verified reversible oracle → exact
Clifford+T resource table → standard QASM export*.

## Deliverables & Milestones (3–6 months)

| Milestone | Deliverable | Measurable target |
|---|---|---|
| M1 (mo 1–2) | v0.2 release | Multi-output ESOP support; `SolverBackend` plugin docs; RevLib oracle import |
| M2 (mo 2–3) | Improved ESOP backend | Exorlink-style reduction; benchmark delta vs. v0.1 on ≥10 oracles |
| M3 (mo 3–4) | Scalability | Verification + estimation to n≤24 inputs; benchmark suite ≤5 min CI |
| M4 (mo 4–5) | JOSS submission | `paper.md` submitted; DOI assigned |
| M5 (mo 5–6) | Community | Metriq benchmark tables published; Discord/community feedback loop; v0.2 tagged |

**Budget justification ($4,000):** ~120 hours of specialized work —
formal-methods engineering, benchmark infrastructure, scientific
writing (JOSS paper), and community integration (Metriq, Qiskit/OpenQASM
ecosystem). No hardware or cloud costs; funds cover engineering time only.

## Open-Source & Community Impact

- **License:** MIT, zero runtime dependencies — `pip install` works
  anywhere, fully reproducible.
- **Ecosystem fit:** OpenQASM 2.0/3.0 output plugs directly into Qiskit,
  Qualtran, and FT resource-estimation pipelines (e.g., Azure Quantum
  resource estimators, Litinski-style lattice surgery studies).
- **Metriq:** benchmark tables (T-count, T-depth, Toffoli-count, qubit
  count on named oracles) formatted for direct submission — reproducible
  via `benchmarks/run_benchmarks.py`.
- **JOSS:** manuscript in JOSS format included in-repo (`paper/`);
  submission planned within the grant period.
- **Verification as a service:** the counterexample-producing verifier
  is usable standalone to audit third-party oracle synthesis.
