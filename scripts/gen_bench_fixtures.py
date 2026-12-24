#!/usr/bin/env python3
"""Generate deterministic large fixtures for the anydoc benchmark suite.

The corpus under reference/anydoc/tests/fixtures is small (largest file 464 KB),
so process startup dominates. These synthetic fixtures exercise the parsers on
larger inputs while staying small enough for a tight disk budget.
"""

import os
import sys
import zipfile


def _write_zip(path, entries, stored_first=None):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        if stored_first is not None:
            name, data = stored_first
            info = zipfile.ZipInfo(name)
            info.compress_type = zipfile.ZIP_STORED
            zf.writestr(info, data)
        for name, data in entries:
            zf.writestr(name, data)


def gen_csv(path, rows=20000):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("id,name,email,amount,note,date,active,city\n")
        for i in range(rows):
            f.write(
                f'{i},"User {i}, Jr.",user{i}@example.com,{i * 3.25:.2f},'
                f'"note with ""quotes"" and, commas {i}",2026-01-{(i % 28) + 1:02d},'
                f'{"true" if i % 2 == 0 else "false"},City {i % 97}\n'
            )


def gen_rtf(path, paras=4000):
    with open(path, "w", encoding="utf-8") as f:
        f.write("{\\rtf1\\ansi\\deff0{\\fonttbl{\\f0 Helvetica;}}\n")
        for i in range(paras):
            if i % 10 == 0:
                f.write(f"\\pard\\b Heading {i}\\b0\\par\n")
            else:
                f.write(
                    f"\\pard Paragraph {i} with \\i italic\\i0  and \\b bold\\b0  text, "
                    f"numbers {i * 7}, and unicode \\u233? test.\\par\n"
                )
        f.write("}\n")


DOCX_CT = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""

DOCX_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""


def gen_docx(path, paras=3000, table_rows=100):
    body = []
    for i in range(paras):
        if i % 50 == 0:
            body.append(
                f'<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>'
                f'<w:r><w:t>Heading {i}</w:t></w:r></w:p>'
            )
        else:
            body.append(
                f'<w:p><w:r><w:t xml:space="preserve">Paragraph {i} with </w:t></w:r>'
                f'<w:r><w:rPr><w:b/></w:rPr><w:t>bold</w:t></w:r>'
                f'<w:r><w:t xml:space="preserve"> and </w:t></w:r>'
                f'<w:r><w:rPr><w:i/></w:rPr><w:t>italic</w:t></w:r>'
                f'<w:r><w:t xml:space="preserve"> text {i * 3}.</w:t></w:r></w:p>'
            )
    rows = []
    for r in range(table_rows):
        cells = "".join(
            f"<w:tc><w:p><w:r><w:t>R{r}C{c}</w:t></w:r></w:p></w:tc>" for c in range(5)
        )
        rows.append(f"<w:tr>{cells}</w:tr>")
    body.append(
        "<w:tbl><w:tblPr><w:tblW w:w=\"0\" w:type=\"auto\"/></w:tblPr>"
        + "".join(rows)
        + "</w:tbl>"
    )
    doc = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>" + "".join(body) + "<w:sectPr/></w:body></w:document>"
    )
    _write_zip(
        path,
        [
            ("[Content_Types].xml", DOCX_CT),
            ("_rels/.rels", DOCX_RELS),
            ("word/document.xml", doc),
        ],
    )


XLSX_CT = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""

XLSX_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

XLSX_WB = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets><sheet name="Data" sheetId="1" r:id="rId1"/></sheets>
</workbook>"""

XLSX_WB_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
</Relationships>"""


def gen_xlsx(path, rows=5000, cols=8):
    out = []
    for r in range(rows):
        cells = []
        for c in range(cols):
            ref = f"{chr(65 + c)}{r + 1}"
            if c == 0:
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t>Row {r}</t></is></c>')
            elif c == 1:
                cells.append(f'<c r="{ref}"><v>{r * 1.5}</v></c>')
            elif c == 2:
                cells.append(f'<c r="{ref}"><v>{r * 7}</v></c>')
            else:
                cells.append(
                    f'<c r="{ref}" t="inlineStr"><is><t>Cell {r},{c} text</t></is></c>'
                )
        out.append(f'<row r="{r + 1}">' + "".join(cells) + "</row>")
    sheet = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        "<sheetData>" + "".join(out) + "</sheetData></worksheet>"
    )
    _write_zip(
        path,
        [
            ("[Content_Types].xml", XLSX_CT),
            ("_rels/.rels", XLSX_RELS),
            ("xl/workbook.xml", XLSX_WB),
            ("xl/_rels/workbook.xml.rels", XLSX_WB_RELS),
            ("xl/worksheets/sheet1.xml", sheet),
        ],
    )


PPTX_CT = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
{slides}
</Types>"""

PPTX_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>"""


