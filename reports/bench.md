# anydoc benchmark: Blood vs Rust

- Code commit: `76afed7` (parent `6da3cd1`)
- Machine: Mikasa, macOS arm64 (Apple M4 Max, 36 GB)
- Rust reference: `firecrawl/anydoc` pinned `6feb6c2a`, `cargo build --release --example convert` (`[profile.release] lto = "thin"`)
- Blood: `blood build --lto full` (non-PGO full LTO; PGO was also tested and won all 114 but the profile warned about stale functions and was not consistently faster)
- Method: `scripts/bench.py` — release builds, interleaved order per sample, 15 samples (CLI startup 40, repeated conversions 10x), median reported. Every benchmarked fixture is also output-parity checked against the reference (`pdf/text.pdf` matches the recorded Blood pdf-inspector snapshot, mirroring `scripts/diff.sh`).
- Result: Blood wins all 114 benchmarks (99 individual + 14 format totals + total), 1.05x-2.41x faster (median 1.39x; total 1.41x); parity clean.

# anydoc benchmark: Blood vs Rust (release, interleaved, median)

Rust:  /tmp/anydoc-ref-convert
Blood: /Users/bangedorrunt/.capy/worktrees/jam_01MAPB13C1T7ME0VABWQ84MFXP/bloody-anydoc/anydoc
Samples: 15 (startup 40, repeat 10x)

## Per-format fixture totals

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| format:csv (4 fixtures)                      |     14.885 |     10.233 |    1.45x | Blood |
| format:epub (4 fixtures)                     |     15.845 |     11.527 |    1.37x | Blood |
| format:docx (11 fixtures)                    |     45.020 |     31.494 |    1.43x | Blood |
| format:odt (6 fixtures)                      |     24.861 |     17.807 |    1.40x | Blood |
| format:ods (3 fixtures)                      |     12.402 |      9.012 |    1.38x | Blood |
| format:odp (1 fixtures)                      |      4.927 |      3.556 |    1.39x | Blood |
| format:pptx (7 fixtures)                     |     30.180 |     21.322 |    1.42x | Blood |
| format:xlsx (2 fixtures)                     |      8.816 |      6.253 |    1.41x | Blood |
| format:doc (4 fixtures)                      |     16.117 |     11.431 |    1.41x | Blood |
| format:ppt (3 fixtures)                      |     13.244 |     10.125 |    1.31x | Blood |
| format:xls (1 fixtures)                      |      4.372 |      2.942 |    1.49x | Blood |
| format:xlsb (1 fixtures)                     |      4.692 |      3.426 |    1.37x | Blood |
| format:rtf (6 fixtures)                      |     25.184 |     18.847 |    1.34x | Blood |
| format:pdf (3 fixtures)                      |     19.027 |     12.425 |    1.53x | Blood |

## Total

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| TOTAL all 56 fixtures                        |    239.572 |    170.400 |    1.41x | Blood |

