# anydoc benchmark: Blood vs Rust

- Code commit: `5fca8d2` (parent `768eb44`)
- Machine: Mikasa, macOS arm64 (Apple M4 Max, 36 GB)
- Rust reference: `firecrawl/anydoc` pinned `6feb6c2a`, `cargo build --release --example convert` (`[profile.release] lto = "thin"`)
- Blood: `PGO=1 scripts/build-release.sh` (PGO + full LTO)
- Method: `scripts/bench.py` — release builds, interleaved order per sample, 15 samples (CLI startup 40, repeated conversions 10x), median reported. Every benchmarked fixture is also output-parity checked against the reference (`pdf/text.pdf` matches the recorded Blood pdf-inspector snapshot, mirroring `scripts/diff.sh`).
- Result: Blood wins all 114 benchmarks (99 individual + 14 format totals + total), 1.18x-1.75x faster; parity clean.

## Per-format fixture totals

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| format:csv (4 fixtures)                      |     15.896 |     10.673 |    1.49x | Blood |
| format:epub (4 fixtures)                     |     16.088 |     11.272 |    1.43x | Blood |
| format:docx (11 fixtures)                    |     41.387 |     29.815 |    1.39x | Blood |
| format:odt (6 fixtures)                      |     20.920 |     14.477 |    1.45x | Blood |
| format:ods (3 fixtures)                      |     10.644 |      7.404 |    1.44x | Blood |
| format:odp (1 fixtures)                      |      4.491 |      3.064 |    1.47x | Blood |
| format:pptx (7 fixtures)                     |     27.655 |     19.372 |    1.43x | Blood |
| format:xlsx (2 fixtures)                     |      8.625 |      6.210 |    1.39x | Blood |
| format:doc (4 fixtures)                      |     15.283 |     10.739 |    1.42x | Blood |
| format:ppt (3 fixtures)                      |     10.577 |      7.472 |    1.42x | Blood |
| format:xls (1 fixtures)                      |      3.750 |      2.718 |    1.38x | Blood |
| format:xlsb (1 fixtures)                     |      4.017 |      2.643 |    1.52x | Blood |
| format:rtf (6 fixtures)                      |     20.717 |     15.053 |    1.38x | Blood |
| format:pdf (3 fixtures)                      |     15.782 |      9.309 |    1.70x | Blood |

## Total

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| TOTAL all 56 fixtures                        |    215.832 |    150.223 |    1.44x | Blood |

