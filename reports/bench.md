# anydoc benchmark: Blood vs Rust

- Code commit: `efb2c69` (Blood 0.0.30 migration plus Batches 1-3 performance fixes; `pdf_inspector` pin `06d098ecc79cfbef7992c4d5125568465ecf81e3`, hash `blake3:2c8ea52ea821d764902564637e8c4314ea22b80fdec0413bc5814f675a4aa0a4`)
- Machine: Mikasa, macOS arm64 (Apple M4 Max, 36 GB)
- Rust reference: `firecrawl/anydoc` pinned `6feb6c2aedd69b97fa8af112ffeb187dcf79986e`, built from a temp copy of `reference/anydoc` with the `[workspace]` table removed, `cargo build --release --example convert` (`[profile.release] lto = "thin"`)
- Blood: `PATH="$HOME/.blood/toolchains/v0.0.30:$PATH" scripts/build-release.sh` (`blood build --lto full`, non-PGO full LTO)
- Method: `python3 scripts/bench.py --ref <temp release convert> --blood ./anydoc` — cold-process medians (15 samples, interleaved order per sample, startup 40, repeat 10x). Every benchmarked fixture is also output-parity checked against the reference (`pdf/text.pdf` matches the recorded Blood pdf-inspector snapshot, mirroring `scripts/diff.sh`).
- Result: Blood wins 113 of 114 benchmarks (99 individual + 14 format totals + total), 0.99x-1.95x (median 1.40x; total 1.39x); `large.epub` is 0.99x (Rust 5.798 ms vs Blood 5.857 ms); parity clean.

# anydoc benchmark: Blood vs Rust (release, interleaved, median)

Rust:  /private/var/folders/z4/_8p90dn53gl9y4_7cm7rgf3m0000gn/T/opencode/anydoc-ref-030-target/release/examples/convert
Blood: /Users/bangedorrunt/.t3/worktrees/bloody-anydoc/t3-6ed5c288-c92e5aa9abd3dfd0/anydoc
Samples: 15 (startup 40, repeat 10x)

## Per-format fixture totals

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| format:csv (4 fixtures)                      |     14.664 |     10.353 |    1.42x | Blood |
| format:epub (4 fixtures)                     |     15.288 |     11.179 |    1.37x | Blood |
| format:docx (11 fixtures)                    |     41.803 |     29.779 |    1.40x | Blood |
| format:odt (6 fixtures)                      |     22.638 |     16.354 |    1.38x | Blood |
| format:ods (3 fixtures)                      |      9.937 |      7.161 |    1.39x | Blood |
| format:odp (1 fixtures)                      |      3.685 |      2.641 |    1.40x | Blood |
| format:pptx (7 fixtures)                     |     22.405 |     16.116 |    1.39x | Blood |
| format:xlsx (2 fixtures)                     |      6.438 |      4.625 |    1.39x | Blood |
| format:doc (4 fixtures)                      |     12.444 |      8.967 |    1.39x | Blood |
| format:ppt (3 fixtures)                      |      9.128 |      6.673 |    1.37x | Blood |
| format:xls (1 fixtures)                      |      2.969 |      2.304 |    1.29x | Blood |
| format:xlsb (1 fixtures)                     |      3.107 |      2.245 |    1.38x | Blood |
| format:rtf (6 fixtures)                      |     18.414 |     13.523 |    1.36x | Blood |
| format:pdf (3 fixtures)                      |     15.603 |     10.697 |    1.46x | Blood |

## Total

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| TOTAL all 56 fixtures                        |    198.523 |    142.616 |    1.39x | Blood |