## Every fixture

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| csv/handmade-quoted.csv                      |      3.738 |      2.689 |    1.39x | Blood |
| csv/handmade-semicolon.csv                   |      3.775 |      2.509 |    1.50x | Blood |
| csv/handmade-utf16.csv                       |      3.789 |      2.528 |    1.50x | Blood |
| csv/sheet.csv                                |      3.583 |      2.507 |    1.43x | Blood |
| epub/book.epub                               |      3.994 |      2.987 |    1.34x | Blood |
| epub/handmade-css-links.epub                 |      4.002 |      2.994 |    1.34x | Blood |
| epub/handmade-features.epub                  |      3.910 |      2.716 |    1.44x | Blood |
| epub/handmade-math.epub                      |      3.938 |      2.830 |    1.39x | Blood |
| docx/handmade-altpath.docx                   |      3.823 |      2.886 |    1.32x | Blood |
| docx/handmade-blockstyle.docx                |      4.054 |      2.843 |    1.43x | Blood |
| docx/handmade-manyrefs.docx                  |      4.093 |      2.884 |    1.42x | Blood |
| docx/handmade-math.docx                      |      3.942 |      2.733 |    1.44x | Blood |
| docx/handmade-numbering.docx                 |      4.134 |      2.948 |    1.40x | Blood |
| docx/handmade-ole.docx                       |      3.851 |      2.644 |    1.46x | Blood |
| docx/handmade-outline.docx                   |      3.900 |      2.589 |    1.51x | Blood |
| docx/handmade-rich.docx                      |      4.077 |      2.818 |    1.45x | Blood |
| docx/handmade-strict.docx                    |      3.804 |      2.737 |    1.39x | Blood |
| docx/handmade-tables.docx                    |      4.208 |      2.873 |    1.46x | Blood |
| docx/text.docx                               |      5.133 |      3.540 |    1.45x | Blood |
| odt/handmade-blockstyle.odt                  |      3.982 |      2.896 |    1.38x | Blood |
| odt/handmade-defaults.odt                    |      4.095 |      2.889 |    1.42x | Blood |
| odt/handmade-lists.odt                       |      4.169 |      2.896 |    1.44x | Blood |
| odt/handmade-manifestcomment.odt             |      3.986 |      2.902 |    1.37x | Blood |
| odt/handmade-math.odt                        |      4.176 |      2.870 |    1.45x | Blood |
| odt/text.odt                                 |      4.452 |      3.354 |    1.33x | Blood |
| ods/handmade-durations.ods                   |      3.951 |      2.857 |    1.38x | Blood |
| ods/handmade-gaps.ods                        |      4.053 |      2.995 |    1.35x | Blood |
| ods/sheet.ods                                |      4.398 |      3.159 |    1.39x | Blood |
| odp/pres.odp                                 |      4.927 |      3.556 |    1.39x | Blood |
| pptx/handmade-altpath.pptx                   |      4.181 |      2.882 |    1.45x | Blood |
| pptx/handmade-inherit.pptx                   |      4.221 |      3.016 |    1.40x | Blood |
| pptx/handmade-links.pptx                     |      4.215 |      3.046 |    1.38x | Blood |
| pptx/handmade-math.pptx                      |      4.294 |      3.000 |    1.43x | Blood |
| pptx/handmade-order.pptx                     |      4.415 |      3.023 |    1.46x | Blood |
| pptx/handmade-strict.pptx                    |      4.220 |      3.062 |    1.38x | Blood |
| pptx/pres.pptx                               |      4.634 |      3.292 |    1.41x | Blood |
| xlsx/handmade-merged.xlsx                    |      4.274 |      3.096 |    1.38x | Blood |
| xlsx/sheet.xlsx                              |      4.542 |      3.157 |    1.44x | Blood |
| doc/handmade-blockstyle.doc                  |      3.904 |      2.658 |    1.47x | Blood |
| doc/handmade-cyrillic.doc                    |      4.192 |      2.854 |    1.47x | Blood |
| doc/handmade-shiftjis.doc                    |      3.901 |      2.866 |    1.36x | Blood |
| doc/text.doc                                 |      4.119 |      3.054 |    1.35x | Blood |
| ppt/handmade-multimaster.ppt                 |      4.139 |      3.020 |    1.37x | Blood |
| ppt/handmade-sparsenotes.ppt                 |      4.354 |      3.209 |    1.36x | Blood |
| ppt/pres.ppt                                 |      4.751 |      3.896 |    1.22x | Blood |
| xls/sheet.xls                                |      4.372 |      2.942 |    1.49x | Blood |
| xlsb/handmade-sheet.xlsb                     |      4.692 |      3.426 |    1.37x | Blood |
| rtf/handmade-bin.rtf                         |      4.182 |      2.922 |    1.43x | Blood |
| rtf/handmade-blockstyle.rtf                  |      4.041 |      2.788 |    1.45x | Blood |
| rtf/handmade-cocoa.rtf                       |      3.964 |      3.013 |    1.32x | Blood |
| rtf/handmade-math.rtf                        |      4.257 |      3.323 |    1.28x | Blood |
| rtf/handmade-merge.rtf                       |      4.011 |      2.971 |    1.35x | Blood |
| rtf/text.rtf                                 |      4.729 |      3.830 |    1.23x | Blood |
| pdf/handmade-mixed.pdf                       |      5.059 |      3.033 |    1.67x | Blood |
| pdf/handmade-scanned.pdf                     |      4.692 |      3.031 |    1.55x | Blood |
| pdf/text.pdf                                 |      9.276 |      6.361 |    1.46x | Blood |

