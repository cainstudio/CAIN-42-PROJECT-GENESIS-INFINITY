# CAUSAL FAILURE ANALYSIS — unified synthesis of all self-improvement results (17 Dec 2026)

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`

This is Phase 1: a forensic synthesis of every self-improvement experiment produced this session, to find the *common* causal mechanism behind the repeated nulls — not to describe them one by one.

## 1. What was tested, and the verdict (all measured, all published)

| Experiment | Mechanism changed | Verdict |
|---|---|---|
| Toy C++ swap (original) | numeric improver policy | NULL — objective flat (degenerate parent P0 = 0 gain) |
| Headroom diagnostic | re-parented to I0, variance-reduced meta-eval | gradient real: I0 → HAND ≈ +9pp dev / +3.6pp protected |
| Local hill-climb meta-improver | single-point mutation of improver | NULL (−0.14pp); **compute control won (+1.2pp, p=0.03)** |
| Coordinated evolutionary meta-improver | crossover + multi-slot mutation | NULL at feasible budgets; eval-noise dominated |
| Real micro-IR inventor swap | learned search prior (feature counts) | **D1/D2/D3 FAIL; D2 = 0.0000 exactly; E (efficiency) passes** |
| Evaluator fidelity | visible vs protected scorer | visible scorers 100% reward-hacked; protected safe |

## 2. The two consistent findings

**(i) The only reproducible gains are compute and search-ordering.** In the toy substrate, +1.2pp from 2× solver budget (p=0.03) with meta-improvement null. In the micro-IR substrate, E passes (1.45× fewer ops via reordering) but D1/D3 fail. Both are *first-order*: they change cost, not the machinery's capability.

**(ii) Learned "improvement content" is information-free.** D2 = 0.0000: a randomly shuffled prior reproduces the learned prior exactly. And no meta-improver reproduced the hand-designed HAND. Two independent substrates, same signature: **there is no non-degenerate "improvement machinery" here whose improvement can carry measurable signal.**

## 3. The unified root cause (a structural claim, not a search-tuning claim)

The substrates share a design property: **the "improvement machinery" is a fixed object with almost no degrees of freedom.**

- Toy C++: the improver is a 22-number policy over 18 fixed operators; "improving it" = reordering/perturbing those numbers.
- Micro-IR: the inventor is a fixed grammar + enumeration; "improving it" = reordering the enumeration (a prior over feature counts).

In both cases, "improve the improver" collapses to "reorder the improver," and **reordering is information-free** (D2 = 0) or unclimbable (reachability gap). The reachability gap and the D2 null are the *same* phenomenon: there is no rich, editable machinery whose modification changes *what improvements are possible*, as opposed to *how fast* a fixed machinery enumerates.

## 4. What this is and is not

- It is **not** a proof that RSI is impossible. It is evidence that these two substrates cannot exhibit it, because their improvement machinery has too few degrees of freedom.
- The field's positive results (Darwin Gödel Machine, Huxley-Gödel Machine, AIDE², MASS — see `frontier-review/`) all operate on **editable harness/code with a strong generative model**, where "improving the improver" means editing actual code (tools, memory, search policies) that changes behavior substantially. None of them improves a 22-number policy or a fixed grammar.

## 5. The genuine next direction (hypothesis + falsifiable test)

**Hypothesis H (structural):** improver-improvement requires a substrate whose *improvement machinery itself is a rich, editable, executable object* (grammar, operators, evaluation schedule — not just an enumeration order).

**Falsifiable test:** in the micro-IR engine, make the inventor's own *search grammar and operators* mutable objects, and ask whether autonomous modification of that grammar produces a successor that beats the frozen grammar under matched compute on held-out tasks. This is the "improver-edits-inventor" experiment (Experiment Five in the earlier plan). It is the *only* remaining mechanism that is structurally different from what has failed, because it changes the machinery's degrees of freedom rather than its ordering.

This is a hypothesis, not a predicted success. If the editable grammar also yields no information-bearing improvement (its shuffled-content control is null), then the conclusion strengthens to: **improver-improvement signal in these substrates is absent, and a richer generative substrate is required** — which is a real scientific result about where RSI evidence can and cannot come from.

*Footer:* `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external replications: 0`
