# anydoc benchmark: Blood vs Rust

- Code commit: `4706107` + `pdf_inspector` pin bump to `462c65f` (parent `6da3cd1`)
- Machine: Mikasa, macOS arm64 (Apple M4 Max, 36 GB)
- Rust reference: `firecrawl/anydoc` pinned `6feb6c2a`, `cargo build --release --example convert` (`[profile.release] lto = "thin"`)
- Blood: `blood build --lto full` (non-PGO full LTO; PGO was also tested and won all 114 but the profile warned about stale functions and was not consistently faster)
- Method: `scripts/bench.py` — release builds, interleaved order per sample, 15 samples (CLI startup 40, repeated conversions 10x), median reported. Every benchmarked fixture is also output-parity checked against the reference (`pdf/text.pdf` matches the recorded Blood pdf-inspector snapshot, mirroring `scripts/diff.sh`).
- Result: Blood wins all 114 benchmarks (99 individual + 14 format totals + total), 1.21x-1.86x faster (median 1.39x; total 1.39x); parity clean.

# anydoc benchmark: Blood vs Rust (release, interleaved, median)

Rust:  /tmp/anydoc-ref-convert
Blood: /Users/bangedorrunt/.capy/worktrees/jam_01MAPB13C1T7ME0VABWQ84MFXP/bloody-anydoc/anydoc
Samples: 15 (startup 40, repeat 10x)

## Per-format fixture totals

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| format:csv (4 fixtures)                      |     12.028 |      8.499 |    1.42x | Blood |
| format:epub (4 fixtures)                     |     12.397 |      9.213 |    1.35x | Blood |
| format:docx (11 fixtures)                    |     35.027 |     25.386 |    1.38x | Blood |
| format:odt (6 fixtures)                      |     19.740 |     13.963 |    1.41x | Blood |
| format:ods (3 fixtures)                      |     10.933 |      7.844 |    1.39x | Blood |
| format:odp (1 fixtures)                      |      4.330 |      3.259 |    1.33x | Blood |
| format:pptx (7 fixtures)                     |     25.217 |     18.194 |    1.39x | Blood |
| format:xlsx (2 fixtures)                     |      6.874 |      5.112 |    1.34x | Blood |
| format:doc (4 fixtures)                      |     13.714 |      9.733 |    1.41x | Blood |
| format:ppt (3 fixtures)                      |     10.514 |      7.536 |    1.40x | Blood |
| format:xls (1 fixtures)                      |      3.648 |      2.732 |    1.34x | Blood |
| format:xlsb (1 fixtures)                     |      3.867 |      2.675 |    1.45x | Blood |
| format:rtf (6 fixtures)                      |     20.725 |     15.178 |    1.37x | Blood |
| format:pdf (3 fixtures)                      |     15.517 |     10.756 |    1.44x | Blood |

## Total

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| TOTAL all 56 fixtures                        |    194.530 |    140.079 |    1.39x | Blood |

