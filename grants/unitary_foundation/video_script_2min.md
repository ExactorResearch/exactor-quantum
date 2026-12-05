# Video Script — 2 minutes (120 s)

> Production notes: record terminal capture of `demo/run_demo.py`
> (`python demo/run_demo.py`) full-screen at 1080p, 30 fps. Narration:
> clean voiceover or large burned-in subtitles. Keep each shot ~5–10 s.
> All numbers below come from a real run — do not retype them.

---

## 0:00 – 0:20 — The problem

**[SCREEN: title card "Fault-tolerant resource estimation"]**

> "Estimating the real cost of a fault-tolerant quantum algorithm means
> counting non-Clifford gates — T-count and T-depth — for every boolean
> oracle inside it. Today, that synthesis step is manual, error-prone,
> and — worst of all — silent. A single wrong product term produces a
> circuit that looks right and computes the wrong function."

**[SCREEN: terminal, `exactor-quantum demo`]**

## 0:20 – 1:10 — Live demo: SOP vs ESOP

> "Here is exactor-quantum. We load a majority oracle — a building block
> of adders and arithmetic — and synthesize it two ways."

**[SCREEN: demo output — resource table]**

> "Classic SOP synthesis needs an OR-accumulation step per term: nine
> Toffolis, sixty-three T gates. ESOP — XOR sum of products — maps
> natively onto Toffoli targets. Three Toffolis. Twenty-one T gates.
> A sixty-seven percent reduction — with zero ancillas."

**[SCREEN: scroll to OpenQASM 3.0 section]**

> "And the output is standard OpenQASM 3 — ready for Qiskit, ready for
> any fault-tolerant toolchain."

## 1:10 – 1:40 — Formal verification

**[SCREEN: `VERIFIED: 0 logical discrepancies` line, cursor highlights it]**

> "But counts are not enough — correctness is the contract. The
> verifier simulates the circuit on every single input — all eight
> assignments here — bit-parallel, exhaustively. If anything diverges,
> it doesn't just say 'fail': it hands you a constructive
> counterexample — the exact input, the expected bit, the wrong bit.
> No silent logic errors. Ever."

## 1:40 – 2:00 — Funding & close

> "exactor-quantum is open source — MIT, zero dependencies, on GitHub.
> A Unitary Foundation microgrant funds the next milestones: RevLib
> oracle benchmarks, a stronger ESOP minimizer backend, JOSS
> publication, and Metriq submissions — so the whole community gets
> trustworthy resource numbers. Link in the description."

**[SCREEN: repo URL + `pip install exactor-quantum` + tests passing]**

---

### Shot list (quick reference)

| Time  | Visual                              | Audio beat            |
|-------|-------------------------------------|-----------------------|
| 0:00  | Title card                          | Problem statement     |
| 0:08  | Terminal opens, demo starts         | "Here is…"            |
| 0:25  | SOP vs ESOP table                   | 9→3 Toffoli, 67%      |
| 0:50  | QASM3 output                        | Standard export       |
| 1:10  | VERIFIED line                       | Counterexample point  |
| 1:40  | Repo / pip install / tests          | Milestones + close    |
