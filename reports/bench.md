# anydoc benchmark: Blood vs Rust

- Code commit: `927bdd7` (parent `0457861`)
- Machine: Mikasa, macOS arm64 (Apple M4 Max, 36 GB)
- Rust reference: `firecrawl/anydoc` pinned `6feb6c2a`, `cargo build --release --example convert` (`[profile.release] lto = "thin"`)
- Blood: `PGO=1 scripts/build-release.sh` (PGO + full LTO)
- Method: `scripts/bench.py` — release builds, interleaved order per sample, 15 samples (CLI startup 40, repeated conversions 10x), median reported. Every benchmarked fixture is also output-parity checked against the reference (`pdf/text.pdf` matches the recorded Blood pdf-inspector snapshot, mirroring `scripts/diff.sh`).
- Result: Blood wins all 114 benchmarks (99 individual + 14 format totals + total), 1.05x-3.54x faster; parity clean.

## Per-format fixture totals

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| format:csv (4 fixtures)                      |     21.899 |     15.452 |    1.42x | Blood |
| format:epub (4 fixtures)                     |     30.432 |     23.666 |    1.29x | Blood |
| format:docx (11 fixtures)                    |     89.887 |     74.358 |    1.21x | Blood |
| format:odt (6 fixtures)                      |     49.269 |     36.831 |    1.34x | Blood |
| format:ods (3 fixtures)                      |     24.181 |     19.015 |    1.27x | Blood |
| format:odp (1 fixtures)                      |      9.114 |      6.437 |    1.42x | Blood |
| format:pptx (7 fixtures)                     |     61.096 |     49.915 |    1.22x | Blood |
| format:xlsx (2 fixtures)                     |     15.375 |     11.794 |    1.30x | Blood |
| format:doc (4 fixtures)                      |     30.923 |     22.693 |    1.36x | Blood |
| format:ppt (3 fixtures)                      |     24.033 |     19.457 |    1.24x | Blood |
| format:xls (1 fixtures)                      |      6.905 |      5.132 |    1.35x | Blood |
| format:xlsb (1 fixtures)                     |      7.961 |      5.402 |    1.47x | Blood |
| format:rtf (6 fixtures)                      |     50.623 |     41.237 |    1.23x | Blood |
| format:pdf (3 fixtures)                      |     75.957 |     24.216 |    3.14x | Blood |

## Total

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| TOTAL all 56 fixtures                        |    497.655 |    355.607 |    1.40x | Blood |