## Every fixture

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| csv/handmade-quoted.csv                      |      3.674 |      2.536 |    1.45x | Blood |
| csv/handmade-semicolon.csv                   |      3.662 |      2.662 |    1.38x | Blood |
| csv/handmade-utf16.csv                       |      3.707 |      2.575 |    1.44x | Blood |
| csv/sheet.csv                                |      3.621 |      2.581 |    1.40x | Blood |
| epub/book.epub                               |      3.952 |      2.924 |    1.35x | Blood |
| epub/handmade-css-links.epub                 |      3.773 |      2.797 |    1.35x | Blood |
| epub/handmade-features.epub                  |      3.817 |      2.757 |    1.38x | Blood |
| epub/handmade-math.epub                      |      3.747 |      2.701 |    1.39x | Blood |
| docx/handmade-altpath.docx                   |      3.670 |      2.613 |    1.40x | Blood |
| docx/handmade-blockstyle.docx                |      3.927 |      2.795 |    1.41x | Blood |
| docx/handmade-manyrefs.docx                  |      3.779 |      2.782 |    1.36x | Blood |
| docx/handmade-math.docx                      |      3.649 |      2.712 |    1.35x | Blood |
| docx/handmade-numbering.docx                 |      3.815 |      2.800 |    1.36x | Blood |
| docx/handmade-ole.docx                       |      3.714 |      2.580 |    1.44x | Blood |
| docx/handmade-outline.docx                   |      3.635 |      2.581 |    1.41x | Blood |
| docx/handmade-rich.docx                      |      3.751 |      2.675 |    1.40x | Blood |
| docx/handmade-strict.docx                    |      3.723 |      2.578 |    1.44x | Blood |
| docx/handmade-tables.docx                    |      3.687 |      2.581 |    1.43x | Blood |
| docx/text.docx                               |      4.452 |      3.081 |    1.44x | Blood |
| odt/handmade-blockstyle.odt                  |      3.635 |      2.640 |    1.38x | Blood |
| odt/handmade-defaults.odt                    |      3.578 |      2.533 |    1.41x | Blood |
| odt/handmade-lists.odt                       |      3.781 |      2.682 |    1.41x | Blood |
| odt/handmade-manifestcomment.odt             |      3.735 |      2.641 |    1.41x | Blood |
| odt/handmade-math.odt                        |      3.702 |      2.734 |    1.35x | Blood |
| odt/text.odt                                 |      4.208 |      3.124 |    1.35x | Blood |
| ods/handmade-durations.ods                   |      3.421 |      2.610 |    1.31x | Blood |
| ods/handmade-gaps.ods                        |      3.090 |      2.196 |    1.41x | Blood |
| ods/sheet.ods                                |      3.426 |      2.354 |    1.46x | Blood |
| odp/pres.odp                                 |      3.685 |      2.641 |    1.40x | Blood |
| pptx/handmade-altpath.pptx                   |      3.199 |      2.266 |    1.41x | Blood |
| pptx/handmade-inherit.pptx                   |      3.262 |      2.314 |    1.41x | Blood |
| pptx/handmade-links.pptx                     |      3.109 |      2.223 |    1.40x | Blood |
| pptx/handmade-math.pptx                      |      3.063 |      2.243 |    1.37x | Blood |
| pptx/handmade-order.pptx                     |      3.042 |      2.239 |    1.36x | Blood |
| pptx/handmade-strict.pptx                    |      3.134 |      2.242 |    1.40x | Blood |
| pptx/pres.pptx                               |      3.597 |      2.589 |    1.39x | Blood |
| xlsx/handmade-merged.xlsx                    |      3.054 |      2.223 |    1.37x | Blood |
| xlsx/sheet.xlsx                              |      3.385 |      2.402 |    1.41x | Blood |
| doc/handmade-blockstyle.doc                  |      2.963 |      2.127 |    1.39x | Blood |
| doc/handmade-cyrillic.doc                    |      2.923 |      2.113 |    1.38x | Blood |
| doc/handmade-shiftjis.doc                    |      3.025 |      2.187 |    1.38x | Blood |
| doc/text.doc                                 |      3.534 |      2.539 |    1.39x | Blood |
| ppt/handmade-multimaster.ppt                 |      3.061 |      2.194 |    1.40x | Blood |
| ppt/handmade-sparsenotes.ppt                 |      2.981 |      2.135 |    1.40x | Blood |
| ppt/pres.ppt                                 |      3.085 |      2.343 |    1.32x | Blood |
| xls/sheet.xls                                |      2.969 |      2.304 |    1.29x | Blood |
| xlsb/handmade-sheet.xlsb                     |      3.107 |      2.245 |    1.38x | Blood |
| rtf/handmade-bin.rtf                         |      2.985 |      2.248 |    1.33x | Blood |
| rtf/handmade-blockstyle.rtf                  |      2.939 |      2.157 |    1.36x | Blood |
| rtf/handmade-cocoa.rtf                       |      2.952 |      2.166 |    1.36x | Blood |
| rtf/handmade-math.rtf                        |      3.084 |      2.239 |    1.38x | Blood |
| rtf/handmade-merge.rtf                       |      2.954 |      2.093 |    1.41x | Blood |
| rtf/text.rtf                                 |      3.500 |      2.620 |    1.34x | Blood |
| pdf/handmade-mixed.pdf                       |      4.024 |      2.540 |    1.58x | Blood |
| pdf/handmade-scanned.pdf                     |      3.741 |      2.415 |    1.55x | Blood |
| pdf/text.pdf                                 |      7.839 |      5.743 |    1.37x | Blood |

