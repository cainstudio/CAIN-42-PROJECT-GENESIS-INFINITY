# RECURSIVE IMPROVEMENT ARCHITECTURE

**Project Genesis V3 · Mission 7 · 17 December 2026**
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0**

The five experiments are one coordinated architecture, not five disconnected demos. This file states
the contract: each component is an existing artifact path, and each arrow is an existing or specified
evidence flow. The architecture is the loop; the experiments are the tests of whether the loop works.

## 1. Components

| # | Component | Responsibility | CAIN location |
|---|---|---|---|
| 1 | Discovery engine | find limitations / failure patterns | `cain/meta_v3` discovery lists; bottleneck map |
| 2 | Invention engine | generate candidate solutions | frozen V0 micro-IR + `inf1/inventor.py` |
| 3 | Improver engine | improve task-solving capability | `improve()` / inventor prior |
| 4 | Meta-improver engine | improve the improvement process | `inf1/lineage.py` (learned prior) |
| 5 | Independent evaluator | judge capability | fail-closed gate + dual scorers |
| 6 | Evaluator-fidelity monitor | detect evaluator corruption | Experiment 2 (preregistered) |
| 7 | Experimentation engine | run preregistered arms | `swap_run.py`, drand-seeded runners |
| 8 | Resource-allocation engine | bound compute | budget per task (ops), nice/sandbox |
| 9 | Selection & promotion engine | promote verified improvements | Experiment 3 acceptance path |
| 10 | Knowledge inheritance engine | preserve discoveries | `lineage.py`, prior transfer |
| 11 | Generational lineage manager | track generations | `ledger/lineage.json` |
| 12 | Independent verification engine | validate evidence | stdlib-only scorer + verifier |

## 2. The loop

```
OBSERVE → DISCOVER → HYPOTHESIZE → INVENT → MODIFY THE IMPROVER
  → EXPERIMENT → INDEPENDENTLY EVALUATE → VERIFY → ACCEPT OR REJECT
  → INHERIT → PRODUCE SUCCESSOR → TEST SUCCESSOR → IMPROVE THE IMPROVER AGAIN
```

Every component exchanges persistent, machine-readable evidence (JSONL rows with hashes and seeds),
so a discovery can become an invention, be tested, verified, inherited, and available to the next
generation — all auditable.

## 3. What is already connected vs what is new

- **Already connected:** discovery lists → invention → experimentation (runners) → verification
  (fail-closed gate, dual scorers) → inheritance (lineage ledger).
- **New in Genesis V3:** (1) selection rewritten to score *descendants* under matched compute
  (Experiment 1), (2) evaluator-fidelity monitoring (Experiment 2), (3) no-regression acceptance
  (Experiment 3), (4) break-even accounting (Experiment 4), (5) improver-edits-inventor (Experiment 5).

## 4. Governance invariant (unchanged)

`AGENT PROPOSES → CAIN DECIDES → MCPGATE ENFORCES → SYSTEM EXECUTES → EVIDENCE REMEMBERS.`
No authorization → no execution. No experimental agent may modify protected evaluation
infrastructure; no credentials enter public artifacts; every run is bounded, logged, and auditable.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`
