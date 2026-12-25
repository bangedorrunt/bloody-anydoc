#!/usr/bin/env bash
# Build ./anydoc in release mode with full LTO. Set PGO=1 to collect a profile
# over the fixture corpus and generated large fixtures first, then build with
# PGO + full LTO.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if ! command -v blood >/dev/null 2>&1 && [ -x "$HOME/.blood/bin/blood" ]; then
  export PATH="$HOME/.blood/bin:$PATH"
fi

if [ "${PGO:-0}" = "1" ]; then
  TMP="$(mktemp -d "${TMPDIR:-/tmp}/anydoc-pgo.XXXXXX")"
  trap 'rm -rf "$TMP"' EXIT
  blood build --pgo generate="$TMP" -o "$TMP/anydoc-gen" >/dev/null
  python3 scripts/gen_bench_fixtures.py "$TMP/fixtures" >/dev/null
  for _ in 1 2 3; do
    for f in reference/anydoc/tests/fixtures/*/* "$TMP"/fixtures/*; do
      if [ -f "$f" ]; then
        "$TMP/anydoc-gen" "$f" >/dev/null 2>/dev/null || true
      fi
    done
  done
  PROF="${LLVM_PROFDATA:-}"
  if [ -z "$PROF" ]; then
    if command -v llvm-profdata >/dev/null 2>&1; then
      PROF="$(command -v llvm-profdata)"
    else
      PROF="$(xcrun -f llvm-profdata)"
    fi
  fi
  "$PROF" merge -o "$TMP/merged.profdata" "$TMP"/*.profraw
  blood build --pgo use="$TMP/merged.profdata" --lto full "$@"
else
  blood build --lto full "$@"
fi
