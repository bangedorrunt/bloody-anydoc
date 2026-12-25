#!/usr/bin/env python3
"""Generate extra differential fixtures for formats the reference corpus
covers thinly (CSV/RTF/DOCX/ODT/ODS/ODP/XLSX/EPUB/PPTX variants).

Usage: scripts/gen_diff_fixtures.py [out_dir]
Defaults to tests/fixtures/extra. Deterministic: same bytes every run.
"""
import os
import struct
import sys
import zipfile
import zlib

OUT = sys.argv[1] if len(sys.argv) > 1 else "tests/fixtures/extra"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
SML = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PKG_RELS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
OFFICE = "urn:oasis:names:tc:opendocument:xmlns:office:1.0"
TEXT = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"
TABLE = "urn:oasis:names:tc:opendocument:xmlns:table:1.0"
DRAW = "urn:oasis:names:tc:opendocument:xmlns:drawing:1.0"
PRES = "urn:oasis:names:tc:opendocument:xmlns:presentation:1.0"
STYLE = "urn:oasis:names:tc:opendocument:xmlns:style:1.0"
FO = "urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0"
XLINK = "http://www.w3.org/1999/xlink"
MANIFEST = "urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"
EPUB_NS = "http://www.idpf.org/2007/opf"
XHTML = "http://www.w3.org/1999/xhtml"


def write(name, data):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, str):
        data = data.encode("utf-8")
    with open(path, "wb") as f:
        f.write(data)


def zip_bytes(parts, stored=()):
    import io
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts:
            if isinstance(data, str):
                data = data.encode("utf-8")
            zi = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            if name in stored:
                zi.compress_type = zipfile.ZIP_STORED
            else:
                zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)
    return buf.getvalue()


def content_types(overrides):
    defaults = (
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
    )
    ov = "".join(
        f'<Override PartName="{p}" ContentType="{c}"/>' for p, c in overrides
    )
    return f'<?xml version="1.0" encoding="UTF-8"?><Types xmlns="{CT}">{defaults}{ov}</Types>'


def rels(items):
    body = "".join(
        f'<Relationship Id="{i}" Type="{t}" Target="{tg}"/>' for i, t, tg in items
    )
    return f'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="{PKG_RELS}">{body}</Relationships>'


def docx(parts, main="word/document.xml", extra_rels=(), styles=None, numbering=None, footnotes=None):
    all_parts = [
        ("[Content_Types].xml", content_types([
            ("/word/document.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"),
            ("/word/styles.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"),
            ("/word/numbering.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"),
            ("/word/footnotes.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"),
        ])),
        ("_rels/.rels", rels([("rId1", f"{R}/officeDocument", main)])),
        (main, parts),
    ]
    if styles is not None:
        all_parts.append(("word/styles.xml", styles))
    if numbering is not None:
        all_parts.append(("word/numbering.xml", numbering))
    if footnotes is not None:
        all_parts.append(("word/footnotes.xml", footnotes))
    if extra_rels:
        all_parts.append(("word/_rels/document.xml.rels", rels(extra_rels)))
    return zip_bytes(all_parts)


def wdoc(body):
    return (
        f'<?xml version="1.0" encoding="UTF-8"?>'
        f'<w:document xmlns:w="{W}" xmlns:r="{R}"><w:body>{body}</w:body></w:document>'
    )


def para(text, style=None, runs=None):
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    if runs is None:
        runs = f'<w:r><w:t xml:space="preserve">{text}</w:t></w:r>'
    return f"<w:p>{ppr}{runs}</w:p>"


def table(rows):
    grid = "".join(f'<w:gridCol w:w="{2000}"/>' for _ in rows[0])
    trs = ""
    for row in rows:
        tcs = "".join(
            f"<w:tc><w:tcPr><w:tcW w:w=\"2000\" w:type=\"dxa\"/></w:tcPr>{para(c)}</w:tc>"
            for c in row
        )
        trs += f"<w:tr>{tcs}</w:tr>"
    return f"<w:tbl><w:tblPr><w:tblW w:w=\"0\" w:type=\"auto\"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{trs}</w:tbl>"


def numbering_xml():
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><w:numbering xmlns:w="{W}">'
        '<w:abstractNum w:abstractNumId="0"><w:lvl w:ilvl="0"><w:start w:val="1"/>'
        '<w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/></w:lvl>'
        '<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="decimal"/>'
        '<w:lvlText w:val="%2."/><w:lvlJc w:val="left"/></w:lvl></w:abstractNum>'
        '<w:abstractNum w:abstractNumId="1"><w:lvl w:ilvl="0"><w:start w:val="1"/>'
        '<w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/></w:lvl></w:abstractNum>'
        '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
        '<w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num></w:numbering>'
    )