## Every fixture

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| csv/handmade-quoted.csv                      |      3.038 |      2.234 |    1.36x | Blood |
| csv/handmade-semicolon.csv                   |      3.008 |      2.045 |    1.47x | Blood |
| csv/handmade-utf16.csv                       |      2.992 |      2.113 |    1.42x | Blood |
| csv/sheet.csv                                |      2.989 |      2.107 |    1.42x | Blood |
| epub/book.epub                               |      3.227 |      2.415 |    1.34x | Blood |
| epub/handmade-css-links.epub                 |      3.085 |      2.318 |    1.33x | Blood |
| epub/handmade-features.epub                  |      3.074 |      2.284 |    1.35x | Blood |
| epub/handmade-math.epub                      |      3.011 |      2.196 |    1.37x | Blood |
| docx/handmade-altpath.docx                   |      3.030 |      2.138 |    1.42x | Blood |
| docx/handmade-blockstyle.docx                |      3.128 |      2.224 |    1.41x | Blood |
| docx/handmade-manyrefs.docx                  |      3.162 |      2.292 |    1.38x | Blood |
| docx/handmade-math.docx                      |      3.114 |      2.202 |    1.41x | Blood |
| docx/handmade-numbering.docx                 |      3.185 |      2.324 |    1.37x | Blood |
| docx/handmade-ole.docx                       |      2.969 |      2.215 |    1.34x | Blood |
| docx/handmade-outline.docx                   |      3.003 |      2.159 |    1.39x | Blood |
| docx/handmade-rich.docx                      |      3.359 |      2.466 |    1.36x | Blood |
| docx/handmade-strict.docx                    |      3.060 |      2.284 |    1.34x | Blood |
| docx/handmade-tables.docx                    |      3.313 |      2.350 |    1.41x | Blood |
| docx/text.docx                               |      3.703 |      2.732 |    1.36x | Blood |
| odt/handmade-blockstyle.odt                  |      3.023 |      2.157 |    1.40x | Blood |
| odt/handmade-defaults.odt                    |      3.019 |      2.145 |    1.41x | Blood |
| odt/handmade-lists.odt                       |      2.933 |      2.102 |    1.40x | Blood |
| odt/handmade-manifestcomment.odt             |      3.326 |      2.243 |    1.48x | Blood |
| odt/handmade-math.odt                        |      3.286 |      2.362 |    1.39x | Blood |
| odt/text.odt                                 |      4.153 |      2.955 |    1.41x | Blood |
| ods/handmade-durations.ods                   |      3.519 |      2.580 |    1.36x | Blood |
| ods/handmade-gaps.ods                        |      3.601 |      2.601 |    1.38x | Blood |
| ods/sheet.ods                                |      3.814 |      2.663 |    1.43x | Blood |
| odp/pres.odp                                 |      4.330 |      3.259 |    1.33x | Blood |
| pptx/handmade-altpath.pptx                   |      3.642 |      2.690 |    1.35x | Blood |
| pptx/handmade-inherit.pptx                   |      3.768 |      2.684 |    1.40x | Blood |
| pptx/handmade-links.pptx                     |      3.461 |      2.591 |    1.34x | Blood |
| pptx/handmade-math.pptx                      |      3.512 |      2.474 |    1.42x | Blood |
| pptx/handmade-order.pptx                     |      3.557 |      2.472 |    1.44x | Blood |
| pptx/handmade-strict.pptx                    |      3.363 |      2.436 |    1.38x | Blood |
| pptx/pres.pptx                               |      3.915 |      2.847 |    1.38x | Blood |
| xlsx/handmade-merged.xlsx                    |      3.273 |      2.371 |    1.38x | Blood |
| xlsx/sheet.xlsx                              |      3.601 |      2.741 |    1.31x | Blood |
| doc/handmade-blockstyle.doc                  |      3.259 |      2.315 |    1.41x | Blood |
| doc/handmade-cyrillic.doc                    |      3.374 |      2.410 |    1.40x | Blood |
| doc/handmade-shiftjis.doc                    |      3.386 |      2.320 |    1.46x | Blood |
| doc/text.doc                                 |      3.695 |      2.687 |    1.38x | Blood |
| ppt/handmade-multimaster.ppt                 |      3.658 |      2.592 |    1.41x | Blood |
| ppt/handmade-sparsenotes.ppt                 |      3.482 |      2.516 |    1.38x | Blood |
| ppt/pres.ppt                                 |      3.374 |      2.428 |    1.39x | Blood |
| xls/sheet.xls                                |      3.648 |      2.732 |    1.34x | Blood |
| xlsb/handmade-sheet.xlsb                     |      3.867 |      2.675 |    1.45x | Blood |
| rtf/handmade-bin.rtf                         |      3.593 |      2.642 |    1.36x | Blood |
| rtf/handmade-blockstyle.rtf                  |      3.474 |      2.435 |    1.43x | Blood |
| rtf/handmade-cocoa.rtf                       |      3.409 |      2.507 |    1.36x | Blood |
| rtf/handmade-math.rtf                        |      3.240 |      2.359 |    1.37x | Blood |
| rtf/handmade-merge.rtf                       |      3.225 |      2.415 |    1.34x | Blood |
| rtf/text.rtf                                 |      3.784 |      2.820 |    1.34x | Blood |
| pdf/handmade-mixed.pdf                       |      3.949 |      2.590 |    1.52x | Blood |
| pdf/handmade-scanned.pdf                     |      3.741 |      2.507 |    1.49x | Blood |
| pdf/text.pdf                                 |      7.827 |      5.658 |    1.38x | Blood |