def gen_pptx(path, slides=100):
    ct_slides = "\n".join(
        f'<Override PartName="/ppt/slides/slide{i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        for i in range(slides)
    )
    pres = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        "<p:sldIdLst>"
        + "".join(
            f'<p:sldId id="{256 + i}" r:id="rId{i + 1}"/>' for i in range(slides)
        )
        + "</p:sldIdLst><p:sldSz cx=\"9144000\" cy=\"6858000\"/></p:presentation>"
    )
    pres_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(
            f'<Relationship Id="rId{i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i + 1}.xml"/>'
            for i in range(slides)
        )
        + "</Relationships>"
    )
    entries = [
        ("[Content_Types].xml", PPTX_CT.format(slides=ct_slides)),
        ("_rels/.rels", PPTX_RELS),
        ("ppt/presentation.xml", pres),
        ("ppt/_rels/presentation.xml.rels", pres_rels),
    ]
    for i in range(slides):
        slide = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            "<p:cSld><p:spTree>"
            '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            '<p:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="9144000" cy="1000000"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:t>Slide {i + 1} Title</a:t></a:r></a:p></p:txBody></p:sp>'
            '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Body"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            '<p:spPr><a:xfrm><a:off x="0" y="1000000"/><a:ext cx="9144000" cy="5000000"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:t>Body text for slide {i + 1} with details.</a:t></a:r></a:p>'
            f'<a:p><a:r><a:t>Second bullet {i + 1}.</a:t></a:r></a:p></p:txBody></p:sp>'
            "</p:spTree></p:cSld></p:sld>"
        )
        entries.append((f"ppt/slides/slide{i + 1}.xml", slide))
    _write_zip(path, entries)


ODF_MANIFEST = """<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2">
<manifest:file-entry manifest:full-path="/" manifest:media-type="{mime}"/>
<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>
</manifest:manifest>"""


def _gen_odf(path, mime, content):
    _write_zip(
        path,
        [
            ("META-INF/manifest.xml", ODF_MANIFEST.format(mime=mime)),
            ("content.xml", content),
        ],
        stored_first=("mimetype", mime),
    )


def gen_odt(path, paras=3000):
    body = []
    for i in range(paras):
        if i % 50 == 0:
            body.append(f'<text:h text:outline-level="1">Heading {i}</text:h>')
        else:
            body.append(
                f'<text:p text:style-name="Standard">Paragraph {i} with '
                f'<text:span text:style-name="Emphasis">emphasis</text:span> and '
                f'<text:span text:style-name="Strong">strong</text:span> text {i * 3}.</text:p>'
            )
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
        'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
        'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" office:version="1.2">'
        "<office:automatic-styles>"
        '<style:style style:name="Standard" style:family="paragraph"/>'
        '<style:style style:name="Emphasis" style:family="text"><style:text-properties fo:font-style="italic"/></style:style>'
        '<style:style style:name="Strong" style:family="text"><style:text-properties fo:font-weight="bold"/></style:style>'
        "</office:automatic-styles>"
        "<office:body><office:text>" + "".join(body) + "</office:text></office:body></office:document-content>"
    )
    _gen_odf(path, "application/vnd.oasis.opendocument.text", content)


def gen_odp(path, slides=150):
    pages = []
    for i in range(slides):
        pages.append(
            '<draw:page draw:name="page'
            + str(i + 1)
            + '">'
            '<draw:frame presentation:class="title" svg:x="0cm" svg:y="0cm" svg:width="20cm" svg:height="2cm">'
            f'<draw:text-box><text:p>Slide {i + 1} Title</text:p></draw:text-box></draw:frame>'
            '<draw:frame presentation:class="outline" svg:x="0cm" svg:y="2cm" svg:width="20cm" svg:height="10cm">'
            f'<draw:text-box><text:p>Body text for slide {i + 1} with details.</text:p>'
            f'<text:p>Second bullet {i + 1}.</text:p></draw:text-box></draw:frame>'
            "</draw:page>"
        )
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
        'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" '
        'xmlns:presentation="urn:oasis:names:tc:opendocument:xmlns:presentation:1.0" '
        'xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" office:version="1.2">'
        "<office:body><office:presentation>" + "".join(pages) + "</office:presentation></office:body></office:document-content>"
    )
    _gen_odf(path, "application/vnd.oasis.opendocument.presentation", content)


