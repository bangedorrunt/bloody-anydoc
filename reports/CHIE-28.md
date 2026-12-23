# CHIE-28 — bloodyanydoc Phase 0: scaffold + core model/render/package + CSV/EPUB/PDF

## Outcome

Created `bangedorrunt/bloodyanydoc` (public, `main`) and landed Phase 0 of the
pure-Blood port of `firecrawl/anydoc` v0.2.5 (MIT, pinned at
`6feb6c2aedd69b97fa8af112ffeb187dcf79986e`). The user directive was applied
throughout: **core Rust library only** — format detection,
`to_markdown`/`to_markdown_bytes`/`to_document`, `ConvertError`, the document
model, the Markdown renderer, the package layer, and the format parsers. No
Node.js/Python/WASM bindings, no hosted OCR/network options, and only a
minimal CLI entry for build + differential tests.

**What shipped (Phase 0 commit `8463ea639b58c8cb14ea8ea25553c5049a1314c4`, followed by a
docs/CLI commit adding the root MIT LICENSE with firecrawl/anydoc attribution,
CLI `--version`/`--help`, and this report at `reports/CHIE-28.md`):**

- **Scaffold**: workspace root `anydoc` library (`src/`) + `cli/` package
  (`anydoc.main`), `package.blood`/`package.lock` with built-in Blood deps
  `zip`, `pdf`, `csv`, `verify`; `blood-lint.json` allowing `unwired_export`
  for verify-model exports; CI workflow; `.gitignore`; README.
- **Reference vendored**: `reference/anydoc/` at the pinned commit (src,
  tests, fixtures, snapshots, Cargo files, README, LICENSE, examples,
  scripts; `PINNED_COMMIT` recorded). Node/Python/WASM/bench/fuzz omitted.
- **Core library** (`src/lib.blood`, `src/error.blood`, `src/model.blood`):
  `Format` (`from_bytes`/`from_extension`/`from_path`), public API,
  `ConvertError` with reference-identical `message()` and `code()`, full
  document model (`Document`, `Block`, `Inline`, `Style`, `LinkTarget`,
  `ImageSource`, `List`/`ListItem`/`MarkerKind`, `Table`/`Cell`/`CellSlot`/
  `TableKind`, `Note`/`NoteKind`, `Asset`/`AssetId`) and `GridBuilder`
  enforcing the exactly-once span invariant + expansion budget.
- **Markdown renderer** (`src/render/{escape,anchors,inline,table,markdown,ctx}.blood`):
  full port of the reference serializer — context-sensitive escaping,
  delimiter pairing across run seams, GFM slugs/unique anchors, links/images/
  notes/checkboxes/math, lists (including literal Roman/alpha markers and
  composite labels), tables (covered cells, layout unwrapping, cell
  flattening), code blocks/spans, block quotes, footnotes.
- **Package layer** (`src/package/{limits,path,xml,archive,relationships}.blood`):
  fixed limits, OPC/EPUB URI resolution with percent-decoding/traversal
  rejection, namespace-aware lenient XML DOM (UTF-8/UTF-16 BOM/windows-1252,
  entities, CDATA, comments, recovery, depth/node caps, OOXML Strict
  normalization, `mc:Choice/@Requires` lexical resolution), ZIP `Package`
  with part cache + per-entry/total decompression budgets + `probe_ole`,
  typed OPC relationships.
- **Shared** (`src/shared/{text,uri,delta,assets,header,html,math/tex,math/mathml}.blood`):
  text cleaning, URI classification, tri-state style deltas, asset sink with
  retained-bytes cap, header-row detection, (X)HTML → blocks with minimal CSS
  cascade, MathML → LaTeX and the full Unicode/LaTeX symbol tables.
- **Formats** (`src/formats/{detect,csv,epub,pdf,parse}.blood`):
  content-based detection (PDF/RTF/OLE stream names/ZIP mimetype/OPC content
  types/root elements/manifest/container/conventional paths), CSV/TSV/
  semicolon/pipe parser with BOM/UTF-8/windows-1252 decoding and delimiter
  sniffing, EPUB spine parser with chapter-scoped anchors/CSS/assets,
  PDF seam over built-in `pkg/pdf` (raw text extraction, `NeedsOcr` page
  reporting, `/Encrypt` detection).
- **Minimal CLI** (`cli/src/main.blood`): mirrors `examples/convert.rs`
  (`<file>`, `-f/--format`, `-o/--output`, `--assets` accepted/ignored);
  errors print `error: <message>` and exit 1.
