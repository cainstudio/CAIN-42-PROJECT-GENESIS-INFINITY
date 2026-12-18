# CAIN-43 RSI programme: improve the improver

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · SECOND-ORDER RSI: NOT ESTABLISHED · MULTI-GENERATIONAL COMPOUNDING: NOT ESTABLISHED · INDEPENDENT SCIENTIFIC REPLICATION: NOT OBTAINED**

Outside checks so far: Darla Brown made a signed, self-declared independent re-run of the frozen KSR-81R *engine* (not a test of an RSI hypothesis); Amanda made a signed, paid review of published files (not a re-run). Everything in this directory is an **internal study** by Claude sessions (AI agents) on one server.

## What CAIN is, in one paragraph

CAIN's research engine is a symbolic program-induction system. It solves small integer-sequence tasks from input/output examples, using strategies written in a small strategy language. An *improver* edits those strategies and accepts edits that test better. The question here is whether the improver can also improve **itself**: its own proposal, testing and acceptance rules. And whether those changes lead to further improvement, beating equal-compute controls on tasks it never saw.

## What has been tested, and what was shown

| Question | Status | Where |
|---|---|---|
| Does a better fixed search procedure help? | Yes, first-order, on unseen seeds of the same task families (Stream V2: +0.150 at 0.67× compute, re-executed 90/90) | `audit/` |
| Does the improver get better at improving (first order)? | **NOT ESTABLISHED.** IMPROVER-1: better improver of solvers, but not self-caused; SELFMOD-1, IMPROVER-2, INF-1, KSR-154: failed | `audit/` |
| Second-order RSI? | **NOT ESTABLISHED.** Null wherever tested (RSI-SO-1 +0.020, CI crossing 0; KSR-81R corrected +0.0433 below its 0.05 bar) | `audit/` |
| Compounding across generations? | **NOT ESTABLISHED.** KSR-155: G4 = one-shot | `audit/` |
| Autonomous invention? | **NOT ESTABLISHED.** KSR-165–167: human-provided primitives or compositions | `audit/` |
| ITI-1: improver edits its strategy *and its own rules*, G0–G4, 19 arms, sealed tasks | **RUNNING** (frozen 92a2521, drand round 6738895) | [`../iti1/`](../iti1/) |
| Why does the improver accept so few edits? | Measured on development data: edit gains on one split do not predict gains on the next (r = −0.02) | `diagnostics/`, `bottlenecks/` |

## Layout

| Folder | Contents |
|---|---|
| `audit/` | `RSI_MASTER_EVIDENCE_AUDIT.md` (study by study, from primary files), `RSI_MASTER_EVIDENCE_LEDGER.json` (machine-readable, 22 studies × 18 fields) and its generator |
| `bottlenecks/` | `RSI_CRITICAL_BOTTLENECKS.md`, `RSI_RESEARCH_PRIORITY_MATRIX.json`, `RSI_IMPROVER_COMPONENT_MAP.json` |
| `mechanisms/` | `RSI_CANDIDATE_MECHANISMS.json` (CM-1 … CM-6, each with a falsifiable prediction), `RSI_DISCOVERY_CONTROL_MATRIX.md` (draft) |
| `diagnostics/` | Development-only measurements behind the bottleneck ranking, with code |
| `rsi-improver-001/` | The next preregistered study (draft, not frozen): ITI-1's control coverage against the mandate's arms, and the task interface for the new sealed family set |
| `TASK_LEDGER.md` | Every task: status, files, tests, commit, blocker |

## How to check

- Integrity: `sha256sum -c SHA256SUMS.txt` in this directory. A pass means the files are the published ones, not that any hypothesis is true.
- ITI-1: `../iti1/README.md` (plan, frozen code, scorers, pilot).
- Re-run the diagnostics: `diagnostics/*.py` need the CAIN engine modules; `cain/ksr81r` is public in `cainstudio/cain-43-independent-reproduction`; `cain/meta_v3` and `cain/rsi42` are **not yet public** (licence decision pending with the copyright holder), so outsiders can re-score but not yet re-execute.

## How to challenge

Open an issue in this repository naming the file, the claim and the reason. Negative findings are kept; corrections are additive, never overwrites.