def gen_ods(path, rows=3000, cols=6):
    row_xml = []
    for r in range(rows):
        cells = []
        for c in range(cols):
            if c == 0:
                cells.append(
                    f'<table:table-cell office:value-type="string"><text:p>Row {r}</text:p></table:table-cell>'
                )
            elif c == 1:
                cells.append(
                    f'<table:table-cell office:value-type="float" office:value="{r * 1.5}"><text:p>{r * 1.5}</text:p></table:table-cell>'
                )
            else:
                cells.append(
                    f'<table:table-cell office:value-type="string"><text:p>Cell {r},{c}</text:p></table:table-cell>'
                )
        row_xml.append("<table:table-row>" + "".join(cells) + "</table:table-row>")
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
        'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" office:version="1.2">'
        "<office:body><office:spreadsheet>"
        '<table:table table:name="Data">' + "".join(row_xml) + "</table:table>"
        "</office:spreadsheet></office:body></office:document-content>"
    )
    _gen_odf(path, "application/vnd.oasis.opendocument.spreadsheet", content)


def gen_epub(path, chapters=50):
    items = []
    spine = []
    entries = []
    for i in range(chapters):
        name = f"ch{i + 1}.xhtml"
        items.append(
            f'<item id="ch{i + 1}" href="{name}" media-type="application/xhtml+xml"/>'
        )
        spine.append(f'<itemref idref="ch{i + 1}"/>')
        paras = "".join(
            f"<p>Chapter {i + 1} paragraph {j} with some text content.</p>"
            for j in range(40)
        )
        entries.append(
            (
                f"OEBPS/{name}",
                f'<?xml version="1.0" encoding="UTF-8"?>'
                f'<html xmlns="http://www.w3.org/1999/xhtml"><head><title>Chapter {i + 1}</title></head>'
                f"<body><h1>Chapter {i + 1}</h1>{paras}</body></html>",
            )
        )
    opf = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id">'
        '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Large Book</dc:title>'
        '<dc:identifier id="id">urn:uuid:bench</dc:identifier><dc:language>en</dc:language></metadata>'
        "<manifest>" + "".join(items) + "</manifest>"
        "<spine>" + "".join(spine) + "</spine></package>"
    )
    container = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
        '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>'
        "</container>"
    )
    _write_zip(
        path,
        [("META-INF/container.xml", container), ("OEBPS/content.opf", opf)] + entries,
        stored_first=("mimetype", "application/epub+zip"),
    )


def gen_pdf(path, pages=100):
    """Minimal multi-page PDF with Helvetica text."""
    objs = []
    # 1: Catalog, 2: Pages, 3: Font, then per page: page obj + content obj.
    page_ids = []
    content_ids = []
    next_id = 4
    for i in range(pages):
        page_ids.append(next_id)
        content_ids.append(next_id + 1)
        next_id += 2
    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objs.append((1, "<< /Type /Catalog /Pages 2 0 R >>"))
    objs.append((2, f"<< /Type /Pages /Kids [{kids}] /Count {pages} >>"))
    objs.append(
        (3, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    )
    for i in range(pages):
        lines = [
            f"BT /F1 14 Tf 72 720 Td (Page {i + 1} heading) Tj ET",
            f"BT /F1 11 Tf 72 690 Td (This is page {i + 1} of the benchmark PDF with some text.) Tj ET",
            f"BT /F1 11 Tf 72 670 Td (Second line on page {i + 1} for extraction.) Tj ET",
        ]
        stream = "\n".join(lines).encode("latin-1")
        objs.append(
            (
                page_ids[i],
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                f"/Resources << /Font << /F1 3 0 R >> >> /Contents {content_ids[i]} 0 R >>",
            )
        )
        objs.append(
            (
                content_ids[i],
                f"<< /Length {len(stream)} >>\nstream\n" + stream.decode("latin-1") + "\nendstream",
            )
        )
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = {}
    for oid, body in objs:
        offsets[oid] = len(out)
        out += f"{oid} 0 obj\n{body}\nendobj\n".encode("latin-1")
    xref_pos = len(out)
    max_id = max(offsets) + 1
    out += f"xref\n0 {max_id}\n".encode("latin-1")
    out += b"0000000000 65535 f \n"
    for oid in range(1, max_id):
        if oid in offsets:
            out += f"{offsets[oid]:010d} 00000 n \n".encode("latin-1")
        else:
            out += b"0000000000 65535 f \n"
    out += (
        f"trailer\n<< /Size {max_id} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n"
    ).encode("latin-1")
    with open(path, "wb") as f:
        f.write(out)


def generate_all(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    specs = [
        ("large.csv", gen_csv),
        ("large.rtf", gen_rtf),
        ("large.docx", gen_docx),
        ("large.xlsx", gen_xlsx),
        ("large.pptx", gen_pptx),
        ("large.odt", gen_odt),
        ("large.odp", gen_odp),
        ("large.ods", gen_ods),
        ("large.epub", gen_epub),
        ("large.pdf", gen_pdf),
    ]
    paths = []
    for name, fn in specs:
        p = os.path.join(out_dir, name)
        fn(p)
        paths.append(p)
    return paths


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "/tmp/anydoc-bench-fixtures"
    for p in generate_all(target):
        print(p, os.path.getsize(p))