def list_para(text, num_id, ilvl=0):
    return (
        f'<w:p><w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="{ilvl}"/>'
        f'<w:numId w:val="{num_id}"/></w:numPr></w:pPr><w:r><w:t>{text}</w:t></w:r></w:p>'
    )


def styles_xml():
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><w:styles xmlns:w="{W}">'
        '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/>'
        '<w:basedOn w:val="Normal"/><w:pPr><w:outlineLvl w:val="0"/></w:pPr>'
        '<w:rPr><w:b/><w:sz w:val="32"/></w:rPr></w:style>'
        '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/>'
        '<w:basedOn w:val="Normal"/><w:pPr><w:outlineLvl w:val="1"/></w:pPr></w:style>'
        '<w:style w:type="character" w:styleId="Strong"><w:name w:val="Strong"/><w:rPr><w:b/></w:rPr></w:style>'
        '</w:styles>'
    )


def odf(mimetype, content, styles=None, manifest=None):
    parts = [("mimetype", mimetype), ("content.xml", content)]
    if styles is not None:
        parts.append(("styles.xml", styles))
    if manifest is not None:
        parts.append(("META-INF/manifest.xml", manifest))
    return zip_bytes(parts, stored=("mimetype",))


def odt(content_body, styles=None):
    content = (
        f'<?xml version="1.0" encoding="UTF-8"?>'
        f'<office:document-content xmlns:office="{OFFICE}" xmlns:text="{TEXT}" '
        f'xmlns:table="{TABLE}" xmlns:style="{STYLE}" xmlns:fo="{FO}" '
        f'xmlns:xlink="{XLINK}"><office:body><office:text>{content_body}</office:text></office:body></office:document-content>'
    )
    return odf("application/vnd.oasis.opendocument.text", content, styles)


def ods(sheets, styles=None):
    content = (
        f'<?xml version="1.0" encoding="UTF-8"?>'
        f'<office:document-content xmlns:office="{OFFICE}" xmlns:table="{TABLE}" '
        f'xmlns:text="{TEXT}" xmlns:style="{STYLE}" xmlns:fo="{FO}">'
        f'<office:body><office:spreadsheet>{sheets}</office:spreadsheet></office:body></office:document-content>'
    )
    return odf("application/vnd.oasis.opendocument.spreadsheet", content, styles)


def odp(pages):
    content = (
        f'<?xml version="1.0" encoding="UTF-8"?>'
        f'<office:document-content xmlns:office="{OFFICE}" xmlns:draw="{DRAW}" '
        f'xmlns:presentation="{PRES}" xmlns:text="{TEXT}" xmlns:style="{STYLE}" '
        f'xmlns:fo="{FO}" xmlns:xlink="{XLINK}"><office:body><office:presentation>{pages}</office:presentation></office:body></office:document-content>'
    )
    return odf("application/vnd.oasis.opendocument.presentation", content)


def xlsx(sheets, styles=None, shared=None):
    sheet_entries = []
    rel_entries = []
    for i, (name, xml) in enumerate(sheets):
        sheet_entries.append(f'<sheet name="{name}" sheetId="{i+1}" r:id="rId{i+1}"/>')
        rel_entries.append((f"rId{i+1}", f"{R}/worksheet", f"worksheets/sheet{i+1}.xml"))
    workbook = (
        f'<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="{SML}" xmlns:r="{R}">'
        f'<sheets>{"".join(sheet_entries)}</sheets></workbook>'
    )
    parts = [
        ("[Content_Types].xml", content_types([
            ("/xl/workbook.xml", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"),
            ("/xl/styles.xml", "application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"),
            ("/xl/sharedStrings.xml", "application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"),
        ])),
        ("_rels/.rels", rels([("rId1", f"{R}/officeDocument", "xl/workbook.xml")])),
        ("xl/workbook.xml", workbook),
    ]
    if styles is not None:
        rel_entries.append(("rId90", f"{R}/styles", "styles.xml"))
        parts.append(("xl/styles.xml", styles))
    if shared is not None:
        rel_entries.append(("rId91", f"{R}/sharedStrings", "sharedStrings.xml"))
        parts.append(("xl/sharedStrings.xml", shared))
    parts.append(("xl/_rels/workbook.xml.rels", rels(rel_entries)))
    for i, (_, xml) in enumerate(sheets):
        parts.append((f"xl/worksheets/sheet{i+1}.xml", xml))
    return zip_bytes(parts)


def sheet_xml(rows):
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="{SML}">'
        f'<sheetData>{"".join(rows)}</sheetData></worksheet>'
    )


