#!/usr/bin/env bash
# Gated differential sweep over one or more corpus directories against the
# Rust reference binary. Every file under each directory is converted by both
# binaries and stdout/exit code (and stderr on failure) must match.
#
#   scripts/diff-corpus.sh /path/to/corpus [more dirs...]
#
# Set ANYDOC_REBUILD=1 to rebuild ./anydoc first.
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
if [ $# -lt 1 ]; then
  echo "usage: scripts/diff-corpus.sh <dir> [dir...]" >&2
  exit 2
fi

if [ ! -x ./anydoc ] || [ "${ANYDOC_REBUILD:-0}" = "1" ]; then
  blood build >/dev/null
fi

for dir in "$@"; do
  if [ ! -d "$dir" ]; then
    echo "not a directory: $dir" >&2
    exit 2
  fi
  ANYDOC_DIFF_CORPUS="$dir" ANYDOC_REF_BIN="$REF_BIN" \
    ANYDOC_BLOOD_BIN="${ANYDOC_BLOOD_BIN:-./anydoc}" \
    blood test src/differential_tests.blood -k "corpus directory"
done