## Every fixture

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| csv/handmade-quoted.csv                      |      3.681 |      2.598 |    1.42x | Blood |
| csv/handmade-semicolon.csv                   |      3.711 |      2.621 |    1.42x | Blood |
| csv/handmade-utf16.csv                       |      4.000 |      2.691 |    1.49x | Blood |
| csv/sheet.csv                                |      4.504 |      2.762 |    1.63x | Blood |
| epub/book.epub                               |      4.300 |      2.842 |    1.51x | Blood |
| epub/handmade-css-links.epub                 |      3.826 |      2.745 |    1.39x | Blood |
| epub/handmade-features.epub                  |      4.006 |      2.892 |    1.39x | Blood |
| epub/handmade-math.epub                      |      3.956 |      2.793 |    1.42x | Blood |
| docx/handmade-altpath.docx                   |      3.654 |      2.647 |    1.38x | Blood |
| docx/handmade-blockstyle.docx                |      3.612 |      2.580 |    1.40x | Blood |
| docx/handmade-manyrefs.docx                  |      3.694 |      2.887 |    1.28x | Blood |
| docx/handmade-math.docx                      |      3.682 |      2.689 |    1.37x | Blood |
| docx/handmade-numbering.docx                 |      5.297 |      3.873 |    1.37x | Blood |
| docx/handmade-ole.docx                       |      3.426 |      2.426 |    1.41x | Blood |
| docx/handmade-outline.docx                   |      3.369 |      2.309 |    1.46x | Blood |
| docx/handmade-rich.docx                      |      3.513 |      2.523 |    1.39x | Blood |
| docx/handmade-strict.docx                    |      3.554 |      2.479 |    1.43x | Blood |
| docx/handmade-tables.docx                    |      3.436 |      2.404 |    1.43x | Blood |
| docx/text.docx                               |      4.148 |      2.998 |    1.38x | Blood |
| odt/handmade-blockstyle.odt                  |      3.453 |      2.410 |    1.43x | Blood |
| odt/handmade-defaults.odt                    |      3.387 |      2.355 |    1.44x | Blood |
| odt/handmade-lists.odt                       |      3.459 |      2.457 |    1.41x | Blood |
| odt/handmade-manifestcomment.odt             |      3.305 |      2.262 |    1.46x | Blood |
| odt/handmade-math.odt                        |      3.425 |      2.397 |    1.43x | Blood |
| odt/text.odt                                 |      3.890 |      2.596 |    1.50x | Blood |
| ods/handmade-durations.ods                   |      3.425 |      2.337 |    1.47x | Blood |
| ods/handmade-gaps.ods                        |      3.339 |      2.368 |    1.41x | Blood |
| ods/sheet.ods                                |      3.879 |      2.699 |    1.44x | Blood |
| odp/pres.odp                                 |      4.491 |      3.064 |    1.47x | Blood |
| pptx/handmade-altpath.pptx                   |      4.154 |      2.850 |    1.46x | Blood |
| pptx/handmade-inherit.pptx                   |      3.969 |      2.712 |    1.46x | Blood |
| pptx/handmade-links.pptx                     |      3.769 |      2.704 |    1.39x | Blood |
| pptx/handmade-math.pptx                      |      3.611 |      2.582 |    1.40x | Blood |
| pptx/handmade-order.pptx                     |      4.203 |      2.936 |    1.43x | Blood |
| pptx/handmade-strict.pptx                    |      3.914 |      2.774 |    1.41x | Blood |
| pptx/pres.pptx                               |      4.034 |      2.814 |    1.43x | Blood |
| xlsx/handmade-merged.xlsx                    |      4.545 |      3.340 |    1.36x | Blood |
| xlsx/sheet.xlsx                              |      4.080 |      2.870 |    1.42x | Blood |
| doc/handmade-blockstyle.doc                  |      3.565 |      2.520 |    1.41x | Blood |
| doc/handmade-cyrillic.doc                    |      3.890 |      2.603 |    1.49x | Blood |
| doc/handmade-shiftjis.doc                    |      3.987 |      2.834 |    1.41x | Blood |
| doc/text.doc                                 |      3.841 |      2.782 |    1.38x | Blood |
| ppt/handmade-multimaster.ppt                 |      3.425 |      2.392 |    1.43x | Blood |
| ppt/handmade-sparsenotes.ppt                 |      3.558 |      2.411 |    1.48x | Blood |
| ppt/pres.ppt                                 |      3.595 |      2.668 |    1.35x | Blood |
| xls/sheet.xls                                |      3.750 |      2.718 |    1.38x | Blood |
| xlsb/handmade-sheet.xlsb                     |      4.017 |      2.643 |    1.52x | Blood |
| rtf/handmade-bin.rtf                         |      3.796 |      2.776 |    1.37x | Blood |
| rtf/handmade-blockstyle.rtf                  |      3.457 |      2.575 |    1.34x | Blood |
| rtf/handmade-cocoa.rtf                       |      3.492 |      2.481 |    1.41x | Blood |
| rtf/handmade-math.rtf                        |      3.288 |      2.401 |    1.37x | Blood |
| rtf/handmade-merge.rtf                       |      3.086 |      2.194 |    1.41x | Blood |
| rtf/text.rtf                                 |      3.599 |      2.626 |    1.37x | Blood |
| pdf/handmade-mixed.pdf                       |      4.078 |      2.481 |    1.64x | Blood |
| pdf/handmade-scanned.pdf                     |      3.840 |      2.322 |    1.65x | Blood |
| pdf/text.pdf                                 |      7.864 |      4.507 |    1.74x | Blood |