## Biggest corpus files

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| ppt/pres.ppt                                 |      3.020 |      2.328 |    1.30x | Blood |
| malformed/brokenpersist--recovers.ppt        |      3.055 |      2.206 |    1.38x | Blood |
| abuse/imagebomb--errors.docx                 |      3.129 |      2.177 |    1.44x | Blood |
| abuse/zipbomb--errors.docx                   |      3.222 |      2.212 |    1.46x | Blood |
| pdf/text.pdf                                 |      7.949 |      5.704 |    1.39x | Blood |
| odt/text.odt                                 |      3.581 |      2.506 |    1.43x | Blood |
| doc/text.doc                                 |      3.451 |      2.572 |    1.34x | Blood |
| rtf/text.rtf                                 |      3.629 |      2.684 |    1.35x | Blood |
| odp/pres.odp                                 |      3.737 |      2.596 |    1.44x | Blood |
| ods/sheet.ods                                |      3.367 |      2.413 |    1.40x | Blood |
| pptx/pres.pptx                               |      3.638 |      2.556 |    1.42x | Blood |
| docx/text.docx                               |      3.963 |      2.888 |    1.37x | Blood |

## Generated large fixtures

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| large.csv                                    |     88.702 |     63.430 |    1.40x | Blood |
| large.docx                                   |     17.442 |     10.893 |    1.60x | Blood |
| large.epub                                   |      5.798 |      5.857 |    0.99x | Rust |
| large.odp                                    |      3.881 |      2.689 |    1.44x | Blood |
| large.ods                                    |     25.450 |     15.406 |    1.65x | Blood |
| large.odt                                    |     12.937 |      8.896 |    1.45x | Blood |
| large.pdf                                    |     10.086 |      5.163 |    1.95x | Blood |
| large.pptx                                   |      4.703 |      3.236 |    1.45x | Blood |
| large.rtf                                    |     17.107 |     11.640 |    1.47x | Blood |
| large.xlsx                                   |     59.546 |     35.665 |    1.67x | Blood |

## Repeated conversions

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| csv/sheet.csv x10                            |     32.121 |     22.185 |    1.45x | Blood |
| epub/book.epub x10                           |     33.749 |     25.137 |    1.34x | Blood |
| docx/text.docx x10                           |     48.277 |     34.012 |    1.42x | Blood |
| odt/text.odt x10                             |     46.408 |     33.402 |    1.39x | Blood |
| ods/sheet.ods x10                            |     45.574 |     31.778 |    1.43x | Blood |
| odp/pres.odp x10                             |     49.803 |     35.901 |    1.39x | Blood |
| pptx/pres.pptx x10                           |     48.833 |     34.304 |    1.42x | Blood |
| xlsx/sheet.xlsx x10                          |     34.506 |     26.104 |    1.32x | Blood |
| doc/text.doc x10                             |     32.729 |     24.075 |    1.36x | Blood |
| ppt/pres.ppt x10                             |     31.576 |     22.955 |    1.38x | Blood |
| xls/sheet.xls x10                            |     31.687 |     22.671 |    1.40x | Blood |
| xlsb/handmade-sheet.xlsb x10                 |     31.380 |     22.380 |    1.40x | Blood |
| rtf/text.rtf x10                             |     35.895 |     26.358 |    1.36x | Blood |
| pdf/text.pdf x10                             |     81.457 |     56.377 |    1.44x | Blood |

## CLI startup

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| cli:startup --version                        |      2.903 |      2.087 |    1.39x | Blood |
| cli:startup --help                           |      2.851 |      2.034 |    1.40x | Blood |
| cli:startup no-args                          |      3.061 |      2.091 |    1.46x | Blood |

## --assets path

| Benchmark                                    |    Rust ms |   Blood ms |  Speedup | Winner |
| -------------------------------------------- | ----------: | ----------: | --------: | :----- |
| assets:docx/handmade-ole.docx                |      3.341 |      2.516 |    1.33x | Blood |
| assets:docx/text.docx                        |      4.387 |      2.959 |    1.48x | Blood |
| assets:doc/text.doc                          |      3.842 |      2.753 |    1.40x | Blood |
| assets:rtf/handmade-bin.rtf                  |      3.270 |      2.331 |    1.40x | Blood |

## Summary

- Benchmarks: 99 individual + 14 format totals + total
- Blood faster: 113
- Rust faster: 1
  - large.epub: rust 5.798ms vs blood 5.857ms (0.99x)
- Parity: all benchmarked fixtures match the reference output
