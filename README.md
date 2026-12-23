# bloodyanydoc

A pure-Blood port of [firecrawl/anydoc](https://github.com/firecrawl/anydoc)
v0.2.5 (MIT, pinned at `6feb6c2aedd69b97fa8af112ffeb187dcf79986e`): a fast
library that converts documents (Word, PowerPoint, Excel, OpenDocument, RTF,
EPUB, CSV, PDF) into GitHub-Flavored Markdown.

**Scope (user directive):** the core Rust library only — format detection,
`to_markdown` / `to_markdown_bytes` / `to_document`, `ConvertError`, the
document model, the Markdown renderer, the package layer, and the format
parsers. The Node.js, Python, and WebAssembly bindings are **not** ported, and
there are no hosted OCR or network options (the Rust crate has none). A
minimal CLI entry exists only to build and run differential tests.

**Status: Phase 1 complete.** Phase 0 shipped the scaffold,
error/model/render/package/detect, CSV, EPUB, and PDF (via the built-in
`pkg/pdf` seam). Phase 1 adds the modern ZIP+XML formats — DOCX/DOCM,
ODT/ODS/ODP, PPTX/PPTM/PPSX/PPSM, and XLSX/XLSM — plus the shared helpers
they need (list assembly, numbering patterns, style chains, block styles,
fields, edge grids, markup compatibility, DrawingML charts/SmartArt, and
OMML math), wired into `to_markdown`/`to_markdown_bytes`/`to_document` and
format detection. Snapshot tests cover every modern fixture, the gated
differential harness compares them against the Rust reference binary, and
`pkg/verify` models cover numbering counters, list assembly, style cascade,
and the table grid builder. Phase 2 remains: legacy DOC/PPT/XLS/XLSB/RTF
and switching the PDF seam to the Blood pdf-inspector port when it lands.

## Requirements

- Blood 0.0.19 (`export PATH="$HOME/.blood/bin:$PATH"`).
- Built-in Blood packages resolved from the package registry: `zip`, `pdf`,
  `csv`, and `verify` (declared in `package.blood`; cached under
  `.blood/pkgs/`). No other runtime dependencies.
- The Rust reference source is vendored under `reference/anydoc/` at the
  pinned commit (`reference/anydoc/PINNED_COMMIT`) for fixtures, snapshots,
  and differential comparison. It is not built by the Blood gates.

## Build, test, lint

```bash
export PATH="$HOME/.blood/bin:$PATH"

blood check              # type/ownership/effect check
blood test               # 317 tests (unit, fixture snapshot, property, verify model)
blood lint src cli/src   # 0 warnings (advice only)
blood build              # builds ./anydoc
./anydoc reference/anydoc/tests/fixtures/csv/sheet.csv
```

Gated differential test against the Rust reference binary:

```bash
# Build the reference example from a full firecrawl/anydoc checkout:
#   cargo build --example convert
ANYDOC_DIFF=1 ANYDOC_REF_BIN=/path/to/anydoc/target/debug/examples/convert \
  blood test src/differential_tests.blood
```

The differential test compares stdout and exit code for every CSV, EPUB,
DOCX, ODT, ODS, ODP, PPTX, and XLSX fixture, the malformed DOCX/ODT
fixtures, and the `NeedsOcr` error text for the scanned/mixed PDF fixtures.
`pdf/text.pdf` is checked for success and non-empty output only (see gaps).

## Public API

The library lives in `src/lib.blood` (`namespace anydoc`):

```blood
pub enum Format { Doc, Docx, Odt, Pdf, Ppt, Pptx, Rtf, Epub, Excel, Ods, Odp, Csv }

pub fn Format.from_bytes(bytes: Vec<u8>) -> Option<Format>
pub fn Format.from_extension(ext: str) -> Option<Format>
pub fn Format.from_path(path: str) -> Option<Format>

pub fn to_markdown(path: str) -> Result<str, anydoc.error.ConvertError> needs { std.sys.Fs }
pub fn to_markdown_bytes(bytes: Vec<u8>, format: Option<Format>) -> Result<str, anydoc.error.ConvertError>
pub fn to_document(bytes: Vec<u8>, format: Option<Format>) -> Result<anydoc.model.Document, anydoc.error.ConvertError>
```

`ConvertError` (`anydoc.error`) mirrors the Rust variants: `Unsupported`,
`NeedsOcr { pages, page_count }`, `Malformed { part, detail }`, `Encrypted`,
`ResourceLimit { limit, detail }`, `MissingPart { part }`, `Io`. Its
`message()` matches the Rust `Display` output and `code()` matches the stable
machine-readable names (`unsupported`, `needsOcr`, `malformed`, `encrypted`,
`resourceLimit`, `missingPart`, `io`).

The document model (`anydoc.model`) is the same information-preserving model:
`Document { blocks, notes, assets }`, `Block`, `Inline`, `Style`,
`LinkTarget`, `ImageSource`, `List`/`ListItem`/`MarkerKind`,
`Table`/`Cell`/`CellSlot`/`TableKind`, `Note`/`NoteKind`, `Asset`/`AssetId`,
and `GridBuilder` (the sole table-grid constructor enforcing the
exactly-once span invariant).

## Module map

| Blood module | Ported from | Role |
| --- | --- | --- |
| `src/lib.blood` | `src/lib.rs` | `Format`, public API, format resolution |
| `src/error.blood` | `src/error.rs` | `ConvertError`, messages, codes |
| `src/model.blood` | `src/model/*.rs` | document model + `GridBuilder` |
| `src/render/escape.blood` | `src/render/markdown/escape.rs` | context-sensitive escaping, URLs, fences |
| `src/render/anchors.blood` | `src/render/markdown/anchors.rs` | GFM slugs, unique ids, anchor map |
| `src/render/inline.blood` | `src/render/markdown/inline.rs` | inline normalization/rendering |
| `src/render/table.blood` | `src/render/markdown/table.rs` | table rendering |
| `src/render/markdown.blood` | `src/render/markdown/mod.rs` | block rendering, lists, notes |
| `src/render/ctx.blood` | `src/render/markdown/mod.rs` | shared render context |
| `src/package/limits.blood` | `src/package/limits.rs` | fixed safety limits |
| `src/package/path.blood` | `src/package/path.rs` | OPC/EPUB URI resolution |
| `src/package/xml.blood` | `src/package/xml.rs` | namespace-aware lenient XML DOM |
| `src/package/archive.blood` | `src/package/archive.rs` | ZIP package access, cache, budgets |
| `src/package/relationships.blood` | `src/package/relationships.rs` | typed OPC relationships |
| `src/shared/text.blood` | `src/shared/text.rs` | text cleaning, char helpers |
| `src/shared/uri.blood` | `src/shared/uri.rs` | URI classification |
| `src/shared/delta.blood` | `src/shared/delta.rs` | tri-state style deltas |
| `src/shared/assets.blood` | `src/shared/assets.rs` | embedded asset sink |
| `src/shared/header.blood` | `src/shared/header.rs` | header-row detection |
| `src/shared/math/tex.blood` | `src/shared/math/tex.rs` | LaTeX emission + Unicode tables |
| `src/shared/math/mathml.blood` | `src/shared/math/mathml.rs` | MathML → LaTeX |
| `src/shared/html.blood` | `src/shared/html.rs` | (X)HTML → blocks, minimal CSS |
| `src/shared/list.blood` | `src/shared/list.rs` | nested-list assembly with numbering identity |
| `src/shared/numbering.blood` | `src/shared/numbering.rs` | list-number pattern IR and composite labels |
| `src/shared/chain.blood` | `src/shared/chain.rs` | style-chain traversal with cycle detection |
| `src/shared/blockstyle.blood` | `src/shared/blockstyle.rs` | styled quote/code runs |
| `src/shared/fields.blood` | `src/shared/fields.rs` | Word field instructions and HYPERLINK targets |
| `src/shared/grid.blood` | `src/shared/grid.rs` | edge-based table assembly |
| `src/shared/mc.blood` | `src/shared/mc.rs` | `mc:AlternateContent` branch selection |
| `src/shared/drawingml.blood` | `src/shared/drawingml.rs` | chart and SmartArt text extraction |
| `src/shared/floatfmt.blood` | — | Rust-Display shortest float and spreadsheet 15-digit formatting |
| `src/shared/math/omml.blood` | `src/shared/math/omml.rs` | OMML → LaTeX |
| `src/shared/math/mod.blood` | `src/shared/math/mod.rs` | math-line extraction |
| `src/formats/detect.blood` | `src/formats/detect.rs` | content-based format detection |
| `src/formats/csv.blood` | `src/formats/csv.rs` | CSV/TSV/semicolon/pipe parser |
| `src/formats/epub.blood` | `src/formats/epub/mod.rs` | EPUB spine parser |
| `src/formats/pdf.blood` | `src/formats/pdf.rs` | PDF seam over `pkg/pdf` |
| `src/formats/docx/*.blood` | `src/formats/docx/*.rs` | DOCX/DOCM parser (styles, numbering, content) |
| `src/formats/odf/*.blood` | `src/formats/odf/*.rs` | ODT/ODS/ODP parser (styles, tables, text) |
| `src/formats/pptx/*.blood` | `src/formats/pptx/*.rs` | PPTX/PPTM/PPSX/PPSM parser and cascade |
| `src/formats/sheet/*.blood` | `src/formats/sheet/{mod,xlsx,numfmt,controls}.rs` | XLSX/XLSM parser, number formats, VML checkboxes |
| `src/formats/parse.blood` | `src/formats/mod.rs` | format dispatch |
| `src/verify/grid_model.blood` | — | `pkg/verify` table grid model + conformance SUT |
| `src/verify/numbering_model.blood` | — | `pkg/verify` OOXML numbering counter model + conformance SUT |
| `src/verify/list_model.blood` | — | `pkg/verify` list assembly model + conformance SUT |
| `src/verify/style_model.blood` | — | `pkg/verify` style cascade model + conformance SUT |
| `cli/src/main.blood` | `examples/convert.rs` | minimal CLI for tests/differential |

## Verification

- **Fixture snapshots** (`src/formats_tests.blood`): every CSV, EPUB, and PDF
  fixture under `reference/anydoc/tests/fixtures/` is converted and compared
  to the reference insta snapshot (or expected `NeedsOcr` error).
- **Format detection** (`src/formats_tests.blood`): every well-formed fixture
  in all 14 format directories is detected from bytes alone; OLE stream
  names, ZIP mimetype, OPC content types/root elements, manifest/container
  fallbacks, and conventional paths are covered.
- **Unit tests**: ported from the reference tests for error messages/codes,
  model/`GridBuilder`, package path/XML/archive/relationships, shared
  text/URI/delta/assets/header/MathML/HTML, anchors, and the full Markdown
  renderer suite (59 tests).
- **Property tests** (`src/property_tests.blood`): `gfm_slug`,
  `sanitize_id`, `clean_text`, `backtick_fence`, CSV delimiter sniffing,
  header detection, and `escape_text`.
- **Phase 1 fixture snapshots** (`src/phase1_snapshot_tests.blood`): every
  DOCX (11), ODT (6), ODS (3), ODP (1), PPTX (7), and XLSX (2) fixture plus
  the malformed DOCX/ODT fixtures match the reference insta snapshots.
- **Phase 1 property tests** (`src/phase1_property_tests.blood` and
  `src/shared_property_tests.blood`): ODF duration formatting, XLSX number
  formats and RK decoding, percent-pattern round-trips, composite labels,
  style-delta merge precedence, style-chain walks/cycles, list assembly
  splits, HYPERLINK field parsing, and shortest/15-digit float formatting.
- **`pkg/verify` grid model** (`src/verify/grid_model.blood` +
  `grid_model_tests.blood`): a bounded 3×3 `GridBuilder` state machine with
  exhaustive exploration (`Proved`), conformance over the real
  `GridBuilder` (`Proved`), five planted model bugs caught by
  `verify.breaks` (`skip-pending`, `ignore-budget`, `no-trim`, `no-clamp`,
  `no-materialize`), an honest proof that survives the mutation gate, three
  broken conformance SUTs caught as `ConformDrift`, and a 200-trial property
  test over random builder sequences.
- **`pkg/verify` numbering model** (`src/verify/numbering_model.blood` +
  `numbering_model_tests.blood`): three-level OOXML counter protocol with
  starts, `lvlRestart`, composite labels, and a six-step bound; conformance
  over the real `docx.numbering.parse` + `Counters`; five planted bugs
  (`ignore-restart`, `no-increment`, `no-restart-schedule`, `start-zero`,
  `no-label`) caught by `verify.breaks`; honest proof survives; three broken
  SUTs caught as `ConformDrift`.
- **`pkg/verify` list model** (`src/verify/list_model.blood` +
  `list_model_tests.blood`): bounded flat-entry list assembly with
  identity/marker/restart splits and nesting; conformance over the real
  `shared.list.flush_list`; five planted bugs (`no-restart-split`,
  `no-instance-split`, `no-marker-split`, `no-nesting`, `empty-list`) caught;
  honest proof survives; three broken SUTs caught.
- **`pkg/verify` style model** (`src/verify/style_model.blood` +
  `style_model_tests.blood`): bounded style-chain cascade with tri-state
  deltas, child precedence, and cycle rejection; conformance over the real
  `shared.chain.StyleChains` + `shared.delta.StyleDelta`; four planted bugs
  (`parent-wins`, `no-cycle`, `ignore-parent`, `default-on`) caught; honest
  proof survives; three broken SUTs caught.

## Documented gaps and divergences

- **PDF backend**: the reference uses `pdf-inspector`, which emits Markdown
  directly and decodes font encodings/ToUnicode. This port routes PDFs
  through the built-in `pkg/pdf` package (`src/formats/pdf.blood` is the
  seam): it extracts raw content-stream text (7-bit ASCII single-byte fonts),
  detects empty pages as `NeedsOcr` using the form-feed page terminators, and
  reports `/Encrypt` as `Encrypted`. It does not produce Markdown structure
  and does not decode custom font encodings (so `pdf/text.pdf` output is raw
  glyph bytes, not the reference Markdown). Switching to the Blood
  pdf-inspector port is a one-module change.
- **Unported format parsers (Phase 2)**: legacy DOC, PPT, XLS/XLSB, and RTF
  are detected correctly but `parse` returns `ConvertError::Unsupported("…
  parser is not ported yet")`. XLSX/XLSM are ported; OLE/BIFF `.xls` and
  binary `.xlsb` return `ConvertError::Unsupported("legacy xls/xlsb parser is
  not ported yet")` (encrypted OLE still reports `Encrypted`). The shared
  legacy helpers `shared/binary` and `shared/officeart` are deferred with
  those formats. OMML math is ported and used by DOCX/PPTX/ODF snapshots.
- **DOCX zip-open error text**: `pkg/zip` reports `Error.Truncated` /
  `Error.Malformed` where the Rust `zip` crate says `invalid Zip archive:
  Could not find EOCD`; `docx.parse` normalizes those two open-error strings
  so the malformed DOCX snapshots match. Other zip errors keep the Blood
  message.
- **Spreadsheet float formatting**: `numfmt` uses `std.text.fmt_f64_sci`
  (half-away rounding) instead of Rust `{:.14e}` (ties-to-even); only exact
  15-significant-digit decimal ties could differ. `render_scientific` uses
  `std.f64.pow` vs Rust `powi`; all ported cases match.
- **Logging**: reference `log::debug`/`log::warn` calls are omitted; they do
  not change conversion behavior.
- **XML encoding**: the lenient DOM parser handles UTF-8, UTF-16LE/BE BOMs,
  and a `windows-1252`/`latin1` declaration; other declared encodings fall
  back to lossy UTF-8 (the reference uses `encoding_rs`).
- **OLE detection**: `detect_ole` performs a minimal CFB header/FAT/directory
  scan for mandated stream names (`WordDocument`, `PowerPoint Document`,
  `Workbook`/`Book`); `probe_ole` detects encrypted OOXML by scanning for the
  UTF-16LE stream names `EncryptionInfo`/`EncryptedPackage`. Full CFB
  validation is not performed.
- **Logging**: reference `log::debug`/`log::warn` calls are omitted; they do
  not change conversion behavior.
- **ZIP limits**: `pkg/zip` enforces a 1 GiB archive byte cap in addition to
  the reference limits (100,000 entries, 128 MiB per entry, 512 MiB total).
- **API shape**: `to_markdown_bytes`/`to_document` take `Option<Format>`
  rather than `impl Into<Option<Format>>`; `Format::from_path` takes `str`.
- **CLI**: minimal mirror of `examples/convert.rs` (`<file>`, `-f/--format`,
  `-o/--output`, `--assets` accepted but ignored) plus `--version`/`-V` and
  `--help`/`-h`; no stdin, no OCR options, no timing line on stderr.

## Reference

`reference/anydoc/` is the upstream Rust crate at
`6feb6c2aedd69b97fa8af112ffeb187dcf79986e` (src, tests, fixtures, snapshots,
Cargo files, README, LICENSE, examples, scripts). The Node/Python/WASM
bindings, benchmarks, and fuzz targets are intentionally not vendored.