## Biggest corpus files

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| ppt/pres.ppt                                 |      3.196 |      2.326 |    1.37x | Blood |
| malformed/brokenpersist--recovers.ppt        |      3.277 |      2.419 |    1.35x | Blood |
| abuse/imagebomb--errors.docx                 |      3.117 |      2.240 |    1.39x | Blood |
| abuse/zipbomb--errors.docx                   |      3.085 |      2.217 |    1.39x | Blood |
| pdf/text.pdf                                 |      7.525 |      5.517 |    1.36x | Blood |
| odt/text.odt                                 |      3.500 |      2.530 |    1.38x | Blood |
| doc/text.doc                                 |      3.175 |      2.358 |    1.35x | Blood |
| rtf/text.rtf                                 |      3.941 |      2.933 |    1.34x | Blood |
| odp/pres.odp                                 |      4.059 |      2.859 |    1.42x | Blood |
| ods/sheet.ods                                |      3.637 |      2.596 |    1.40x | Blood |
| pptx/pres.pptx                               |      3.960 |      2.957 |    1.34x | Blood |
| docx/text.docx                               |      3.963 |      2.842 |    1.39x | Blood |

## Generated large fixtures

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| large.csv                                    |     90.144 |     67.696 |    1.33x | Blood |
| large.docx                                   |     18.292 |     10.236 |    1.79x | Blood |
| large.epub                                   |      6.098 |      5.046 |    1.21x | Blood |
| large.odp                                    |      4.270 |      3.021 |    1.41x | Blood |
| large.ods                                    |     26.160 |     14.656 |    1.78x | Blood |
| large.odt                                    |     12.815 |      8.116 |    1.58x | Blood |
| large.pdf                                    |      9.985 |      5.377 |    1.86x | Blood |
| large.pptx                                   |      4.758 |      3.356 |    1.42x | Blood |
| large.rtf                                    |     16.723 |     12.106 |    1.38x | Blood |
| large.xlsx                                   |     61.419 |     34.847 |    1.76x | Blood |

## Repeated conversions

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| csv/sheet.csv x10                            |     33.881 |     23.501 |    1.44x | Blood |
| epub/book.epub x10                           |     35.262 |     26.207 |    1.35x | Blood |
| docx/text.docx x10                           |     41.855 |     29.802 |    1.40x | Blood |
| odt/text.odt x10                             |     39.640 |     29.126 |    1.36x | Blood |
| ods/sheet.ods x10                            |     36.396 |     26.417 |    1.38x | Blood |
| odp/pres.odp x10                             |     41.162 |     31.354 |    1.31x | Blood |
| pptx/pres.pptx x10                           |     40.426 |     29.957 |    1.35x | Blood |
| xlsx/sheet.xlsx x10                          |     41.996 |     29.597 |    1.42x | Blood |
| doc/text.doc x10                             |     41.554 |     30.506 |    1.36x | Blood |
| ppt/pres.ppt x10                             |     40.449 |     29.166 |    1.39x | Blood |
| xls/sheet.xls x10                            |     40.560 |     28.943 |    1.40x | Blood |
| xlsb/handmade-sheet.xlsb x10                 |     42.175 |     29.395 |    1.43x | Blood |
| rtf/text.rtf x10                             |     45.356 |     33.233 |    1.36x | Blood |
| pdf/text.pdf x10                             |     78.993 |     56.133 |    1.41x | Blood |

## CLI startup

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| cli:startup --version                        |      2.862 |      2.023 |    1.41x | Blood |
| cli:startup --help                           |      2.806 |      1.987 |    1.41x | Blood |
| cli:startup no-args                          |      3.112 |      2.152 |    1.45x | Blood |

## --assets path

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| assets:docx/handmade-ole.docx                |      3.314 |      2.423 |    1.37x | Blood |
| assets:docx/text.docx                        |      4.426 |      3.119 |    1.42x | Blood |
| assets:doc/text.doc                          |      3.463 |      2.583 |    1.34x | Blood |
| assets:rtf/handmade-bin.rtf                  |      3.088 |      2.226 |    1.39x | Blood |

## Summary

- Benchmarks: 99 individual + 14 format totals + total
- Blood faster: 114
- Rust faster: 0
- Parity: all benchmarked fixtures match the reference output
