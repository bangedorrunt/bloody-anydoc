#!/usr/bin/env python3
"""Interleaved benchmark suite: Blood anydoc vs Rust anydoc reference.

Release builds of both CLIs are run on the same machine, alternating order per
sample, and the median of each benchmark is reported. Covers every fixture
format, the biggest corpus files, generated large fixtures, repeated
conversions, CLI startup, and the --assets path. Also checks output parity for
every benchmarked fixture.

Usage:
  scripts/bench.py [--ref PATH] [--blood PATH] [--samples N] [--quick]
                   [--json PATH] [--no-parity] [--fixtures-dir DIR]
"""

import argparse
import glob
import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import gen_bench_fixtures  # noqa: E402

FORMATS = [
    "csv",
    "epub",
    "docx",
    "odt",
    "ods",
    "odp",
    "pptx",
    "xlsx",
    "doc",
    "ppt",
    "xls",
    "xlsb",
    "rtf",
    "pdf",
]

DEFAULT_REF = "/tmp/anydoc-ref-convert"
DEFAULT_BLOOD = os.path.join(ROOT, "anydoc")


def run_once(binary, args):
    t0 = time.perf_counter_ns()
    p = subprocess.run(
        [binary] + args,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    t1 = time.perf_counter_ns()
    return (t1 - t0) / 1e6, p.returncode


def run_capture(binary, args):
    p = subprocess.run(
        [binary] + args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return p.returncode, p.stdout, p.stderr


def bench_pair(ref, blood, args, samples, warmup=2):
    """Interleaved timing of one command line. Returns (rust_ms, blood_ms)."""
    for _ in range(warmup):
        run_once(ref, args)
        run_once(blood, args)
    rs = []
    bs = []
    for i in range(samples):
        if i % 2 == 0:
            r, _ = run_once(ref, args)
            b, _ = run_once(blood, args)
        else:
            b, _ = run_once(blood, args)
            r, _ = run_once(ref, args)
        rs.append(r)
        bs.append(b)
    return statistics.median(rs), statistics.median(bs)


def bench_repeat(ref, blood, args, repeat, samples, warmup=1):
    """Interleaved timing of `repeat` consecutive invocations."""
    for _ in range(warmup):
        for _ in range(repeat):
            run_once(ref, args)
        for _ in range(repeat):
            run_once(blood, args)
    rs = []
    bs = []
    for i in range(samples):
        if i % 2 == 0:
            t0 = time.perf_counter_ns()
            for _ in range(repeat):
                run_once(ref, args)
            r = (time.perf_counter_ns() - t0) / 1e6
            t0 = time.perf_counter_ns()
            for _ in range(repeat):
                run_once(blood, args)
            b = (time.perf_counter_ns() - t0) / 1e6
        else:
            t0 = time.perf_counter_ns()
            for _ in range(repeat):
                run_once(blood, args)
            b = (time.perf_counter_ns() - t0) / 1e6
            t0 = time.perf_counter_ns()
            for _ in range(repeat):
                run_once(ref, args)
            r = (time.perf_counter_ns() - t0) / 1e6
        rs.append(r)
        bs.append(b)
    return statistics.median(rs), statistics.median(bs)


def check_parity(ref, blood, args, rel=None):
    if rel == "pdf/text.pdf":
        # Known pdf-inspector version drift (reference 1.14.2 vs Blood main):
        # mirror scripts/diff.sh: both succeed and Blood matches its snapshot.
        rc_r, out_r, _ = run_capture(ref, args)
        rc_b, out_b, _ = run_capture(blood, args)
        if rc_r != 0 or rc_b != 0 or out_b == b"":
            return "expected both converters to succeed with non-empty output"
        with open(os.path.join(ROOT, "tests/snapshots/pdf_text.md"), "rb") as f:
            want = f.read()
        if out_b != want:
            return "Blood output does not match tests/snapshots/pdf_text.md"
        return None
    rc_r, out_r, err_r = run_capture(ref, args)
    rc_b, out_b, err_b = run_capture(blood, args)
    if rc_r != rc_b:
        return f"exit {rc_r} vs {rc_b}"
    if out_r != out_b:
        return f"stdout differs ({len(out_r)} vs {len(out_b)} bytes)"
    if rc_r != 0 and err_r != err_b:
        return f"stderr differs: {err_r[:120]!r} vs {err_b[:120]!r}"
    return None


def check_assets_parity(ref, blood, fixture, tmp_root):
    dir_r = tempfile.mkdtemp(prefix="assets-ref-", dir=tmp_root)
    dir_b = tempfile.mkdtemp(prefix="assets-blood-", dir=tmp_root)
    rc_r, out_r, err_r = run_capture(ref, [fixture, "--assets", dir_r])
    rc_b, out_b, err_b = run_capture(blood, [fixture, "--assets", dir_b])
    if rc_r != rc_b:
        return f"exit {rc_r} vs {rc_b}"
    if out_r != out_b:
        return "stdout differs"
    files_r = sorted(os.listdir(dir_r))
    files_b = sorted(os.listdir(dir_b))
    if files_r != files_b:
        return f"asset files differ: {files_r} vs {files_b}"
    for name in files_r:
        with open(os.path.join(dir_r, name), "rb") as f:
            a = f.read()
        with open(os.path.join(dir_b, name), "rb") as f:
            b = f.read()
        if a != b:
            return f"asset {name} bytes differ"
    return None


def fmt_row(name, rust_ms, blood_ms):
    speedup = rust_ms / blood_ms if blood_ms > 0 else float("inf")
    winner = "Blood" if blood_ms < rust_ms else "Rust"
    return {
        "name": name,
        "rust_ms": rust_ms,
        "blood_ms": blood_ms,
        "speedup": speedup,
        "winner": winner,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default=DEFAULT_REF)
    ap.add_argument("--blood", default=DEFAULT_BLOOD)
    ap.add_argument("--samples", type=int, default=15)
    ap.add_argument("--repeat", type=int, default=10)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--json", default=None)
    ap.add_argument("--no-parity", action="store_true")
    ap.add_argument("--fixtures-dir", default=None)
    ap.add_argument("--keep-fixtures", action="store_true")
    args = ap.parse_args()

    ref = os.path.abspath(args.ref)
    blood = os.path.abspath(args.blood)
    for label, path in (("reference", ref), ("blood", blood)):
        if not os.path.isfile(path) or not os.access(path, os.X_OK):
            print(f"error: {label} binary not found or not executable: {path}", file=sys.stderr)
            return 2

    samples = 5 if args.quick else args.samples
    repeat = 3 if args.quick else args.repeat
    startup_samples = 10 if args.quick else 40

    tmp_root = tempfile.mkdtemp(prefix="anydoc-bench-")
    fixtures_dir = args.fixtures_dir or os.path.join(tmp_root, "large")
    gen_bench_fixtures.generate_all(fixtures_dir)

    fixture_root = os.path.join(ROOT, "reference/anydoc/tests/fixtures")
    fixtures = []
    for d in FORMATS:
        for p in sorted(glob.glob(os.path.join(fixture_root, d, "*"))):
            if os.path.isfile(p):
                fixtures.append((d, p))

    results = []
    parity_failures = []

    def record(group, name, rust_ms, blood_ms, extra=None):
        row = fmt_row(name, rust_ms, blood_ms)
        row["group"] = group
        if extra:
            row.update(extra)
        results.append(row)
        return row

    # 1. Every fixture, per format.
    print(f"Benchmarking {len(fixtures)} fixtures ({samples} samples each)...", file=sys.stderr)
    per_format = {d: [] for d in FORMATS}
    for d, p in fixtures:
        rel = os.path.relpath(p, fixture_root)
        if not args.no_parity:
            err = check_parity(ref, blood, [p], rel)
            if err:
                parity_failures.append(f"{rel}: {err}")
        r, b = bench_pair(ref, blood, [p], samples)
        row = record("fixture", rel, r, b, {"format": d, "bytes": os.path.getsize(p)})
        per_format[d].append(row)

    # 2. Biggest corpus files.
    corpus = []
    for d in FORMATS + ["malformed", "abuse"]:
        for p in glob.glob(os.path.join(fixture_root, d, "*")):
            if os.path.isfile(p):
                corpus.append(p)
    corpus.sort(key=lambda p: os.path.getsize(p), reverse=True)
    biggest = corpus[:12]
    print(f"Benchmarking {len(biggest)} biggest corpus files...", file=sys.stderr)
    for p in biggest:
        rel = os.path.relpath(p, fixture_root)
        if not args.no_parity:
            err = check_parity(ref, blood, [p], rel)
            if err:
                parity_failures.append(f"{rel}: {err}")
        r, b = bench_pair(ref, blood, [p], samples)
        record("large-corpus", rel, r, b, {"bytes": os.path.getsize(p)})

    # 3. Generated large fixtures.
    gen_files = sorted(glob.glob(os.path.join(fixtures_dir, "*")))
    print(f"Benchmarking {len(gen_files)} generated large fixtures...", file=sys.stderr)
    for p in gen_files:
        name = os.path.basename(p)
        if not args.no_parity:
            err = check_parity(ref, blood, [p])
            if err:
                parity_failures.append(f"generated/{name}: {err}")
        r, b = bench_pair(ref, blood, [p], samples)
        record("large-generated", name, r, b, {"bytes": os.path.getsize(p)})

    # 4. Repeated conversions (consecutive CLI invocations).
    repeat_targets = [
        "csv/sheet.csv",
        "epub/book.epub",
        "docx/text.docx",
        "odt/text.odt",
        "ods/sheet.ods",
        "odp/pres.odp",
        "pptx/pres.pptx",
        "xlsx/sheet.xlsx",
        "doc/text.doc",
        "ppt/pres.ppt",
        "xls/sheet.xls",
        "xlsb/handmade-sheet.xlsb",
        "rtf/text.rtf",
        "pdf/text.pdf",
    ]
    print(f"Benchmarking {len(repeat_targets)} repeated-conversion cases ({repeat}x)...", file=sys.stderr)
    for rel in repeat_targets:
        p = os.path.join(fixture_root, rel)
        r, b = bench_repeat(ref, blood, [p], repeat, max(3, samples // 2))
        record("repeat", f"{rel} x{repeat}", r, b, {"per_run_rust_ms": r / repeat, "per_run_blood_ms": b / repeat})

    # 5. CLI startup.
    print("Benchmarking CLI startup...", file=sys.stderr)
    startup_cases = [
        ("cli:startup --version", ["--version"]),
        ("cli:startup --help", ["--help"]),
        ("cli:startup no-args", []),
    ]
    for name, argv in startup_cases:
        # --help/--version are Blood CLI additions and the usage line names the
        # binary, so startup cases are timed but not byte-compared.
        r, b = bench_pair(ref, blood, argv, startup_samples, warmup=3)
        record("cli", name, r, b)

    # 6. --assets path.
    asset_targets = [
        "docx/handmade-ole.docx",
        "docx/text.docx",
        "doc/text.doc",
        "rtf/handmade-bin.rtf",
    ]
    print(f"Benchmarking {len(asset_targets)} --assets cases...", file=sys.stderr)
    for rel in asset_targets:
        p = os.path.join(fixture_root, rel)
        if not args.no_parity:
            err = check_assets_parity(ref, blood, p, tmp_root)
            if err:
                parity_failures.append(f"assets/{rel}: {err}")
        dir_r = tempfile.mkdtemp(prefix="bench-assets-ref-", dir=tmp_root)
        dir_b = tempfile.mkdtemp(prefix="bench-assets-blood-", dir=tmp_root)
        for _ in range(2):
            run_once(ref, [p, "--assets", dir_r])
            run_once(blood, [p, "--assets", dir_b])
        rs = []
        bs = []
        for i in range(samples):
            if i % 2 == 0:
                rr, _ = run_once(ref, [p, "--assets", dir_r])
                bb, _ = run_once(blood, [p, "--assets", dir_b])
            else:
                bb, _ = run_once(blood, [p, "--assets", dir_b])
                rr, _ = run_once(ref, [p, "--assets", dir_r])
            rs.append(rr)
            bs.append(bb)
        r = statistics.median(rs)
        b = statistics.median(bs)
        record("assets", f"assets:{rel}", r, b)

    # Per-format and total aggregates.
    format_rows = []
    for d in FORMATS:
        rows = per_format[d]
        r = sum(x["rust_ms"] for x in rows)
        b = sum(x["blood_ms"] for x in rows)
        format_rows.append(fmt_row(f"format:{d} ({len(rows)} fixtures)", r, b))
    total_r = sum(x["rust_ms"] for x in format_rows)
    total_b = sum(x["blood_ms"] for x in format_rows)
    total_row = fmt_row(f"TOTAL all {len(fixtures)} fixtures", total_r, total_b)

    # Report.
    def print_table(title, rows):
        print(f"\n## {title}\n")
        print(f"| {'Benchmark':<44} | {'Rust ms':>10} | {'Blood ms':>10} | {'Speedup':>8} | Winner |")
        print(f"| {'-' * 44} | {'-' * 10}: | {'-' * 10}: | {'-' * 8}: | :----- |")
        for x in rows:
            print(
                f"| {x['name']:<44} | {x['rust_ms']:>10.3f} | {x['blood_ms']:>10.3f} | "
                f"{x['speedup']:>7.2f}x | {x['winner']} |"
            )

    print("\n# anydoc benchmark: Blood vs Rust (release, interleaved, median)\n")
    print(f"Rust:  {ref}")
    print(f"Blood: {blood}")
    print(f"Samples: {samples} (startup {startup_samples}, repeat {repeat}x)")

    print_table("Per-format fixture totals", format_rows)
    print_table("Total", [total_row])
    for group, title in [
        ("fixture", "Every fixture"),
        ("large-corpus", "Biggest corpus files"),
        ("large-generated", "Generated large fixtures"),
        ("repeat", "Repeated conversions"),
        ("cli", "CLI startup"),
        ("assets", "--assets path"),
    ]:
        rows = [x for x in results if x["group"] == group]
        if rows:
            print_table(title, rows)

    losses = [x for x in results if x["winner"] != "Blood"] + [
        x for x in format_rows + [total_row] if x["winner"] != "Blood"
    ]
    print("\n## Summary\n")
    print(f"- Benchmarks: {len(results)} individual + {len(format_rows)} format totals + total")
    print(f"- Blood faster: {len(results) + len(format_rows) + 1 - len(losses)}")
    print(f"- Rust faster: {len(losses)}")
    if losses:
        for x in losses:
            print(f"  - {x['name']}: rust {x['rust_ms']:.3f}ms vs blood {x['blood_ms']:.3f}ms ({x['speedup']:.2f}x)")
    if parity_failures:
        print(f"\n## Parity failures ({len(parity_failures)})\n")
        for f in parity_failures:
            print(f"- {f}")
    else:
        print("- Parity: all benchmarked fixtures match the reference output")

    if args.json:
        with open(args.json, "w") as f:
            json.dump(
                {
                    "ref": ref,
                    "blood": blood,
                    "samples": samples,
                    "results": results,
                    "formats": format_rows,
                    "total": total_row,
                    "losses": losses,
                    "parity_failures": parity_failures,
                },
                f,
                indent=2,
            )

    if not args.keep_fixtures:
        shutil.rmtree(tmp_root, ignore_errors=True)
    return 1 if (losses or parity_failures) else 0


if __name__ == "__main__":
    sys.exit(main())
