"""biochem pages end where their content ends (\\raggedbottom); the other modes stay flush.

A biochem page that ends early (a figure too tall for the room left moves on) used to be
stretched with \\flushbottom at the few places that can stretch, which put the caption of a
grid table about 1.5 in away from its table. LaTeX's \\raggedbottom defines \\@textbottom as
\\vskip 0pt plus .0001fil; \\flushbottom leaves it \\relax. The test reads that macro from a
real build. Build files stay in temporary storage.
"""
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("lualatex"), "needs LuaLaTeX")
class BottomModeTests(unittest.TestCase):
    def meaning(self, option):
        parent = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()).resolve()
        if ROOT in (parent, *parent.parents):
            raise ValueError("TMPDIR must be outside the checkout")
        with tempfile.TemporaryDirectory(dir=parent, prefix="nulabreport-bottom-") as tmp:
            folder = Path(tmp)
            shutil.copyfile(ROOT / "package/nulabreport.sty", folder / "nulabreport.sty")
            (folder / "t.tex").write_text(
                "\\documentclass{article}\n"
                f"\\usepackage[{option}]{{nulabreport}}\n"
                "\\makeatletter\n"
                "\\begin{document}\n"
                "\\typeout{BOTTOM=[\\meaning\\@textbottom]}\n"
                "x\n\\end{document}\n", encoding="utf-8")
            env = {**os.environ,
                   "TEXINPUTS": os.pathsep.join((".", str(ROOT / "package/library"),
                                                 str(ROOT / "package/assets"),
                                                 str(ROOT / "vendor/chemfig"),
                                                 os.environ.get("TEXINPUTS", ""))),
                   "openout_any": "a"}
            run = subprocess.run(["lualatex", "-interaction=nonstopmode", "-halt-on-error", "t.tex"],
                                 cwd=folder, env=env, capture_output=True, text=True, timeout=240)
            log = (run.stdout or "") + (folder / "t.log").read_text(encoding="utf-8", errors="replace")
            found = re.search(r"BOTTOM=\[(.*?)\]", log)
            self.assertIsNotNone(found, run.stdout[-800:])
            return found.group(1)

    def test_biochem_is_ragged(self):
        self.assertIn("fil", self.meaning("biochem"))

    def test_orgchem_stays_flush(self):
        self.assertNotIn("fil", self.meaning("orgchem"))


if __name__ == "__main__":
    unittest.main()
