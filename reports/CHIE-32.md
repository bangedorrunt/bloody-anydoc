# CHIE-32 — bloodyanydoc Phase 2: legacy formats (DOC, PPT, XLS, XLSB, RTF)

## Outcome

Phase 2 of the pure-Blood port of `firecrawl/anydoc` v0.2.5 (pinned
`6feb6c2aedd69b97fa8af112ffeb187dcf79986e`) is complete on
`bangedorrunt/bloodyanydoc` `main`. All legacy formats are ported, wired into
`to_markdown` / `to_markdown_bytes` / `to_document` and format detection,
and verified against the reference snapshots and the Rust reference binary.
No stubs or unimplemented paths remain.

**Formats and shared layer ported**

- `src/shared/binary.blood` — checked little-endian readers (`get_u16`,
  `get_u32`, `utf16le_units`) and a pure-Blood OLE2/CFB compound-file reader
  (header, DIFAT chain, FAT, directory tree with CFB name ordering, MiniFAT,
  mini stream, bounded `read_ole_stream` with `MissingPart` / `Malformed` /
  `ResourceLimit` parity). `detect_ole` and `probe_ole` now use the real
  reader instead of a raw byte scan.
- `src/shared/officeart.blood` — OfficeArt record walk, blip decode
  (bitmap/metafile, raw-deflate metafiles via `std.compress.deflate`), FBSE
  embedded blips, bounded container descent.
- `src/shared/encoding.blood` + `encoding_tables.blood` — WHATWG /
  `encoding_rs` 0.8.35-compatible code-page decoding (single-byte pages 874
  and 1250–1258; double-byte Shift_JIS, GBK, Big5, EUC-KR with the reconsume
  rule), shared by DOC, RTF, and XLS.
- `src/formats/doc/{mod,lists,sprm,stsh}.blood` — binary Word 97-2003 `.doc`:
  FIB, piece table/Clx/Prm0, UTF-16 CP indexing, FKP CHPX/PAPX runs, STSH
  style chains, sprm application, PlfLst/PlfLfo lists, notes, fields, tables,
  pictures (`PICF` + OfficeArt in the Data stream).
- `src/formats/ppt/{mod,styletext}.blood` — binary PowerPoint
  `.ppt`/`.pps`/`.pot`: persist directory, record stream with depth/record
  limits, master/slide style text, notes, tables, pictures (`Pictures`
  stream), recovery path.
- `src/formats/sheet/xls.blood` — OLE/BIFF `.xls` (BIFF5–BIFF8, SST/CONTINUE,
  RK/MULRK, FORMAT/XF, BOUNDSHEET, codepages, VML/OBJ checkboxes), sharing
  the XLSX number-format/grid engine.
- `src/formats/sheet/xlsb.blood` — binary SpreadsheetML `.xlsb` (7-bit
  record framing, workbook/styles/sharedStrings/worksheets, VML checkboxes).
- `src/formats/rtf/{mod,lexer,table,tables}.blood` — RTF lexer (groups,
  control words/symbols, hex, `\bin`, `\u`), font/stylesheet/list tables,
  tables with nested collapse, fields, pictures/assets, OMML math via a
  synthetic DOM, notes, headers/footers, malformed recovery.
- Wiring: `src/formats/parse.blood` dispatches Doc, Ppt, Rtf, and the
  RTF-wearing-`.doc` fallback; `src/formats/sheet/mod.blood` dispatches OLE
  to `xls.parse` (after the `probe_ole` Encrypted check) and binary main
  parts to `xlsb.parse`. PDF seam unchanged (`pkg/pdf`).

**Verification**

- Snapshot parity (`src/phase2_{doc,ppt,xls,rtf}_tests.blood`): DOC 4/4,
  PPT 3/3, XLS 1/1, XLSB 1/1, RTF 6/6, malformed DOC/PPT/RTF 3/3 match the
  reference insta snapshots byte-for-byte; `deepnest--errors.ppt` returns
  `ResourceLimit`; DOC and RTF inline picture assets are retained.
- Differential harness (`src/differential_tests.blood`, gated
  `ANYDOC_DIFF=1`): 67 cases pass against the Rust reference binary — 53
  fixtures across CSV/EPUB/DOCX/ODT/ODS/ODP/PPTX/XLSX/DOC/PPT/XLS/XLSB/RTF,
  10 malformed fixtures (DOCX/ODT/DOC/PPT/RTF), `abuse/deepnest--errors.ppt`
  (including stderr), 2 PDF OCR error cases, and `pdf/text.pdf`
  success/non-empty.
