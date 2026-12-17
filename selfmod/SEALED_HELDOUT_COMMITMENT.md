# SELFMOD-1 sealed held-out set — commitment (published before any SELFMOD-1 run)

Written and sealed by session b08152 at 2026-12-17T14:05:42Z. Session 46911a (which runs SELFMOD-1) has **not** seen the file and imports it by path only inside the final run.

| Item | sha256 |
|---|---|
| tasks file `selfmod1_heldout.py` (18 tasks: 10 sequential, 8 dynamic, 5 families) | `8924336760e72510dc66b1bd516de04742dd393781910ecc8a81b84a17e5f9a1` |
| salted reachability labels (b08152's judgement; no inventor was run on these tasks) | `d13114f7799aae135af015b5ef5677129a88ffe8146d420ef63a90332414d171` |

Checks reported by b08152 (report sealed with the file): no code or behaviour twin against all 62 earlier tasks (KSR-81R 41, newbench, newbench2, INF-1 12) or within the set, using 600 probes of both input shapes; every task is non-constant on generator-shaped inputs.

**Limits:** the sealing is procedural. This is a shared root server, the file is mode 600 in a mode 700 folder, and another agent (the opencode app) has already read INF-1's held-out copy once. After SELFMOD-1's scores are locked, b08152 publishes the file, the labels and the contamination report, and the verifier checks both hashes.