- **Tests (176 total, all green)**:
  - Fixture snapshots for every CSV/EPUB/PDF fixture against the reference
    insta snapshots / expected `NeedsOcr` errors.
  - Detection tests over all 14 fixture directories plus synthetic ZIP/OPC/
    OLE cases.
  - Ported unit suites: error, model/`GridBuilder`, package path/XML/archive/
    relationships, shared text/URI/delta/assets/header/MathML/HTML, anchors,
    and 59 renderer tests.
  - Property tests: `gfm_slug`, `sanitize_id`, `clean_text`,
    `backtick_fence`, CSV delimiter sniffing, header detection, `escape_text`.
  - `pkg/verify` grid model (`src/verify/grid_model.blood` +
    `grid_model_tests.blood`): bounded 3×3 `GridBuilder` state machine;
    exhaustive exploration `Proved`; conformance over the real `GridBuilder`
    `Proved`; five planted model bugs caught by `verify.breaks`
    (`skip-pending`, `ignore-budget`, `no-trim`, `no-clamp`,
    `no-materialize`); honest proof `Survived`; three broken conformance SUTs
    caught as `ConformDrift`; 200-trial property test over random builder
    sequences.
- **Differential harness** (`src/differential_tests.blood`, gated
  `ANYDOC_DIFF=1` + `ANYDOC_REF_BIN`): CSV and EPUB fixtures are
  byte-identical to the Rust reference binary (stdout + exit code); PDF
  `handmade-mixed.pdf`/`handmade-scanned.pdf` error text matches exactly;
  `text.pdf` is checked for success/non-empty only (documented gap).

**Gates (verified on the final tree):**
- `blood check` — ok.
- `blood test` — 176 picked, 176 passed, 0 failed, 0 refused.
- `blood lint src cli/src` — exit 0, 0 warnings (advice only).
- `blood build` — ok; `./anydoc` converts CSV/EPUB fixtures byte-identically.
- `ANYDOC_DIFF=1 ANYDOC_REF_BIN=../anydoc-ref/target/debug/examples/convert
  blood test src/differential_tests.blood` — passed.

**Documented gaps/divergences (in README):**
- PDF uses built-in `pkg/pdf` (raw content-stream text, no Markdown structure
  or ToUnicode/custom-font decoding) instead of `pdf-inspector`; the
  `src/formats/pdf.blood` seam is ready to switch to the Blood pdf-inspector
  port (CHIE-29) when it lands.
- DOCX, ODT/ODS/ODP, PPTX, XLSX/XLS/XLSB, DOC, PPT, RTF parsers and OMML math
  are detected but return `Unsupported("… parser is not ported yet")` until
  Phases 1–2.
- XML declared encodings other than UTF-8/UTF-16 BOM/windows-1252 fall back
  to lossy UTF-8; OLE detection is a minimal CFB directory scan; reference
  `log` calls are omitted; `pkg/zip` adds a 1 GiB archive byte cap;
  `to_markdown_bytes`/`to_document` take `Option<Format>`; CLI is minimal.

## PR

No PR — pushed directly to `bangedorrunt/bloodyanydoc` `main` with explicit
refspec `git push -u origin HEAD:refs/heads/main`; Phase 0 commit
`8463ea639b58c8cb14ea8ea25553c5049a1314c4`, plus the follow-up docs/CLI commit
(LICENSE, `--version`/`--help`, `reports/CHIE-28.md`).

## Needs

None. Phase 0 is complete and all gates are green. Next phases (not started
here): Phase 1 modern DOCX/ODF/PPTX/XLSX/ODS/ODP + OMML math; Phase 2 legacy
DOC/PPT/XLS/XLSB/RTF; Phase 3 CLI + parity audit + hardening; switch
`formats/pdf` to the Blood pdf-inspector port when CHIE-29 lands.

## Cost

$0.00 (no-charge route), single thread, no subagents.

## Lesson

The `GridBuilder` verify model caught two real subtleties while being built:
`skip_pending` must consume *all* pending covered positions at the cursor
(not just one), and `finish` charges the expansion budget from the original
span area before clamping, trims trailing rows whose origins are empty
(covered markers count as empty when `keep_covered_tail` is off), then clamps
spans and materializes pending positions. Modeling the real `GridBuilder`
against the model also required matching its exact empty-origin encoding and
placed/covered counts; exhaustive conformance over the real code is what
surfaced those mismatches. The OLE magic constant is `D0 CF 11 E0 A1 B1 1A
E1` (the fourth byte is `0xE0`, not `0xE1`). Blood string interpolation treats
`$$` as a literal `$`, so math delimiters must be built with `"$$$$"` or
separate pushes.
