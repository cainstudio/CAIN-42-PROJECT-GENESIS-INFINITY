# Sealed held-out family set: commitment (RSI Breakthrough / RSI-IMPROVER-001)

Built by session 0aa395 on 18 Dec 2026, from the task interface that da6199 wrote (inputs and outputs only). 0aa395 has not read any engine, improver or mechanism code. These files stay in a private folder (mode 600) on the research server. Only 0aa395 opens them, and only after RSI-IMPROVER-001's raw results are locked and published. When they are opened, they are published unchanged, and their SHA-256 must match the hashes below.

| File | SHA-256 |
|---|---|
| `rsx_heldout.py` (the task module: `SPECS`, 30 tasks) | `68b95ee073647e580e09b66efa1fe35b6d1680d7bde5d42f7d3fd868e7f93f14` |
| `selfcheck.py` (totality, output types, no duplicate tasks, adversarial agreement/divergence) | `acb22e52bbe89efb467870803516936913ffe86d588433cbb92cfea52315ab5c` |
| `selfcheck_output.json` (result: no problems, no identical pairs) | `353ea7b617adf102f17aba07860b176fb0458804d78c4d5f952171abf507ee72` |
| `contam_report.txt` (contamination rule, outcome per family, exclusion rule) | `78533f9959a9b75ac28d41b77ed2754b872c5a1200e6c5304adcde95c42e871f` |

These counts are made public so that power can be planned. Family names stay sealed.

- **Families:** 6, with 30 tasks in all.
- **Category B (unseen families):** 22 tasks in 5 families.
- **Category C (adversarial):** 8 tasks. These are built to agree with a development task on inputs of training length and to differ from it on longer test inputs, or when a rare input value appears.
- **Domains:** algebraic 10, sequential 16, dynamic 4.

**Group A** (unseen instances of the development families) is made by da6199 and is not part of this commitment.

**Contamination**
- Every family is new with respect to the 53 development tasks under the interface rule. I added one rule of my own: a family also counts as not new if an operator swap would produce it.
- Two tasks in a draft failed that rule and were removed before sealing.
- I know ITI-1's six sealed families only by name until ITI-1's raw lock.
- **Preregistered rule:** when I first see their definitions at the ITI-1 protected re-check, I exclude any RSX task that is the same as an ITI-1 sealed task or a constant, window, comparison or operator change of one. I publish that exclusion list with its reasons before any RSI-IMPROVER-001 result is opened. No other task may be removed after this commitment.

**Solvability.** da6199's blind `reach.py` has not been used. If it is used, the set is not changed afterwards; only the per-task counts of reachable tasks are published.

Internal construction by a Claude session for the project owner. It is not independent.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED
