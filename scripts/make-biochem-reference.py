"""Derive the biochem Word template; every part except header1.xml stays byte-identical.

Run after changing package/office/nulabreport-reference.dotx. Header measurements and font
come from nulabreport.sty's biochem running head (14 pt, bold italic, flush right).
"""
from pathlib import Path
import re
import zipfile


ROOT = Path(__file__).resolve().parent.parent


def build(source, target):
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(target, "w") as dst:
        for item in src.infolist():
            content = src.read(item.filename)
            if item.filename == "word/header1.xml":
                header = content.decode("utf-8")
                paragraph = (
                    '<w:p><w:pPr><w:jc w:val="right"/></w:pPr><w:r><w:rPr>'
                    '<w:rFonts w:ascii="NULAB-HEADFONT" w:hAnsi="NULAB-HEADFONT" '
                    'w:cs="NULAB-HEADFONT"/><w:b/><w:bCs/><w:i/><w:iCs/>'
                    '<w:sz w:val="28"/><w:szCs w:val="28"/>'
                    '</w:rPr><w:t>NULAB-RUNNING-HEAD</w:t></w:r></w:p>'
                )
                header, count = re.subn(r"<w:p\b.*</w:p>", paragraph, header, flags=re.S)
                if count != 1:
                    raise ValueError("expected the letterhead paragraph in header1.xml")
                content = header.encode("utf-8")
            dst.writestr(item, content)


if __name__ == "__main__":
    build(ROOT / "package/office/nulabreport-reference.dotx", ROOT / "package/office/nulabreport-biochem-reference.dotx")