## Every fixture

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| csv/handmade-quoted.csv                      |      6.073 |      4.670 |    1.30x | Blood |
| csv/handmade-semicolon.csv                   |      4.612 |      3.215 |    1.43x | Blood |
| csv/handmade-utf16.csv                       |      4.648 |      3.208 |    1.45x | Blood |
| csv/sheet.csv                                |      6.566 |      4.359 |    1.51x | Blood |
| epub/book.epub                               |      5.959 |      4.122 |    1.45x | Blood |
| epub/handmade-css-links.epub                 |      8.181 |      6.969 |    1.17x | Blood |
| epub/handmade-features.epub                  |      7.944 |      6.608 |    1.20x | Blood |
| epub/handmade-math.epub                      |      8.347 |      5.968 |    1.40x | Blood |
| docx/handmade-altpath.docx                   |      9.325 |      7.935 |    1.18x | Blood |
| docx/handmade-blockstyle.docx                |      8.382 |      7.800 |    1.07x | Blood |
| docx/handmade-manyrefs.docx                  |      9.065 |      8.085 |    1.12x | Blood |
| docx/handmade-math.docx                      |      7.380 |      5.846 |    1.26x | Blood |
| docx/handmade-numbering.docx                 |      8.737 |      7.387 |    1.18x | Blood |
| docx/handmade-ole.docx                       |      7.777 |      6.364 |    1.22x | Blood |
| docx/handmade-outline.docx                   |      8.922 |      6.485 |    1.38x | Blood |
| docx/handmade-rich.docx                      |      8.196 |      6.091 |    1.35x | Blood |
| docx/handmade-strict.docx                    |      7.805 |      5.739 |    1.36x | Blood |
| docx/handmade-tables.docx                    |      6.678 |      5.463 |    1.22x | Blood |
| docx/text.docx                               |      7.621 |      7.162 |    1.06x | Blood |
| odt/handmade-blockstyle.odt                  |      8.747 |      6.846 |    1.28x | Blood |
| odt/handmade-defaults.odt                    |      8.777 |      6.694 |    1.31x | Blood |
| odt/handmade-lists.odt                       |      8.309 |      5.646 |    1.47x | Blood |
| odt/handmade-manifestcomment.odt             |      8.148 |      6.079 |    1.34x | Blood |
| odt/handmade-math.odt                        |      8.200 |      5.547 |    1.48x | Blood |
| odt/text.odt                                 |      7.087 |      6.019 |    1.18x | Blood |
| ods/handmade-durations.ods                   |      7.531 |      6.006 |    1.25x | Blood |
| ods/handmade-gaps.ods                        |      8.925 |      6.716 |    1.33x | Blood |
| ods/sheet.ods                                |      7.724 |      6.293 |    1.23x | Blood |
| odp/pres.odp                                 |      9.114 |      6.437 |    1.42x | Blood |
| pptx/handmade-altpath.pptx                   |      8.099 |      6.669 |    1.21x | Blood |
| pptx/handmade-inherit.pptx                   |      9.560 |      7.157 |    1.34x | Blood |
| pptx/handmade-links.pptx                     |      6.915 |      5.672 |    1.22x | Blood |
| pptx/handmade-math.pptx                      |      8.986 |      7.249 |    1.24x | Blood |
| pptx/handmade-order.pptx                     |      9.618 |      9.055 |    1.06x | Blood |
| pptx/handmade-strict.pptx                    |     10.139 |      7.439 |    1.36x | Blood |
| pptx/pres.pptx                               |      7.779 |      6.674 |    1.17x | Blood |
| xlsx/handmade-merged.xlsx                    |      6.886 |      5.260 |    1.31x | Blood |
| xlsx/sheet.xlsx                              |      8.489 |      6.534 |    1.30x | Blood |
| doc/handmade-blockstyle.doc                  |      7.397 |      5.627 |    1.31x | Blood |
| doc/handmade-cyrillic.doc                    |      8.843 |      6.130 |    1.44x | Blood |
| doc/handmade-shiftjis.doc                    |      6.910 |      5.162 |    1.34x | Blood |
| doc/text.doc                                 |      7.773 |      5.773 |    1.35x | Blood |
| ppt/handmade-multimaster.ppt                 |      8.661 |      6.866 |    1.26x | Blood |
| ppt/handmade-sparsenotes.ppt                 |      7.146 |      6.373 |    1.12x | Blood |
| ppt/pres.ppt                                 |      8.226 |      6.217 |    1.32x | Blood |
| xls/sheet.xls                                |      6.905 |      5.132 |    1.35x | Blood |
| xlsb/handmade-sheet.xlsb                     |      7.961 |      5.402 |    1.47x | Blood |
| rtf/handmade-bin.rtf                         |      7.842 |      6.612 |    1.19x | Blood |
| rtf/handmade-blockstyle.rtf                  |      8.216 |      6.980 |    1.18x | Blood |
| rtf/handmade-cocoa.rtf                       |      7.868 |      6.787 |    1.16x | Blood |
| rtf/handmade-math.rtf                        |      8.066 |      6.460 |    1.25x | Blood |
| rtf/handmade-merge.rtf                       |      9.989 |      7.109 |    1.41x | Blood |
| rtf/text.rtf                                 |      8.642 |      7.289 |    1.19x | Blood |
| pdf/handmade-mixed.pdf                       |     25.089 |      7.320 |    3.43x | Blood |
| pdf/handmade-scanned.pdf                     |     19.414 |      7.439 |    2.61x | Blood |
| pdf/text.pdf                                 |     31.454 |      9.457 |    3.33x | Blood |

