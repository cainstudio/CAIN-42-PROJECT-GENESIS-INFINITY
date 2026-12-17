# Stage 2 development results (17 Dec 2026; development seeds only, no held-out task used)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED** · internal study

## 1. Were the RSI-SO-2 "inventions" new capabilities? (`expressible.py`, output `EXPRESSIBLE_OUTPUT.txt`)

Programs written in the **frozen V0 micro-IR only** (no V5/V6 code), checked through the frozen fail-closed gate `ops.evaluate` (train, validation + adversarial, novelty check, test):

| Task | V0-only program | Seeds solved |
|---|---|---|
| nb_dev_window_span / nb_window_span | difference of WINDOW_REDUCE max and min, piped into a running max | 20/20 and 20/20 |
| nb_dev_regime / nb_seg_regime | latch SEQ_SCAN (`if_ge`) piped into a change counter (`if_neq`) | 20/20 and 20/20 |
| nb_dev_window_kth / nb_window_kth | none found (not searched exhaustively) | — |

Also confirmed: each held-out task runs the **same Python function** as its development twin.
**Reading:** V5's WINDOW_SPAN and LATCH_TRANSITIONS made existing programs reachable within budget. They did not make new programs expressible. V6 (WINDOW_KTH) may be a real extension.

## 2. Can a generic inventor reach them without hand-written families? (`generic_inventor.py`, `dev_cost.py`)

Bottom-up enumeration over the frozen V0 vocabulary with observational-equivalence pruning. No family or task names. Adapted technique (Udupa et al. 2013; Albarghouthi et al. 2013), not original.

| Version | nb_dev_regime (seeds 560001, 560002) | nb_dev_window_span |
|---|---|---|
| v1: build all depth-3 pairs, then heads | solved at 107,858 and 106,375 ops | not reached in 200,000 ops (both seeds) |
| v2: iterative deepening (heads on depth 2 first) | solved at 36,458 and 36,165 ops | not reached in 3,000,000 ops (seed 560001; seed 560002 stopped by hand) |

For comparison, the hand-written V5 family is given 400 ops. The v1 numbers were read from the console; their log was not saved. The v2 log is `GENERIC_COST_DEV.log`.
**Reading:** the hand families work as a **search prior** worth more than 1000× compute on window span and about 90× on regime.

## 3. What this changed

`STAGE2_PLAN_DRAFT.md` (generic v hand families) was **not frozen**. The finding above turned the question into: *can the inventor learn that prior from its own verified inventions, and does it transfer to unseen functions?* That is **GENESIS-INF-1** (`../inf1/PLAN.md`, frozen at commit cfe727b before its seed round).