def pptx(slides, notes=None):
    parts = [
        ("[Content_Types].xml", content_types([
            ("/ppt/presentation.xml", "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"),
            ("/ppt/slides/slide1.xml", "application/vnd.openxmlformats-officedocument.presentationml.slide+xml"),
            ("/ppt/slides/slide2.xml", "application/vnd.openxmlformats-officedocument.presentationml.slide+xml"),
            ("/ppt/notesSlides/notesSlide1.xml", "application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"),
        ])),
        ("_rels/.rels", rels([("rId1", f"{R}/officeDocument", "ppt/presentation.xml")])),
    ]
    sld_ids = "".join(
        f'<p:sldId id="{256+i}" r:id="rId{i+1}"/>' for i in range(len(slides))
    )
    pres = (
        f'<?xml version="1.0" encoding="UTF-8"?><p:presentation xmlns:a="{A}" xmlns:p="{P}" xmlns:r="{R}">'
        f'<p:sldIdLst>{sld_ids}</p:sldIdLst></p:presentation>'
    )
    parts.append(("ppt/presentation.xml", pres))
    prels = [(f"rId{i+1}", f"{R}/slide", f"slides/slide{i+1}.xml") for i in range(len(slides))]
    if notes:
        prels.append(("rId90", f"{R}/notesMaster", "notesMasters/notesMaster1.xml"))
    parts.append(("ppt/_rels/presentation.xml.rels", rels(prels)))
    for i, body in enumerate(slides):
        slide = (
            f'<?xml version="1.0" encoding="UTF-8"?><p:sld xmlns:a="{A}" xmlns:p="{P}" xmlns:r="{R}">'
            f'<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            f'<p:grpSpPr/><p:sp><p:nvSpPr><p:cNvPr id="2" name="Title"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:t>{body}</a:t></a:r></a:p></p:txBody></p:sp>'
            f'</p:spTree></p:cSld></p:sld>'
        )
        parts.append((f"ppt/slides/slide{i+1}.xml", slide))
        if notes and i == 0:
            parts.append((
                "ppt/slides/_rels/slide1.xml.rels",
                rels([("rId1", f"{R}/notesSlide", "../notesSlides/notesSlide1.xml")]),
            ))
    if notes:
        parts.append((
            "ppt/notesSlides/notesSlide1.xml",
            f'<?xml version="1.0" encoding="UTF-8"?><p:notes xmlns:a="{A}" xmlns:p="{P}" xmlns:r="{R}">'
            f'<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            f'<p:grpSpPr/><p:sp><p:nvSpPr><p:cNvPr id="2" name="Notes"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:t>{notes}</a:t></a:r></a:p></p:txBody></p:sp>'
            f'</p:spTree></p:cSld></p:notes>',
        ))
    return zip_bytes(parts)


def epub(chapters, title="Extra Book", nav=True):
    items = "".join(
        f'<item id="c{i}" href="ch{i}.xhtml" media-type="application/xhtml+xml"/>'
        for i in range(1, len(chapters) + 1)
    )
    refs = "".join(f'<itemref idref="c{i}"/>' for i in range(1, len(chapters) + 1))
    opf = (
        f'<?xml version="1.0" encoding="UTF-8"?><package xmlns="{EPUB_NS}" version="3.0">'
        f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{title}</dc:title>'
        f'<dc:identifier id="id">urn:uuid:extra</dc:identifier><dc:language>en</dc:language></metadata>'
        f'<manifest>{items}<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/></manifest>'
        f'<spine>{refs}</spine></package>'
    )
    parts = [
        ("mimetype", "application/epub+zip"),
        ("META-INF/container.xml",
         '<?xml version="1.0" encoding="UTF-8"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
         '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'),
        ("OEBPS/content.opf", opf),
    ]
    if nav:
        parts.append((
            "OEBPS/nav.xhtml",
            f'<?xml version="1.0" encoding="UTF-8"?><html xmlns="{XHTML}" xmlns:epub="http://www.idpf.org/2007/ops">'
            f'<head><title>Nav</title></head><body><nav epub:type="toc"><ol>'
            f'<li><a href="ch1.xhtml">Chapter 1</a></li></ol></nav></body></html>',
        ))
    for i, ch in enumerate(chapters, 1):
        parts.append((
            f"OEBPS/ch{i}.xhtml",
            f'<?xml version="1.0" encoding="UTF-8"?><html xmlns="{XHTML}"><head><title>Chapter {i}</title></head>'
            f'<body>{ch}</body></html>',
        ))
    return zip_bytes(parts, stored=("mimetype",))