## Biggest corpus files

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| ppt/pres.ppt                                 |      9.500 |      6.522 |    1.46x | Blood |
| malformed/brokenpersist--recovers.ppt        |      7.987 |      5.466 |    1.46x | Blood |
| abuse/imagebomb--errors.docx                 |      8.224 |      6.519 |    1.26x | Blood |
| abuse/zipbomb--errors.docx                   |      8.826 |      6.963 |    1.27x | Blood |
| pdf/text.pdf                                 |     30.463 |      8.600 |    3.54x | Blood |
| odt/text.odt                                 |      9.330 |      6.765 |    1.38x | Blood |
| doc/text.doc                                 |      8.006 |      7.129 |    1.12x | Blood |
| rtf/text.rtf                                 |      8.848 |      6.474 |    1.37x | Blood |
| odp/pres.odp                                 |      8.449 |      7.400 |    1.14x | Blood |
| ods/sheet.ods                                |      8.146 |      6.322 |    1.29x | Blood |
| pptx/pres.pptx                               |      9.252 |      6.188 |    1.50x | Blood |
| docx/text.docx                               |      7.623 |      6.621 |    1.15x | Blood |

## Generated large fixtures

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| large.csv                                    |    108.963 |     87.296 |    1.25x | Blood |
| large.docx                                   |     28.170 |     18.088 |    1.56x | Blood |
| large.epub                                   |     10.079 |      9.588 |    1.05x | Blood |
| large.odp                                    |      8.171 |      6.206 |    1.32x | Blood |
| large.ods                                    |     35.889 |     22.236 |    1.61x | Blood |
| large.odt                                    |     19.145 |     14.384 |    1.33x | Blood |
| large.pdf                                    |     27.122 |     11.640 |    2.33x | Blood |
| large.pptx                                   |      8.518 |      6.742 |    1.26x | Blood |
| large.rtf                                    |     23.819 |     21.574 |    1.10x | Blood |
| large.xlsx                                   |     85.880 |     56.129 |    1.53x | Blood |

## Repeated conversions

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| csv/sheet.csv x10                            |     57.294 |     47.969 |    1.19x | Blood |
| epub/book.epub x10                           |     59.376 |     52.871 |    1.12x | Blood |
| docx/text.docx x10                           |     58.212 |     47.034 |    1.24x | Blood |
| odt/text.odt x10                             |     52.428 |     37.674 |    1.39x | Blood |
| ods/sheet.ods x10                            |     49.490 |     35.234 |    1.40x | Blood |
| odp/pres.odp x10                             |     73.223 |     53.263 |    1.37x | Blood |
| pptx/pres.pptx x10                           |     69.221 |     54.966 |    1.26x | Blood |
| xlsx/sheet.xlsx x10                          |     52.939 |     34.464 |    1.54x | Blood |
| doc/text.doc x10                             |     51.890 |     44.265 |    1.17x | Blood |
| ppt/pres.ppt x10                             |     65.428 |     40.471 |    1.62x | Blood |
| xls/sheet.xls x10                            |     72.358 |     56.600 |    1.28x | Blood |
| xlsb/handmade-sheet.xlsb x10                 |     73.829 |     68.944 |    1.07x | Blood |
| rtf/text.rtf x10                             |     74.186 |     61.642 |    1.20x | Blood |
| pdf/text.pdf x10                             |    134.603 |     67.577 |    1.99x | Blood |

## CLI startup

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| cli:startup --version                        |      6.970 |      5.380 |    1.30x | Blood |
| cli:startup --help                           |      6.221 |      4.791 |    1.30x | Blood |
| cli:startup no-args                          |      6.077 |      4.353 |    1.40x | Blood |

## --assets path

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| assets:docx/handmade-ole.docx                |      6.873 |      4.420 |    1.56x | Blood |
| assets:docx/text.docx                        |      5.880 |      4.261 |    1.38x | Blood |
| assets:doc/text.doc                          |      5.112 |      3.529 |    1.45x | Blood |
| assets:rtf/handmade-bin.rtf                  |      4.394 |      3.161 |    1.39x | Blood |

## Summary

- Benchmarks: 99 individual + 14 format totals + total
- Blood faster: 114
- Rust faster: 0
- Parity: all benchmarked fixtures match the reference output
