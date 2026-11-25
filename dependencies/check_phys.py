"""Check the PHYS161 smoke fixture's cover, typesetting and office styles."""

from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pdfplumber


WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": WORD}
COVER = {
    "latex": (
        "Nazarbayev University", "School of Sciences and Humanities", "PHYS 161; 1PLb",
        "LABORATORY REPORT 3", "Student Name", "1. Student One", "2. Student Two",
        "LA in charge: Instructor One", "Performance Date : 13/10/2026",
        "Submission Date : 20/10/2026",
    ),
    "word": ("Laboratory Report 3", "Section 1PLb", "Student One", "Student Two", "20/10/2026"),
}

# pdftotext bounding-box tops, in PDF points from the top of the A4 fixture.
# Measured on the approved v1.34.6 Word cover and LaTeX date block.
WORD_LINE_TOPS = (404.92, 432.03, 461.47, 479.40, 491.36, 515.27)
LATEX_DATE_TOPS = (746.65, 758.60)
# The LaTeX look balances its block like the CHEM212L title page (0.62 on both
# at v1.34.9); a fixed top that ignores the block's length drifts well outside.
BALANCE_TOLERANCE = 0.03


def check_text(text, expected):
    text = " ".join(text.split())
    for line in expected:
        assert line in text, f"missing {line!r}"


def cover_line_tops(path):
    command = ["pdftotext", "-f", "1", "-l", "1", "-bbox-layout", str(path), "-"]
    page = ET.fromstring(subprocess.check_output(command)).find(".//{*}page")
    return sorted(float(line.get("yMin")) for line in page.findall(".//{*}line"))


def cover_balance(path):
    """The gap above the first line over the gap between the block and the dates."""
    command = ["pdftotext", "-f", "1", "-l", "1", "-bbox-layout", str(path), "-"]
    page = ET.fromstring(subprocess.check_output(command)).find(".//{*}page")
    lines = sorted((float(line.get("yMin")), float(line.get("yMax"))) for line in page.findall(".//{*}line"))
    gap = max(lines[i + 1][0] - lines[i][1] for i in range(len(lines) - 1))
    return lines[0][0] / gap


def check_cover_position(path, look, orgchem):
    tops = cover_line_tops(path)
    if look == "latex":
        balance, reference = cover_balance(path), cover_balance(orgchem)
        assert abs(balance - reference) <= BALANCE_TOLERANCE, (look, "cover balance", balance, reference)
        tops, expected = tops[-2:], LATEX_DATE_TOPS
    else:
        expected = WORD_LINE_TOPS
    assert len(tops) == len(expected) and all(abs(y - target) <= 1 for y, target in zip(tops, expected)), (
        look, "cover line positions", tops, expected
    )


def check_pdf(path, look, orgchem):
    command = ["pdftotext", "-enc", "UTF-8", "-eol", "unix", "-layout", str(path), "-"]
    cover, body = subprocess.check_output(command, text=True, encoding="utf-8").split("\f", 1)
    check_text(cover, (*COVER[look], "Horizontal Projectile Motion"))
    check_cover_position(path, look, orgchem)
    check_text(body, ("1 Objectives", "3 Data Analysis", "3.1 Theory",
                      "3.2 Error propagation", "(3.1)", "Average", "CV (%)",
                      "Measured range by trial."))
    assert re.search(r"^\s*\[1\]\s+", body, re.M), "missing IEEE reference [1]"
    assert re.search(r"^\s*\[2\]\s+", body, re.M), "missing IEEE reference [2]"
    fonts = subprocess.check_output(["pdffonts", str(path)], text=True)
    face = "LMRoman" if look == "latex" else "TeXGyreTermes"
    assert face in fonts, fonts

    # The ruled frame follows the page outline 24 pt from its edges. Ignore
    # table and title rules by requiring sides that span almost the full page.
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            edges = page.edges
            horizontal = [e["top"] for e in edges if e["orientation"] == "h"
                          and e["width"] > page.width - 50]
            vertical = [e["x0"] for e in edges if e["orientation"] == "v"
                        and e["height"] > page.height - 50]
            for axis, size in ((horizontal, page.height), (vertical, page.width)):
                frame_sides = [
                    any(abs(edge - expected) < 1 for edge in axis) for expected in (24, size - 24)
                ]
                assert frame_sides == [look == "word"] * 2, (look, page.page_number, axis)


