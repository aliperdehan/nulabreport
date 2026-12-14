"""`{.wide}` on a table caption inside multicols: string-level checks of the LaTeX the filter writes.

The columns close, the table is written as it would be outside the block and the same
`\\begin{multicols}{N}` opens them again. These run on every OS (they need only Pandoc); the
LuaLaTeX build of the same construct is in test_style_regressions.py and the smoke harness.
"""
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
LUA = ROOT / "package/metadata/nulabreport.lua"
TABLE = "| Run | Mass |\n|---|---:|\n| 1 | 1.01 |\n\nTable: {caption}\n\n"
TEXT = "Some prose between the tables.\n\n"


def tex(code):
    return "```{=latex}\n" + code + "\n```\n\n"


def table(caption, wide=True):
    return TABLE.format(caption=caption + (" {.wide}" if wide else ""))


@unittest.skipUnless(shutil.which("pandoc"), "needs Pandoc")
class WideTableTests(unittest.TestCase):
    def render(self, source, *metadata, target="latex"):
        command = ["pandoc", "-f", "markdown", "-t", target, "--lua-filter", str(LUA)]
        for item in metadata:
            command.extend(("-M", item))
        result = subprocess.run(command, input=source, text=True, encoding="utf-8", capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.stderr = result.stderr
        return result.stdout

    def block(self, *parts, begin=r"\begin{multicols}{2}", end=r"\end{multicols}"):
        return tex(begin) + "".join(parts) + tex(end)

    def test_wide_table_closes_and_reopens_the_columns(self):
        for style, environment in (("booktabs", "labtabularbt"), ("grid", "labtabular")):
            with self.subTest(style=style):
                out = self.render(self.block(TEXT, table("Wide."), TEXT), f"tablestyle={style}")
                order = [out.index(r"\begin{multicols}{2}"), out.index(r"\end{multicols}"),
                         out.index(r"\begin{" + environment + "}"), out.rindex(r"\begin{multicols}{2}"),
                         out.rindex(r"\end{multicols}")]
                self.assertEqual(order, sorted(order), out)
                self.assertEqual(out.count(r"\begin{multicols}"), 2)
                self.assertEqual(out.count(r"\end{multicols}"), 2)
                self.assertNotIn("LabMulticolTable", out)
                self.assertNotIn("LabDefer", out)

    def test_a_table_without_wide_stays_in_its_column(self):
        out = self.render(self.block(TEXT, table("Narrow.", wide=False), TEXT))
        self.assertIn("LabMulticolTable", out)
        self.assertEqual(out.count(r"\begin{multicols}"), 1)
        self.assertEqual(out.count(r"\end{multicols}"), 1)

    def test_wide_beside_a_narrow_table_only_changes_itself(self):
        out = self.render(self.block(table("Narrow one.", wide=False), table("Wide.")
                                     , table("Narrow two.", wide=False)))
        self.assertEqual(out.count("LabMulticolTable{"), 2)
        self.assertEqual(out.count(r"\begin{labtabularbt}"), 1)
        self.assertEqual(out.count(r"\begin{multicols}"), 2)

    def test_the_class_is_harmless_without_multicols(self):
        for style in ("booktabs", "grid"):
            with self.subTest(style=style):
                wide = self.render(TEXT + table("Plain.") + TEXT, f"tablestyle={style}")
                plain = self.render(TEXT + table("Plain.", wide=False) + TEXT, f"tablestyle={style}")
                self.assertEqual(wide, plain)
                self.assertNotIn("multicols", wide)

    def test_the_class_is_harmless_after_the_block_closed(self):
        out = self.render(self.block(TEXT) + table("After.") + TEXT)
        self.assertEqual(out.count(r"\begin{multicols}"), 1)
        self.assertEqual(out.count(r"\end{multicols}"), 1)

    def test_two_wide_tables_in_a_row_leave_no_empty_block(self):
        out = self.render(self.block(TEXT, table("One."), table("Two."), TEXT))
        self.assertEqual(out.count(r"\begin{multicols}"), 2)
        self.assertEqual(out.count(r"\end{multicols}"), 2)
        self.assertIsNone(re.search(r"\\end\{multicols\}\s*\\begin\{multicols\}", out), out)
        self.assertLess(out.index("One."), out.index("Two."))
        between = out[out.index("One."):out.index("Two.")]
        self.assertNotIn("multicols", between)

    def test_wide_table_first_in_the_block(self):
        out = self.render(self.block(table("First."), TEXT))
        self.assertTrue(out.lstrip().startswith(r"\tabcolsep"), out[:80])
        self.assertEqual(out.count(r"\begin{multicols}"), 1)
        self.assertEqual(out.count(r"\end{multicols}"), 1)
        self.assertLess(out.index(r"\end{labtabularbt}"), out.index(r"\begin{multicols}"))

    def test_wide_table_last_in_the_block(self):
        out = self.render(self.block(TEXT, table("Last.")))
        self.assertTrue(out.rstrip().endswith(r"\end{labtabularbt}"), out[-80:])
        self.assertEqual(out.count(r"\begin{multicols}"), 1)
        self.assertEqual(out.count(r"\end{multicols}"), 1)

    def test_only_wide_tables_in_the_block_leave_no_block(self):
        out = self.render(self.block(table("One."), table("Two.")))
        self.assertNotIn("multicols", out)
        self.assertEqual(out.count(r"\begin{labtabularbt}"), 2)

    def test_a_long_caption_and_a_label(self):
        long_caption = "A caption that goes on " + "and on " * 30 + "{#tbl:long}"
        out = self.render(self.block(TEXT, TABLE.format(caption=long_caption).replace("{#tbl:long}", "{.wide #tbl:long}"), TEXT))
        self.assertIn(r"\label{tbl:long}", out)
        self.assertEqual(out.count(r"\begin{multicols}"), 2)

    def test_the_reopening_repeats_the_columns_and_the_second_option_not_the_preface(self):
        begin = r"\begin{multicols}{3}[\section{Heading}][5cm]"
        out = self.render(self.block(TEXT, table("Wide."), TEXT, begin=begin))
        self.assertEqual(out.count(r"\section{Heading}"), 1)
        self.assertIn(r"\begin{multicols}{3}[][5cm]", out)
        self.assertEqual(out.count(r"\begin{multicols}"), 2)

    def test_a_block_that_opens_with_other_content_keeps_it(self):
        begin = "\\begin{multicols}{2}\n\\vspace*{1cm}"
        out = self.render(self.block(table("First."), TEXT, begin=begin))
        self.assertIn(r"\vspace*{1cm}", out)
        self.assertEqual(out.count(r"\begin{multicols}{2}"), 2)

    def test_a_starred_block_closes_and_reopens_as_starred(self):
        out = self.render(self.block(TEXT, table("Wide."), TEXT, begin=r"\begin{multicols*}{2}", end=r"\end{multicols*}"))
        self.assertEqual(out.count(r"\begin{multicols*}{2}"), 2)
        self.assertEqual(out.count(r"\end{multicols*}"), 2)
        self.assertNotIn(r"\end{multicols}", out)

    def test_a_begin_without_columns_keeps_the_table_in_its_column_and_warns(self):
        out = self.render(self.block(TEXT, table("Wide."), TEXT, begin=r"\begin{multicols}"))
        self.assertIn("LabMulticolTable", out)
        self.assertIn("{.wide}", self.stderr)

    def test_a_wide_table_in_a_div_inside_the_block(self):
        out = self.render(self.block(TEXT, "::: {.box}\n" + table("In a div.") + ":::\n\n", TEXT))
        self.assertEqual(out.count(r"\begin{multicols}"), 2)
        self.assertLess(out.index(r"\end{multicols}"), out.index(r"\begin{labtabularbt}"))

    def test_a_div_the_writer_wraps_keeps_the_table_in_its_column_and_warns(self):
        for attribute in ("lang=de", "dir=rtl"):
            with self.subTest(attribute=attribute):
                out = self.render(self.block(TEXT, "::: {" + attribute + "}\n" + table("Wrapped.") + ":::\n\n", TEXT))
                self.assertIn("LabMulticolTable", out)
                self.assertEqual(out.count(r"\begin{multicols}"), 1)
                self.assertEqual(out.count(r"\end{multicols}"), 1)
                self.assertIn("{.wide}", self.stderr)

    def test_a_div_with_an_identifier_is_not_a_group(self):
        out = self.render(self.block(TEXT, "::: {#sec-d}\n" + table("Labelled.") + ":::\n\n", TEXT))
        self.assertEqual(out.count(r"\begin{multicols}"), 2)
        self.assertLess(out.index(r"\end{multicols}"), out.index(r"\begin{labtabularbt}"))

    def test_html_keeps_the_table_and_ignores_the_class(self):
        out = self.render(self.block(TEXT, table("Wide.")), target="html")
        self.assertIn("<table", out)
        self.assertNotIn("labtabular", out)
        self.assertNotIn("multicols_open", out)


if __name__ == "__main__":
    unittest.main()