- `pkg/verify` models (all with conformance SUTs over real code, broken
  SUTs, planted mutants caught by `verify.breaks`, and honest survives):
  - `cfb_model` (12 tests): bounded CFB open validation + FAT chain walk
    over the real `CompoundFile.open` + `read_ole_stream`; 6 planted mutants
    (`ignore-duplicate`, `ignore-invalid`, `ignore-range`, `ignore-cycle`,
    `ignore-short`, `ignore-invalid-next`); 3 broken SUTs caught as
    `ConformDrift`; 200-trial property test over random FAT shapes.
  - `ppt_record_model` (10 tests): bounded PPT record-stream walk over the
    real `ppt.walk_bounded`; 5 planted mutants; 3 broken SUTs caught.
  - `biff_model` (10 tests): bounded BIFF record walk (headers, bounds,
    CONTINUE, BOF/EOF nesting, budget, truncation) over the real
    `xls.biff_walk_step`; 5 planted mutants; 3 broken SUTs caught.
  - `rtf_lexer_model` (10 tests): bounded RTF lexer/group/destination state
    machine over the real `rtf.lexer.Lexer`; 5 planted mutants; 3 broken
    SUTs caught.
- Property tests: piece-table/FKP/sprm decoding, PPT record headers and
  style runs, RK decoding, BIFF/XLSB record parsing, RTF tokenization,
  hex/unicode escapes, codepage decoding, table edge assembly, list
  patterns, plus the existing Phase 0/1 property tests.

**Gates (final tree)**

- `blood check` — `ok: check`.
- `blood test` — 474 picked, 474 passed, 0 failed, 0 refused.
- `blood lint src cli/src` — exit 0, 0 warnings/errors (advice only).
- `blood build` — ok, `./anydoc` built.
- `ANYDOC_DIFF=1 ANYDOC_REF_BIN=/tmp/anydoc-ref/target/debug/examples/convert
  blood test src/differential_tests.blood` — 1 picked, 1 passed (67 cases).

**Documented gaps**

- PDF still uses the `pkg/pdf` seam (raw text extraction, `NeedsOcr`
  detection); switching to the Blood pdf-inspector port is a follow-up.
- The CFB reader implements the `cfb` crate's permissive mode (read-only);
  strict-mode-only validation is not implemented.
- `xls.workbook_stream` picks the first root child named `Workbook`/`Book`
  case-insensitively; a malformed CFB holding a storage of that name
  alongside a valid stream under the other name would differ from the
  reference.
- Code-page decoding uses generated WHATWG tables matching `encoding_rs`
  0.8.35 for the code pages DOC, RTF, and XLS select.
- CLI `--assets` remains accepted-but-ignored (minimal test CLI).

## PR

No PR — pushed directly to `bangedorrunt/bloodyanydoc` `main` with explicit
refspec `git push origin HEAD:refs/heads/main`. Code commit before this
report: `2762fb8` (plus this report commit). Subagent branches merged:
`phase2-doc` (`f84b23c`), `phase2-ppt` (`dee9554`), `phase2-xls` (`8b0c879`),
`phase2-rtf` (`4dd367c`).

## Needs

None. Phase 2 is complete and all gates are green. Next: switch the PDF seam
to the Blood pdf-inspector port when CHIE-31 lands.

## Cost

$0.00 (no-charge route). One owner thread plus four device subagents
(doc/ppt/xls/rtf), no external spend.

## Lesson

- The CFB verify model paid for itself immediately: conformance over the
  real reader exposed a real zero-length-stream bug (`read_ole_stream` walked
  the chain even when `stream_len == 0`, where `cfb` reads nothing), and the
  model's synthetic v4 CFB builder also caught the v4 header-padding offset
  (sector 0 starts at 4096, not 512).
- The XLS subagent left BIFF5/7 double-byte East Asian code pages partial
  because it did not see the DOC subagent's generated WHATWG tables; moving
  those tables to `shared/encoding` closed the gap for DOC, RTF, and XLS at
  once.
- Parallel format subagents on device worktrees worked well again: each
  ported one family with its own snapshots/property tests/model and pushed a
  branch; the owner resolved the `parse.blood`/`sheet_tests.blood` conflicts,
  wired the RTF-in-`.doc` fallback, shared the encoding tables, and ran the
  full gates and differential.
