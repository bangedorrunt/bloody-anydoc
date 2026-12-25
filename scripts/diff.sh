#!/usr/bin/env bash
# Gated differential harness against the Rust reference anydoc binary.
# Runs the differential test (114 fixture cases plus the extra corpus directory)
# when ANYDOC_DIFF=1 (this script sets it).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if ! command -v blood >/dev/null 2>&1 && [ -x "$HOME/.blood/bin/blood" ]; then
  export PATH="$HOME/.blood/bin:$PATH"
fi

REF_BIN="${ANYDOC_REF_BIN:-}"
if [ -z "$REF_BIN" ]; then
  if [ -x /tmp/anydoc-ref/target/release/examples/convert ]; then
    REF_BIN=/tmp/anydoc-ref/target/release/examples/convert
  else
    REF_BIN=/tmp/anydoc-ref/target/debug/examples/convert
  fi
fi
if [ ! -x "$REF_BIN" ]; then
  echo "reference binary not found: $REF_BIN" >&2
  exit 2
fi

if [ ! -x ./anydoc ] || [ "${ANYDOC_REBUILD:-0}" = "1" ]; then
  blood build >/dev/null
fi

ANYDOC_DIFF=1 ANYDOC_REF_BIN="$REF_BIN" ANYDOC_BLOOD_BIN="${ANYDOC_BLOOD_BIN:-./anydoc}" \
  blood test src/differential_tests.blood
