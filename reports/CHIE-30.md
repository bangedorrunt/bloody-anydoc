# CHIE-30 — bloodyanydoc Phase 1: modern ZIP+XML formats

## Outcome

Phase 1 of the pure-Blood port of `firecrawl/anydoc` v0.2.5 (pinned
`6feb6c2aedd69b97fa8af112ffeb187dcf79986e`) is complete on
`bangedorrunt/bloodyanydoc` `main`. All modern ZIP+XML formats are ported,
wired into `to_markdown` / `to_markdown_bytes` / `to_document` and format
detection, and verified against the reference snapshots and the Rust
reference binary.

**Formats ported**

- `src/formats/docx/{mod,content,numbering,styles}.blood` — DOCX/DOCM:
  OPC discovery, style toggle parity/docDefaults/heading levels/block styles,
  numbering (`abstractNum`/`num`/`lvlOverride`/`numStyleLink`, counters,
  `lvlRestart`, composite labels), paragraphs/runs/fields/hyperlinks/
  bookmarks/notes, tables (`gridSpan`/`vMerge`/`hMerge`/`gridBefore`/
  `gridAfter`), text boxes, charts/SmartArt, images/OLE, OMML math,
  `mc:AlternateContent`.
- `src/formats/odf/{mod,styles,table,text}.blood` — ODT/ODS/ODP: encrypted
  manifest detection, styles.xml + content.xml style collection with
  tri-state deltas and cycle errors, list/outline numbering, tables with
  covered cells/repeats/expansion budgets/value-attribute fallback/
  durations/checkboxes, text (headings, lists, spans, links, notes, frames,
  images, MathML formulas), presentations (slides, title headings, speaker
  notes as quotes).
- `src/formats/pptx/{mod,cascade}.blood` — PPTX/PPTM/PPSX/PPSM: `sldIdLst`
  order, slide→layout→master placeholder/`txStyles`→`defaultTextStyle`
  cascade, bullets/auto-numbering and wrap labels, shapes/groups/tables/
  charts/SmartArt/OLE/pictures, slide-to-slide anchor links, speaker notes.
- `src/formats/sheet/{mod,xlsx,numfmt,controls}.blood` — XLSX/XLSM:
  workbook/sheets (visible only), shared strings, styles/number formats
  (builtin/custom, dates 1900/1904, fictitious leap day, times, durations,
  percentages, currency, fractions, scientific, text sections), cell types,
  hidden rows/cols/sheets, merge remapping, workbook-wide grid budget, VML
  form-control checkboxes. OLE/BIFF `.xls` and binary `.xlsb` return
  `Unsupported("legacy xls/xlsb parser is not ported yet")` (Phase 2).
- Shared helpers: `list`, `numbering`, `chain`, `blockstyle`, `fields`,
  `grid`, `mc`, `drawingml`, `floatfmt`, `math/omml`, `math/mod` (plus the
  existing `text`, `uri`, `delta`, `assets`, `header`, `html`, `math/tex`,
  `math/mathml`). Fixed a real bug in `shared/header.blood` (`is_temporal`
  now classifies bare clock times like `26:00:00` as temporal, matching the
  reference); ODF uses the shared helper again.
- Wiring: `src/formats/parse.blood` dispatches Docx/Odt/Ods/Odp/Pptx/Excel;
  PDF seam unchanged (`pkg/pdf`).

**Verification**

- Snapshot parity (`src/phase1_snapshot_tests.blood`): DOCX 11/11, ODT 6/6,
  ODS 3/3, ODP 1/1, PPTX 7/7, XLSX 2/2, malformed DOCX/ODT 7/7 match the
  reference insta snapshots byte-for-byte.
- Differential harness (`src/differential_tests.blood`, gated
  `ANYDOC_DIFF=1`): 48 cases pass against the Rust reference binary —
  38 CSV/EPUB/DOCX/ODT/ODS/ODP/PPTX/XLSX fixtures, 7 malformed DOCX/ODT
  fixtures, 2 PDF OCR error cases, and `pdf/text.pdf` success/non-empty.
- `pkg/verify` models (all with conformance SUTs over real code, broken
  SUTs, planted mutants caught by `verify.breaks`, and honest survives):
  - `numbering_model` (10 tests): 3-level OOXML counter protocol over real
    `docx.numbering.parse` + `Counters`; 5 planted bugs (`ignore-restart`,
    `no-increment`, `no-restart-schedule`, `start-zero`, `no-label`); 3
    broken SUTs caught as `ConformDrift`.
  - `list_model` (10 tests): flat-entry list assembly over real
    `shared.list.flush_list`; 5 planted bugs (`no-restart-split`,
    `no-instance-split`, `no-marker-split`, `no-nesting`, `empty-list`); 3
    broken SUTs caught.
  - `style_model` (9 tests): style-chain cascade over real
    `shared.chain.StyleChains` + `shared.delta.StyleDelta`; 4 planted bugs
    (`parent-wins`, `no-cycle`, `ignore-parent`, `default-on`); 3 broken
    SUTs caught.
  - `grid_model` (11 tests, Phase 0): table `GridBuilder` protocol; 5
    planted bugs; 3 broken SUTs caught.
