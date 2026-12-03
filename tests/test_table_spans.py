"""Exercise the Lua table writers using spans from Pandoc's grid-table reader."""
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
TABLE = r"""
+----------+----------+----------+--------+
| Group    | First    | Second   | Result |
+==========+==========+==========+========+
| Vertical | Aone     | Bone     | Cone   |
|          +----------+----------+--------+
|          | Atwo     | Btwo     | Ctwo   |
+----------+----------+----------+--------+
| Third    | Horizontal          | Cthree |
+----------+----------+----------+--------+
| Fourth   | Block               | Cfour  |
+----------+                     +--------+
| Fifth    |                     | Cfive  |
+----------+---------------------+--------+
"""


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
            ("latex", multicols, "tabular", "tablestyle=grid"),
            ("beamer", TABLE, "tabular", "nulab-slides=true"),
        ):
            with self.subTest(writer=(begin, target)):
                output = self.render(target, source, metadata)
                table = re.search(r"\\begin\{" + begin + r"\}.*?\\end\{" + begin + r"\}", output, re.S)
                self.assertIsNotNone(table, output)
                rows = table.group()
                spec = "c|" if metadata == "tablestyle=grid" else "c"
                self.assertIn(r"\multirow{2}{=}{Vertical} & Aone & Bone & Cone \\*", rows)
                self.assertIn(r" & Atwo & Btwo & Ctwo \\", rows)
                self.assertIn(rf"Third & \multicolumn{{2}}{{{spec}}}{{Horizontal}} & Cthree", rows)
                self.assertIn(rf"Fourth & \multicolumn{{2}}{{{spec}}}{{\multirow{{2}}{{*}}{{Block}}}}"
                              r" & Cfour \\*", rows)
                self.assertIn(rf"Fifth & \multicolumn{{2}}{{{spec}}}{{}} & Cfive", rows)
                self.assertEqual(rows.count(r"\multirow{"), 2)
                if metadata == "tablestyle=grid":
                    self.assertIn(r"Cone \\* \cline{2-4}", rows)
                    self.assertIn(r"Cfour \\* \cline{1-1}\cline{4-4}", rows)

    def test_html_keeps_native_spans(self):
        html = self.render("html")
        self.assertIn('<td rowspan="2">Vertical</td>', html)
        self.assertIn('<td colspan="2">Horizontal</td>', html)
        self.assertRegex(html, r'<td (?:rowspan="2" colspan="2"|colspan="2" rowspan="2")>Block</td>')


if __name__ == "__main__":
    unittest.main()