def main():
    os.makedirs(OUT, exist_ok=True)

    # --- CSV variants ---
    write("csv/quoted-newlines.csv", 'name,note\n"Smith, John","line1\nline2"\n"quote ""x""",plain\n')
    write("csv/tsv.csv", "a\tb\tc\n1\t2\t3\n4\t5\t6\n")
    write("csv/semicolon.csv", "a;b;c\n1;2,5;3\n4;5,5;6\n")
    write("csv/pipe.csv", "a|b|c\n1|2|3\n4|5|6\n")
    write("csv/utf8bom.csv", b"\xef\xbb\xbf" + "name,value\ncafé,1\n".encode("utf-8"))
    write("csv/utf16le.csv", b"\xff\xfe" + "a\tb\n1\t2\n".encode("utf-16-le"))
    write("csv/ragged.csv", "a,b,c\n1,2\n3,4,5,6\n7\n")
    write("csv/header-mixed.csv", "id,name,score\n1,alice,9.5\n2,bob,8\n3,carol,7.25\n")
    write("csv/header-repeated.csv", "a,b\nx,y\nx,z\n")
    write("csv/single-col.csv", "value\n1\n2\n3\n")
    write("csv/crlf.csv", "a,b\r\n1,2\r\n3,4\r\n")

    # --- RTF variants ---
    write("rtf/unicode.rtf",
          r"{\rtf1\ansi\deff0 {\fonttbl{\f0 Helvetica;}}\f0 Hello \u233? world \u8364? \'e9\par}")
    write("rtf/table.rtf",
          r"{\rtf1\ansi\deff0\trowd\cellx2000\cellx4000 A1\cell B1\cell\row\trowd\cellx2000\cellx4000 A2\cell B2\cell\row\par}")
    write("rtf/list.rtf",
          r"{\rtf1\ansi\deff0 {\*\listtable{\list\listtemplateid1{\listlevel\levelnfc23\leveltext\'01\u8226 ?;}{\listlevel\levelnfc0\leveltext\'02\'00.;}{\listname ;}\listid1}}{\*\listoverridetable{\listoverride\listid1\listoverridecount0\ls1}}\pard\ls1\ilvl0\fi-360\li720 {\listtext \u8226 ?}Item one\par\pard\ls1\ilvl0\fi-360\li720 {\listtext \u8226 ?}Item two\par}")
    write("rtf/codepage1251.rtf",
          b"{\\rtf1\\ansi\\ansicpg1251 \\'cf\\'f0\\'e8\\'e2\\'e5\\'f2\\par}")
    write("rtf/nested.rtf",
          r"{\rtf1\ansi\deff0 Normal {\b bold {\i bold-italic}} plain\par}")
    write("rtf/bin.rtf", r"{\rtf1\ansi\deff0 \bin3 abc visible\par}")
    write("rtf/malformed-braces.rtf", r"{\rtf1\ansi\deff0 unclosed {group text\par")
    write("rtf/styles.rtf",
          r"{\rtf1\ansi\deff0 {\stylesheet{\s0 Normal;}{\s1\b Heading 1;}}\pard\s1 Heading one\par\pard\s0 Body text\par}")
    write("rtf/escapes.rtf",
          r"{\rtf1\ansi\deff0 tab\tab here\line next\par \{braces\} and \\backslash\par}")

    # --- DOCX variants ---
    write("docx/table.docx", docx(wdoc(
        para("Table title", "Heading1") + table([["Name", "Score"], ["Alice", "9.5"], ["Bob", "8"]])
    ), styles=styles_xml()))
    write("docx/list.docx", docx(wdoc(
        para("List title", "Heading1")
        + list_para("First", 1, 0) + list_para("Nested", 1, 1) + list_para("Second", 1, 0)
        + list_para("One", 2, 0) + list_para("Two", 2, 0)
    ), numbering=numbering_xml(), styles=styles_xml()))
    write("docx/hyperlink.docx", docx(wdoc(
        para("", runs='<w:r><w:t xml:space="preserve">See </w:t></w:r>'
             '<w:hyperlink r:id="rId9"><w:r><w:t>Example</w:t></w:r></w:hyperlink>'
             '<w:r><w:t xml:space="preserve"> site.</w:t></w:r>')
    ), extra_rels=[("rId9", f"{R}/hyperlink", "https://example.com/a?b=1&c=2")]))
    write("docx/footnote.docx", docx(wdoc(
        para("", runs='<w:r><w:t>Body text</w:t></w:r><w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteReference w:id="1"/></w:r>')
    ), footnotes=(
        f'<?xml version="1.0" encoding="UTF-8"?><w:footnotes xmlns:w="{W}">'
        '<w:footnote w:id="1"><w:p><w:r><w:t>Footnote text.</w:t></w:r></w:p></w:footnote></w:footnotes>'
    )))
    write("docx/strict.docx", zip_bytes([
        ("[Content_Types].xml", content_types([("/word/document.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml")])),
        ("_rels/.rels", rels([("rId1", "http://purl.oclc.org/ooxml/officeDocument/relationships/officeDocument", "word/document.xml")])),
        ("word/document.xml",
         '<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://purl.oclc.org/ooxml/wordprocessingml/main">'
         '<w:body><w:p><w:r><w:t>Strict namespace text</w:t></w:r></w:p></w:body></w:document>'),
    ]))
    write("docx/math.docx", docx(wdoc(
        para("", runs='<w:r><w:t xml:space="preserve">Formula: </w:t></w:r>'
             '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">'
             '<m:f><m:num><m:r><m:t>a</m:t></m:r></m:num><m:den><m:r><m:t>b</m:t></m:r></m:den></m:f></m:oMath>')
    )))
    write("docx/unicode.docx", docx(wdoc(
        para("Unicode: café — 你好 — 😀 &amp; &lt;tag&gt;")
    )))
    write("docx/heading-levels.docx", docx(wdoc(
        para("One", "Heading1") + para("Two", "Heading2") + para("Body")
    ), styles=styles_xml()))
    write("docx/empty-body.docx", docx(wdoc("")))

    # --- ODT variants ---
    write("odt/headings.odt", odt(
        '<text:h text:outline-level="1">Title</text:h>'
        '<text:p>Paragraph with <text:span text:style-name="T1">bold</text:span> and <text:span text:style-name="T2">italic</text:span>.</text:p>'
        '<text:h text:outline-level="2">Subtitle</text:h>'
        '<text:list><text:list-item><text:p>One</text:p></text:list-item>'
        '<text:list-item><text:p>Two</text:p><text:list><text:list-item><text:p>Nested</text:p></text:list-item></text:list></text:list-item></text:list>'
    ))
    write("odt/table.odt", odt(
        '<text:p>Table</text:p><table:table table:name="T1">'
        '<table:table-row><table:table-cell office:value-type="string"><text:p>H1</text:p></table:table-cell>'
        '<table:table-cell office:value-type="string"><text:p>H2</text:p></table:table-cell></table:table-row>'
        '<table:table-row><table:table-cell office:value-type="string"><text:p>A</text:p></table:table-cell>'
        '<table:table-cell office:value-type="string"><text:p>B</text:p></table:table-cell></table:table-row>'
        '</table:table>'
    ))
    write("odt/footnote.odt", odt(
        '<text:p>Body<text:note text:note-class="footnote" text:id="ftn1"><text:note-citation>1</text:note-citation>'
        '<text:note-body><text:p>Note text.</text:p></text:note-body></text:note></text:p>'
    ))

    # --- ODS variants ---
    write("ods/repeated.ods", ods(
        '<table:table table:name="Sheet1">'
        '<table:table-row><table:table-cell office:value-type="string"><text:p>Name</text:p></table:table-cell>'
        '<table:table-cell office:value-type="string"><text:p>Value</text:p></table:table-cell></table:table-row>'
        '<table:table-row><table:table-cell office:value-type="string"><text:p>a</text:p></table:table-cell>'
        '<table:table-cell office:value-type="float" office:value="1.5"><text:p>1.5</text:p></table:table-cell></table:table-row>'
        '<table:table-row table:number-rows-repeated="2"><table:table-cell office:value-type="string"><text:p>r</text:p></table:table-cell>'
        '<table:table-cell office:value-type="float" office:value="2"><text:p>2</text:p></table:table-cell></table:table-row>'
        '</table:table>'
    ))
    write("ods/multi.ods", ods(
        '<table:table table:name="One"><table:table-row><table:table-cell office:value-type="string"><text:p>A</text:p></table:table-cell></table:table-row></table:table>'
        '<table:table table:name="Two"><table:table-row><table:table-cell office:value-type="string"><text:p>B</text:p></table:table-cell></table:table-row></table:table>'
    ))

    # --- ODP variants ---
    write("odp/slides.odp", odp(
        '<draw:page draw:name="Slide1"><draw:frame presentation:class="title"><draw:text-box><text:p>Slide One</text:p></draw:text-box></draw:frame>'
        '<draw:frame presentation:class="outline"><draw:text-box><text:list><text:list-item><text:p>Point A</text:p></text:list-item>'
        '<text:list-item><text:p>Point B</text:p></text:list-item></text:list></draw:text-box></draw:frame></draw:page>'
        '<draw:page draw:name="Slide2"><draw:frame presentation:class="title"><draw:text-box><text:p>Slide Two</text:p></draw:text-box></draw:frame>'
        '<draw:frame presentation:class="outline"><draw:text-box><text:p>Body text</text:p></draw:text-box></draw:frame></draw:page>'
    ))

    # --- XLSX variants ---
    styles = (
        f'<?xml version="1.0" encoding="UTF-8"?><styleSheet xmlns="{SML}">'
        '<numFmts count="3"><numFmt numFmtId="164" formatCode="0.00%"/>'
        '<numFmt numFmtId="165" formatCode="#,##0.00"/><numFmt numFmtId="166" formatCode="yyyy-mm-dd"/></numFmts>'
        '<cellXfs count="5"><xf numFmtId="0"/><xf numFmtId="164"/><xf numFmtId="165"/>'
        '<xf numFmtId="166"/><xf numFmtId="14"/></cellXfs></styleSheet>'
    )
    shared = (
        f'<?xml version="1.0" encoding="UTF-8"?><sst xmlns="{SML}" count="3" uniqueCount="3">'
        '<si><t>Name</t></si><si><t>Score</t></si><si><t>Alice</t></si></sst>'
    )
    rows = [
        '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c>'
        '<c r="C1" t="inlineStr"><is><t>Date</t></is></c><c r="D1" t="inlineStr"><is><t>Flag</t></is></c></row>',
        '<row r="2"><c r="A2" t="s"><v>2</v></c><c r="B2" s="2"><v>1234.5</v></c>'
        '<c r="C2" s="3"><v>45000</v></c><c r="D2" t="b"><v>1</v></c></row>',
        '<row r="3"><c r="A3" t="inlineStr"><is><t>Bob</t></is></c><c r="B3" s="1"><v>0.075</v></c>'
        '<c r="C3" s="4"><v>45001.5</v></c><c r="D3" t="b"><v>0</v></c></row>',
        '<row r="4"><c r="A4" t="inlineStr"><is><t>Err</t></is></c><c r="B4" t="e"><v>#DIV/0!</v></c>'
        '<c r="C4" t="str"><f>CONCAT("a","b")</f><v>ab</v></c></row>',
    ]
    write("xlsx/formats.xlsx", xlsx([("Data", sheet_xml(rows))], styles=styles, shared=shared))
    write("xlsx/multi.xlsx", xlsx([
        ("First", sheet_xml(['<row r="1"><c r="A1" t="inlineStr"><is><t>One</t></is></c></row>'])),
        ("Second", sheet_xml(['<row r="1"><c r="A1" t="inlineStr"><is><t>Two</t></is></c></row>'])),
    ]))

    # --- EPUB variants ---
    write("epub/multi.epub", epub([
        '<h1>Chapter One</h1><p>First chapter text.</p><ul><li>a</li><li>b</li></ul>',
        '<h1>Chapter Two</h1><p>Second chapter text.</p><table><tr><th>H</th></tr><tr><td>V</td></tr></table>',
    ]))
    write("epub/entities.epub", epub([
        '<p>Entities: &amp; &lt; &gt; &quot; &#233; &nbsp; end.</p><pre><code>x = 1</code></pre>',
    ]))

    # --- PPTX variants ---
    write("pptx/notes.pptx", pptx(["Slide title one", "Slide title two"], notes="Speaker notes here."))
    write("pptx/two-slides.pptx", pptx(["Alpha", "Beta"]))

    print(f"wrote extra fixtures to {OUT}")


if __name__ == "__main__":
    main()