## Biggest corpus files

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| ppt/pres.ppt                                 |      4.094 |      3.056 |    1.34x | Blood |
| malformed/brokenpersist--recovers.ppt        |      4.209 |      3.023 |    1.39x | Blood |
| abuse/imagebomb--errors.docx                 |      4.241 |      2.823 |    1.50x | Blood |
| abuse/zipbomb--errors.docx                   |      3.925 |      2.831 |    1.39x | Blood |
| pdf/text.pdf                                 |      9.295 |      6.273 |    1.48x | Blood |
| odt/text.odt                                 |      4.860 |      3.402 |    1.43x | Blood |
| doc/text.doc                                 |      4.455 |      3.204 |    1.39x | Blood |
| rtf/text.rtf                                 |      4.528 |      3.322 |    1.36x | Blood |
| odp/pres.odp                                 |      4.622 |      3.292 |    1.40x | Blood |
| ods/sheet.ods                                |      4.084 |      2.889 |    1.41x | Blood |
| pptx/pres.pptx                               |      4.236 |      3.329 |    1.27x | Blood |
| docx/text.docx                               |      4.403 |      3.056 |    1.44x | Blood |

## Generated large fixtures

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| large.csv                                    |     93.938 |     72.244 |    1.30x | Blood |
| large.docx                                   |     20.395 |     11.867 |    1.72x | Blood |
| large.epub                                   |      9.775 |      8.362 |    1.17x | Blood |
| large.odp                                    |      9.589 |      6.667 |    1.44x | Blood |
| large.ods                                    |     33.250 |     19.604 |    1.70x | Blood |
| large.odt                                    |     18.158 |     11.051 |    1.64x | Blood |
| large.pdf                                    |     13.285 |      6.593 |    2.01x | Blood |
| large.pptx                                   |      6.648 |      4.700 |    1.41x | Blood |
| large.rtf                                    |     19.223 |     13.506 |    1.42x | Blood |
| large.xlsx                                   |     68.900 |     41.790 |    1.65x | Blood |

## Repeated conversions

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| csv/sheet.csv x10                            |     78.398 |     38.588 |    2.03x | Blood |
| epub/book.epub x10                           |     82.312 |     61.638 |    1.34x | Blood |
| docx/text.docx x10                           |     78.460 |     63.466 |    1.24x | Blood |
| odt/text.odt x10                             |     66.024 |     63.038 |    1.05x | Blood |
| ods/sheet.ods x10                            |     81.502 |     58.900 |    1.38x | Blood |
| odp/pres.odp x10                             |     81.361 |     65.561 |    1.24x | Blood |
| pptx/pres.pptx x10                           |     89.035 |     71.286 |    1.25x | Blood |
| xlsx/sheet.xlsx x10                          |     89.075 |     63.814 |    1.40x | Blood |
| doc/text.doc x10                             |     76.916 |     58.479 |    1.32x | Blood |
| ppt/pres.ppt x10                             |     85.566 |     57.925 |    1.48x | Blood |
| xls/sheet.xls x10                            |     68.576 |     57.878 |    1.18x | Blood |
| xlsb/handmade-sheet.xlsb x10                 |     79.287 |     57.418 |    1.38x | Blood |
| rtf/text.rtf x10                             |     79.129 |     64.880 |    1.22x | Blood |
| pdf/text.pdf x10                             |    273.090 |    113.156 |    2.41x | Blood |

## CLI startup

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| cli:startup --version                        |      7.536 |      6.255 |    1.20x | Blood |
| cli:startup --help                           |      7.506 |      6.500 |    1.15x | Blood |
| cli:startup no-args                          |      7.113 |      5.549 |    1.28x | Blood |

## --assets path

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| assets:docx/handmade-ole.docx                |      7.209 |      5.298 |    1.36x | Blood |
| assets:docx/text.docx                        |      8.177 |      6.119 |    1.34x | Blood |
| assets:doc/text.doc                          |      5.925 |      4.515 |    1.31x | Blood |
| assets:rtf/handmade-bin.rtf                  |      7.439 |      5.558 |    1.34x | Blood |

## Summary

- Benchmarks: 99 individual + 14 format totals + total
- Blood faster: 114
- Rust faster: 0
- Parity: all benchmarked fixtures match the reference output
