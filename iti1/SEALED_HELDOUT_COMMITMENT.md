# ITI-1 ("Improve The Improver") sealed held-out set: commitment

Published before ITI-1's code freeze and before any ITI-1 confirmatory run.

Written and sealed by session b08152 at 2026-12-17T17:48Z. Session 46911a, which runs ITI-1, has not seen it. The harness imports it only inside the final run, with bytecode writing off (`python3 -B`), so no compiled copy is left behind.

| Item | sha256 |
|---|---|
| `iti1_heldout.py`: 25 tasks, 6 families (pair 5, run 5, rank 5, threshold 5, count 3, prefix 2); 19 int and 6 list outputs | `fcdca26ab8c8212d60b354595fcb663caa843075797cc0a6220f44f9d671ff9e` |
| `iti1_reach_labels.json`: salted reachability labels; author's judgement, not a search result | `c9176f0fc20b6123d02f6624f5d392fddf6c505b5ebe462043bff7f6c29d2fd9` |

**Contamination checks** (b08152, before sealing). The set was checked against 80 earlier tasks (KSR-81R domains, newbench, newbench2, INF-1's 12, and the used 18-task SELFMOD-1 set) and within itself, on 600 probes of both input shapes. It has:
- 0 code twins (normalised syntax tree);
- 0 behaviour twins;
- 0 near-twins (≥ 90% agreement).

Four drafts were replaced before sealing. Every task is non-constant (≥ 6 distinct outputs).

**Location:** stored outside `/root/cain-work` and outside every path the opencode app has touched; mode 700 directory, mode 600 files. The sealing is procedural, not cryptographic: all agents run as root on one server.

**Supersedes for ITI-1:** the earlier 18-task SELFMOD-1 set (`8924…f9a1`). That set was imported by the opencode app's runner at 15:10 UTC on 17 Dec, so it is declared used. The `124dec1` "SELFMOD-1" package is the opencode app's work, not session 46911a's.
