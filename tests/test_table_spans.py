"""Exercise the Lua table writers using spans from Pandoc's grid-table reader."""
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
TABLE = (ROOT / "tests/table-spans-grid.md").read_text().split("# Results\n", 1)[1]


@unittest.skipUnless(shutil.which("pandoc"), "needs Pandoc")
class TableSpanTests(unittest.TestCase):
    def render(self, target, source=TABLE, *metadata):
        command = ["pandoc", "-f", "markdown", "-t", target,
                   "--lua-filter", str(ROOT / "package/metadata/nulabreport.lua")]
        for item in metadata:
            command.extend(("-M", item))
        result = subprocess.run(command, input=source, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_shared_latex_writers_keep_column_positions(self):
        multicols = "```{=latex}\n\\begin{multicols}{2}\n```\n\n" + TABLE + "\n```{=latex}\n\\end{multicols}\n```\n"
        for target, source, begin, metadata in (
            ("latex", TABLE, "labtabularbt", "tablekeep=0"),
            ("latex", TABLE, "labtabular", "tablestyle=grid"),
            ("latex", multicols, "LabMulticolTable", "tablestyle=grid"),
            ("beamer", TABLE, "tabular", "nulab-slides=true"),
        ):
            with self.subTest(writer=(begin, target)):
                output = self.render(target, source, metadata)
                if begin == "LabMulticolTable":
                    pattern = r"\\LabMulticolTable\{.*?\\endgroup"
                else:
                    pattern = r"\\begin\{" + begin + r"\}.*?\\end\{" + begin + r"\}"
                table = re.search(pattern, output, re.S)
                self.assertIsNotNone(table, output)
                rows = table.group()
                spec = "c|" if metadata == "tablestyle=grid" else "c"
                block_spec = "|r|" if metadata == "tablestyle=grid" else "r"
                continuation_spec = "|c|" if metadata == "tablestyle=grid" else "c"
                self.assertIn(r"\multirow{2}{=}{\raggedleft Vertical} & Aone & Bone & Cone \\*", rows)
                self.assertIn(r" & Atwo & Btwo & Ctwo \\", rows)
                self.assertIn(rf"Third & \multicolumn{{2}}{{{spec}}}{{Horizontal}} & Cthree", rows)
                self.assertIn(rf"\multicolumn{{2}}{{{block_spec}}}{{\multirow{{2}}{{*}}{{Block}}}}"
                              r" & Fourth & Cfour \\*", rows)
                self.assertIn(rf"\multicolumn{{2}}{{{continuation_spec}}}{{}} & Fifth & Cfive", rows)
                self.assertEqual(rows.count(r"\multirow{"), 2)
                if metadata == "tablestyle=grid":
                    self.assertIn(r"Cone \\* \cline{2-4}", rows)
                    self.assertIn(r"Cfour \\* \cline{3-4}", rows)
                if begin == "LabMulticolTable":
                    self.assertIn(r"Cone \\* \cline{2-4}" + "\n & Atwo", rows)
                    self.assertIn(r"Cfour \\* \cline{3-4}" + "\n" + r"\multicolumn", rows)

    def test_html_keeps_native_spans(self):
        html = self.render("html")
        self.assertIn('<td rowspan="2" style="text-align: right;">Vertical</td>', html)
        self.assertIn('<td colspan="2">Horizontal</td>', html)
        self.assertRegex(html, r'<td (?=[^>]*rowspan="2")(?=[^>]*colspan="2")[^>]*>Block</td>')


if __name__ == "__main__":
    unittest.main()
