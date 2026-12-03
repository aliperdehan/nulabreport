"""Derive the PHYS161 Word reference from the chemistry reference.

The office profile fills the shared font and frame slots for each look after
Pandoc writes the file. Both looks use the existing A4 page and plain footer.
"""

import argparse
from pathlib import Path
import re
import zipfile


ROOT = Path(__file__).resolve().parent.parent


def replace_once(text, pattern, replacement):
    text, count = re.subn(pattern, replacement, text, flags=re.S)
    if count != 1:
        raise ValueError(f"expected one occurrence of {pattern!r}, found {count}")
    return text


def styles(text):
    defaults = re.search(r"<w:docDefaults>.*?</w:docDefaults>", text, re.S).group()
    # PHYS161 reports shown by the author, 2026-11-25. Article 10 pt
    # baseline, with a Latin Modern Roman, with the office profile selecting the Word face.
    defaults = defaults.replace("Times New Roman", "Latin Modern Roman")
    defaults = defaults.replace('<w:sz w:val="24"/><w:szCs w:val="24"/>',
                                '<w:sz w:val="20"/><w:szCs w:val="20"/>')
    text = replace_once(text, r"<w:docDefaults>.*?</w:docDefaults>", defaults)

    def style(style_id, transform):
        nonlocal text
        pattern = rf'<w:style\b[^>]*w:styleId="{style_id}"[^>]*>.*?</w:style>'
        text = replace_once(text, pattern, lambda match: transform(match.group()))

    # Article's 15 pt indent and 14.5/12/10 pt sectioning sizes.
    style("LRNormal", lambda value: value.replace('w:firstLine="720"', 'w:firstLine="300"'))
    for level, size in enumerate((29, 24, 20), 1):
        style(f"Heading{level}", lambda value: re.sub(
            r'(<w:sz(?:Cs)? w:val=")\d+', lambda match: f"{match[1]}{size}", value
        ))
    style("Hyperlink", lambda value: value.replace(
        '<w:color w:val="0000FF" w:themeColor="hyperlink"/><w:u w:val="single"/>',
        '<w:color w:val="B03A2E"/>'))
    return text


def document(text):
    # PHYS161 reports shown by the author, 2026-11-25. The Word frame uses
    # Word's 24 pt page-edge spacing and the reference's half-point rule.
    # Pandoc needs the section properties, not the source template's sample.
    text = replace_once(text, r"(?<=<w:body>).*?(?=<w:sectPr\b)", "<w:p/>")
    sides = "".join(f'<w:{side} w:val="nil" w:sz="4" w:space="24" w:color="000000"/>'
                    for side in ("top", "left", "bottom", "right"))
    text = replace_once(text, r"<w:headerReference\b[^>]*/>", "")
    text = replace_once(text, r"<w:pgMar\b[^>]*/>",
                        lambda match: f'{match[0]}<w:pgBorders w:offsetFrom="page">{sides}</w:pgBorders>')
    # The cover has its own unnumbered section. Let the body footer appear
    # from its first page and let its page numbering continue from the cover.
    return replace_once(text, r"<w:pgNumType\b[^>]*/>", "")


def footer(text):
    return replace_once(text, r"(?<=>)<w:(?:p|tbl)\b.*(?=</w:ftr>)",
                        '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
                        '<w:fldSimple w:instr=" PAGE "><w:r><w:t>1</w:t></w:r></w:fldSimple></w:p>')


def font_table(text):
    return replace_once(text, r"</w:fonts>",
                        '<w:font w:name="Latin Modern Roman"><w:altName w:val="Times New Roman"/>'
                        '<w:family w:val="roman"/><w:pitch w:val="variable"/></w:font></w:fonts>')


def core_properties(text):
    """Keep the derived reference free of the source document's identities."""
    fields = ("dc:creator", "cp:lastModifiedBy", "cp:lastPrinted", "dcterms:created", "dcterms:modified")
    for field in fields:
        text = re.sub(rf"<{field}\b[^>]*?(?:/>|>.*?</{field}>)", "", text, flags=re.S)
    return text


def build(source, target):
    edits = {
        "docProps/core.xml": core_properties,
        "word/document.xml": document,
        "word/styles.xml": styles,
        "word/footer1.xml": footer,
        "word/fontTable.xml": font_table,
    }
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(target, "w") as dst:
        for item in src.infolist():
            content = src.read(item.filename)
            if item.filename in edits:
                content = edits[item.filename](content.decode("utf-8")).encode("utf-8")
            dst.writestr(item, content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "package/office/nulabreport-phys-reference.dotx")
    args = parser.parse_args()
    build(ROOT / "package/office/nulabreport-reference.dotx", args.out)
