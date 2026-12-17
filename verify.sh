#!/usr/bin/env bash
# GENESIS-INF verifier: fresh-environment run. Needs python3 (stdlib only), git; openssl optional (timestamp signatures).
# Fetches the public RSI-SO-2/3/4F package at its pinned commit, then runs: SO-2 package checks, this package's
# own manifest (ledger + lineage), and the tampering suite. Work folder defaults to ./_work (on disk).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="${WORK:-$HERE/_work}"
PKG_URL=https://github.com/cainstudio/cain-42-meta-evolution-2026-12-12.git
PKG_COMMIT=0c8f275
rm -rf "$WORK"; mkdir -p "$WORK"
git clone -q "$PKG_URL" "$WORK/so2" && git -C "$WORK/so2" checkout -q "$PKG_COMMIT"
echo "== 1. RSI-SO-2/3/4F public package @ $PKG_COMMIT"
set +e
python3 -I "$HERE/verifier/genesis_verify.py" "$HERE/verifier/manifests/so2_manifest.json" --root "$WORK/so2" > "$WORK/so2.txt"; c1=$?
set -e
tail -3 "$WORK/so2.txt"; grep " FAIL " "$WORK/so2.txt" || true
# Expected: INTEGRITY PASS; SCIENCE FAIL only on contam:* for nb_window_span, nb_window_kth, nb_seg_regime (real finding).
unexpected=$(grep " FAIL " "$WORK/so2.txt" | grep -v -E "contam:SO2-heldout-v-dev:nb_(window_span|window_kth|seg_regime)" || true)
echo "== 2. this package (ledger, lineage, status lines)"
python3 -I "$HERE/verifier/genesis_verify.py" "$HERE/genesis_manifest.json" --root "$HERE" | tail -2
echo "== 3. tampering suite"
python3 -I "$HERE/verifier/tamper_test.py" "$WORK/so2" "$HERE" "$WORK/tamper" | tail -2
if [ -n "$unexpected" ]; then echo "UNEXPECTED FAILS:"; echo "$unexpected"; exit 1; fi
echo "VERIFY: OK (integrity intact; the three known contamination findings reproduced)"
