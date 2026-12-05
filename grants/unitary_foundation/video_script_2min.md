# Video Script — 2 minutes

> Production notes: full-screen terminal capture of
> `python demo/run_demo.py` at 1080p/30fps. Clean voiceover or large
> burned-in subtitles. Every number below came from a real run — don't
> retype them.

---

## 0:00 – 0:20 — The problem

**[SCREEN: title card "Fault-tolerant resource estimation"]**

> "If you want to know what a fault-tolerant algorithm really costs,
> you have to count the non-Clifford gates in every boolean oracle it
> uses. Today that synthesis step is manual, and it fails silently — a
> single wrong product term gives you a circuit that looks fine and
> computes the wrong function."

**[SCREEN: terminal, demo starting]**

## 0:20 – 1:10 — Live demo: SOP vs ESOP

> "This is exactor-quantum. We load a majority oracle — a building
> block for adders and arithmetic — and synthesize it two ways."

**[SCREEN: resource table]**

> "SOP synthesis needs an OR step per term: nine Toffolis, sixty-three
> T gates. ESOP maps XOR straight onto the Toffoli target. Three
> Toffolis, twenty-one T gates. Two-thirds fewer T gates, and no
> ancillas at all."

**[SCREEN: QASM 3.0 output]**

> "The output is plain OpenQASM 3 — it drops into Qiskit or any
> fault-tolerant toolchain."

## 1:10 – 1:40 — Verification

**[SCREEN: VERIFIED line highlighted]**

> "Counts aren't the contract — correctness is. The verifier runs the
> circuit on every input, exhaustively. If something disagrees it
> doesn't just fail — it gives you the exact input, the expected bit,
> the wrong bit. No silent logic errors."

## 1:40 – 2:00 — Funding & close

> "exactor-quantum is MIT licensed, zero dependencies, on GitHub. A
> Unitary Foundation microgrant would fund the next steps: RevLib
> benchmarks, a stronger ESOP minimizer, a JOSS paper, and Metriq
> submissions — so everyone gets trustworthy resource numbers. Link in
> the description."

**[SCREEN: repo URL + pip install + tests passing]**

---

### Shot list

| Time  | Visual                          | Beat                  |
|-------|---------------------------------|-----------------------|
| 0:00  | Title card                      | Problem               |
| 0:08  | Terminal, demo starts           | "This is…"            |
| 0:25  | SOP vs ESOP table               | 9→3 Toffoli, ~3x T    |
| 0:50  | QASM3 output                    | Standard export       |
| 1:10  | VERIFIED line                   | Counterexample        |
| 1:40  | Repo / pip install / tests      | Milestones + close    |