def check_docx_cover(body, look, pdf):
    cover_break = body.find("w:p/w:pPr/w:sectPr", NS)
    body_section = body.find("w:sectPr", NS)
    assert cover_break is not None and body_section is not None, "missing cover/body sections"
    val = f"{{{WORD}}}val"
    assert cover_break.find("w:type", NS).get(val) == "nextPage"
    assert cover_break.find("w:vAlign", NS).get(val) == ("center" if look == "word" else "top")
    assert body_section.find("w:vAlign", NS) is None, "cover alignment leaked into the body"
    assert body_section.find("w:titlePg", NS) is None, "body's first page footer is suppressed"
    assert body_section.find("w:pgNumType[@w:start]", NS) is None, "body numbering restarts"
    assert cover_break.find("w:footerReference", NS) is None, "cover has a page number"
    assert body_section.find("w:footerReference[@w:type='default']", NS) is not None
    assert cover_break.find("w:pgSz", NS).attrib == body_section.find("w:pgSz", NS).attrib
    margin = cover_break.find("w:pgMar", NS)
    for side in ("left", "right", "bottom"):
        assert margin.get(f"{{{WORD}}}{side}") == "1440"
    for section in (cover_break, body_section):
        border = section.find("w:pgBorders", NS)
        border_style = "single" if look == "word" else "nil"
        assert [side.get(val) for side in border] == [border_style] * 4
        assert section.find("w:headerReference", NS) is None, "chemistry letterhead"

    cover = []
    for element in body:
        if element.find("w:pPr/w:sectPr", NS) is cover_break:
            break
        cover.append(element)
    assert any(element.find(".//w:drawing", NS) is not None for element in cover), "missing cover logo"
    assert all(element.find(".//w:br[@w:type='page']", NS) is None for element in cover)
    tables = [element for element in cover if element.tag == f"{{{WORD}}}tbl"]
    if look == "word":
        assert margin.get(f"{{{WORD}}}top") == "1440", "uneven margins on centered cover"
        assert not tables, "Word look should have only the inline submission date"
        return

    top = int(margin.get(f"{{{WORD}}}top")) / 20
    assert abs(top - cover_line_tops(pdf)[0]) <= 1, ("DOCX first-line origin", top)
    assert cover[0].find("w:pPr/w:spacing", NS).get(f"{{{WORD}}}before") == "0"
    assert cover[0].find("w:r/w:t", NS).text == "Nazarbayev University"
    date_table, = tables
    assert date_table is cover[-1], "date table is outside the end of the cover"
    anchor = date_table.find("w:tblPr/w:tblpPr", NS)
    for attr, value in (("horzAnchor", "margin"), ("vertAnchor", "margin"),
                        ("tblpXSpec", "center"), ("tblpYSpec", "bottom")):
        assert anchor.get(f"{{{WORD}}}{attr}") == value, anchor.attrib
    dates = date_table.findall("w:tr/w:tc/w:p", NS)
    assert len(dates) == 2, "the two dates must have their own lines"
    for date, expected in zip(dates, COVER["latex"][-2:]):
        assert date.find("w:r/w:t", NS).text == expected
        assert date.find("w:r/w:rPr/w:b", NS) is not None, f"{expected} is not bold"
        spacing = date.find("w:pPr/w:spacing", NS)
        assert spacing.get(f"{{{WORD}}}lineRule") == "exact" and spacing.get(f"{{{WORD}}}line") == "240"
    assert all(element.find(".//w:framePr", NS) is None for element in cover), "obsolete cover frame"


def check_docx(path, look, pdf):
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        doc = ET.fromstring(archive.read("word/document.xml"))
        styles = ET.fromstring(archive.read("word/styles.xml"))
        fonts = ET.fromstring(archive.read("word/fontTable.xml"))
    text = " ".join(node.text or "" for node in doc.findall(".//w:t", NS))
    check_text(text, (*COVER[look], "1 Objectives", "3.1 Theory", "[1]", "[2]"))
    check_docx_cover(doc.find("w:body", NS), look, pdf)
    default = styles.find("w:docDefaults/w:rPrDefault/w:rPr/w:rFonts", NS)
    face = "Latin Modern Roman" if look == "latex" else "Times New Roman"
    assert default.attrib[f"{{{WORD}}}ascii"] == face
    alias = fonts.find(".//w:font[@w:name='Latin Modern Roman']/w:altName", NS)
    assert alias.attrib[f"{{{WORD}}}val"] == "Times New Roman"


if __name__ == "__main__":
    folder, look, orgchem = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    check_pdf(folder / "report.pdf", look, orgchem)
    check_docx(folder / "report.docx", look, folder / "report.pdf")