- Property tests: 7 shared (`parse_percent_pattern` round-trip,
  `composite_label`, `StyleDelta.merge`, `StyleChains.walk`, `flush_list`,
  `hyperlink_target`, float formatting) and 4 Phase 1 (ODF `duration_text`
  hours/minutes/seconds and weeks/days, XLSX `NumberFormat` `0`/`0.00`,
  `rk_number` integer/hundredths), plus the existing Phase 0 property tests.

**Gates (final tree)**

- `blood check` — `ok: check`.
- `BLOOD_NO_VERDICT_CACHE=1 blood test` — 317 picked, 317 passed, 0 failed,
  0 refused.
- `blood lint src cli/src` — exit 0, 0 warnings/errors (advice only).
- `blood build` — ok, `./anydoc` built.
- `ANYDOC_DIFF=1 ANYDOC_REF_BIN=/tmp/anydoc-ref/target/debug/examples/convert
  blood test src/differential_tests.blood` — 1 picked, 1 passed (48 cases).

**Documented gaps**

- Legacy DOC/PPT/XLS/XLSB/RTF are Phase 2; `shared/binary` and
  `shared/officeart` are deferred with them. XLSX/XLSM are ported; `.xls`
  and `.xlsb` return `Unsupported` (encrypted OLE still reports `Encrypted`).
- PDF still uses the `pkg/pdf` seam (raw text extraction, `NeedsOcr`
  detection); switching to the Blood pdf-inspector port is a later phase.
- `pkg/zip` reports `Error.Truncated`/`Error.Malformed` where the Rust `zip`
  crate says `invalid Zip archive: Could not find EOCD`; `docx.parse`
  normalizes those two open-error strings so malformed DOCX snapshots match.
- Spreadsheet `numfmt` uses `std.text.fmt_f64_sci` (half-away rounding)
  instead of Rust `{:.14e}` (ties-to-even); only exact 15-significant-digit
  decimal ties could differ. `render_scientific` uses `std.f64.pow` vs Rust
  `powi`; all ported cases match.
- Reference `log::debug`/`log::warn` calls are omitted (no behavior change).
- The exhaustive closest-rational test in `sheet_tests` is scaled to 100
  iterations × 1–3 denominator places for runtime; the exact `1/3` dyadic
  case is kept.

## PR

No PR — pushed directly to `bangedorrunt/bloodyanydoc` `main` with explicit
refspec `git push origin HEAD:refs/heads/main`. Code commit:
`2f0c37ae0d3d7b185909798c39a65b750a15f0cc` (plus this report commit).
Subagent branches merged: `phase1-docx` (`463176d`), `phase1-odf`
(`1099f3b`), `phase1-pptx` (`186fe46`), `phase1-sheet` (`4ce43de`).

## Needs

None. Phase 1 is complete and all gates are green. Next: Phase 2 legacy
formats (DOC/PPT/XLS/XLSB/RTF + `shared/binary`/`shared/officeart`), then
switch the PDF seam to the Blood pdf-inspector port.

## Cost

$0.00 (no-charge route). One owner thread plus four device subagents
(docx/odf/pptx/sheet), no external spend.

## Lesson

- Blood ownership rules shaped the port: `for x in vec` borrows (use
  `for x in move vec` or `.clone()` when storing), `match` copies enum
  payloads (reassign the enum to mutate), and `let mut` is gone. The
  subagents hit these repeatedly; the shared helper API and existing Phase 0
  code were enough to converge.
- `std.text.show(f64)` is Debug-like (`4e-7`, `12.0`), not Rust `Display`;
  `shared/floatfmt.blood` expands the shortest round-trip form to decimal
  notation and rounds to 15 significant digits for spreadsheets.
- The ODF subagent found a real Phase 0 bug in `shared/header.blood`:
  `is_temporal` tested the time part instead of the date part for bare clock
  times, misclassifying duration columns as headers. Fixing the shared
  helper let ODF drop its local copy.
- Parallelizing by format family on device worktrees worked well: each
  subagent ported one family against the shared helpers, verified its own
  snapshots, and pushed a branch; the owner merged, wired dispatch, fixed
  cross-cutting issues, and ran the full gates.