## Biggest corpus files

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| ppt/pres.ppt                                 |      3.219 |      2.321 |    1.39x | Blood |
| malformed/brokenpersist--recovers.ppt        |      3.103 |      2.193 |    1.42x | Blood |
| abuse/imagebomb--errors.docx                 |      3.120 |      2.241 |    1.39x | Blood |
| abuse/zipbomb--errors.docx                   |      3.096 |      2.212 |    1.40x | Blood |
| pdf/text.pdf                                 |      8.214 |      4.576 |    1.79x | Blood |
| odt/text.odt                                 |      3.944 |      2.755 |    1.43x | Blood |
| doc/text.doc                                 |      3.471 |      2.389 |    1.45x | Blood |
| rtf/text.rtf                                 |      3.697 |      2.691 |    1.37x | Blood |
| odp/pres.odp                                 |      3.940 |      2.723 |    1.45x | Blood |
| ods/sheet.ods                                |      3.566 |      2.427 |    1.47x | Blood |
| pptx/pres.pptx                               |      4.505 |      3.207 |    1.40x | Blood |
| docx/text.docx                               |      4.653 |      3.402 |    1.37x | Blood |

## Generated large fixtures

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| large.csv                                    |     99.849 |     84.824 |    1.18x | Blood |
| large.docx                                   |     21.437 |     16.033 |    1.34x | Blood |
| large.epub                                   |      6.842 |      5.540 |    1.24x | Blood |
| large.odp                                    |      5.491 |      4.196 |    1.31x | Blood |
| large.ods                                    |     28.641 |     17.769 |    1.61x | Blood |
| large.odt                                    |     14.308 |      9.947 |    1.44x | Blood |
| large.pdf                                    |     11.274 |      7.356 |    1.53x | Blood |
| large.pptx                                   |      5.977 |      3.997 |    1.50x | Blood |
| large.rtf                                    |     18.235 |     14.796 |    1.23x | Blood |
| large.xlsx                                   |     65.293 |     41.728 |    1.56x | Blood |

## Repeated conversions

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| csv/sheet.csv x10                            |     39.291 |     26.192 |    1.50x | Blood |
| epub/book.epub x10                           |     40.441 |     27.918 |    1.45x | Blood |
| docx/text.docx x10                           |     45.437 |     31.966 |    1.42x | Blood |
| odt/text.odt x10                             |     43.423 |     30.080 |    1.44x | Blood |
| ods/sheet.ods x10                            |     40.936 |     27.810 |    1.47x | Blood |
| odp/pres.odp x10                             |     44.706 |     30.189 |    1.48x | Blood |
| pptx/pres.pptx x10                           |     42.943 |     30.754 |    1.40x | Blood |
| xlsx/sheet.xlsx x10                          |     41.633 |     28.750 |    1.45x | Blood |
| doc/text.doc x10                             |     38.485 |     27.565 |    1.40x | Blood |
| ppt/pres.ppt x10                             |     42.027 |     27.857 |    1.51x | Blood |
| xls/sheet.xls x10                            |     38.634 |     26.963 |    1.43x | Blood |
| xlsb/handmade-sheet.xlsb x10                 |     38.281 |     26.911 |    1.42x | Blood |
| rtf/text.rtf x10                             |     45.017 |     32.361 |    1.39x | Blood |
| pdf/text.pdf x10                             |     85.159 |     48.633 |    1.75x | Blood |

## CLI startup

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| cli:startup --version                        |      3.469 |      2.421 |    1.43x | Blood |
| cli:startup --help                           |      3.361 |      2.298 |    1.46x | Blood |
| cli:startup no-args                          |      3.297 |      2.333 |    1.41x | Blood |

## --assets path

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| assets:docx/handmade-ole.docx                |      3.708 |      2.676 |    1.39x | Blood |
| assets:docx/text.docx                        |      4.810 |      3.584 |    1.34x | Blood |
| assets:doc/text.doc                          |      4.120 |      2.965 |    1.39x | Blood |
| assets:rtf/handmade-bin.rtf                  |      3.859 |      2.543 |    1.52x | Blood |

## Summary

- Benchmarks: 99 individual + 14 format totals + total
- Blood faster: 114
- Rust faster: 0
- Parity: all benchmarked fixtures match the reference output
