# GENESIS-INF-1 scorers (recorded 2026-12-17T12:46:59Z, before drand round 6736165 and before any held-out run)

| Scorer | Author | Files (sha256) |
|---|---|---|
| A | session 46911a (runs the study) | inf1/score.py `2d15f49b04ec56deb6e6550aefab83022e381edf7e734f118e81e3bacd80f538` |
| B | session cbace5 (independent; written without reading A) | stats2.py `f712237288a2231cd61856c38ad4ecb3100f2fd9992a50e8aeee5e49ca1d36f0`, score_inf1.py `d0b27f07cae0b4609e23733b83a38de89db8135400e903993ab99a72ef5b8244`, inf1_config_template.json `f86c7b5c6e7f7c719d5e52a0aab4a2958e077650c3d68bc90171c6fce0b97040` (fixed 12:44:43Z) |

## Amendment A1 (scorer A only; plan text unchanged)
Scorer B's reviewer asked how two plan sentences are read. Scorer A followed B's reading, which matches the plan text:
1. The compute rule (held-out ops G1/G0 ≤ 1.5) applies to Gate 1 **and** Gate 2. A first applied it to Gate 1 only.
2. Compounding (G2 v G1, secondary, no gate) uses unadjusted one-sided p ≤ 0.05 plus the same point and bound thresholds (I3, M3, M4). A first reported estimates without a label.
The first version of A is in commit cfe727b. No result existed when this was changed.

## Order of release
A's output hash is pushed first, then B's, then both outputs are opened. A disagreement on any verdict means no gate.

## Amendment A2 (scorer B only; recorded before the seed round, no data existed)
At 12:47:17Z scorer B added a floor of 1 on ops (max(ops, 1)) to match scorer A. Without it a zero-op cell would have crashed B; no number changes. New score_inf1.py sha256 `eecfdeee61cb27d63a28c4f65fabf2a43e85dcac8f9d8afba486fe052a7b1853`. stats2.py and the config template are unchanged. Both scorers add +0.5 to the invention count only (ops unchanged) in M2.
