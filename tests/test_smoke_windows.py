"""Check the smoke harness without needing a Windows TeX installation."""
from pathlib import Path
import shutil
import subprocess
import unittest

SCRIPT = Path(__file__).with_name("smoke-test.sh").read_text(encoding="utf-8")


class SmokeWindowsTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("bash"), "needs Bash")
    def test_native_texinputs(self):
        start = SCRIPT.index("texinputs_for() {")
        helper = SCRIPT[start:SCRIPT.index("\n}", start) + 2]
        probe = """
uname() { echo "$platform"; }
cygpath() { [ "$1" = -m ] && [ "$2" = '/d/two words' ] && echo 'D:/two words'; }
platform=$1
texinputs_for '/d/two words'
"""
        for platform in ("Darwin", "MSYS_NT", "MINGW64_NT", "CYGWIN_NT"):
            with self.subTest(platform=platform):
                result = subprocess.check_output(["bash", "-c", helper + probe, "bash", platform])
                self.assertEqual(result, b"/d/two words:" if platform == "Darwin" else b"D:/two words;")

    def test_poppler_text_is_utf8(self):
        # Python subprocesses bypass the shell function.
        for call in SCRIPT.split('subprocess.run(["pdftotext",')[1:]:
            args = call.split(").stdout", 1)[0]
            self.assertIn('"-enc", "UTF-8", "-eol", "unix"', args)
            self.assertIn('encoding="utf-8"', args)
        for name in ("chemical-options.txt", "report.txt"):
            self.assertNotIn(f'Path("{name}").read_text()', SCRIPT)

    def test_small_capitals_only_affect_pdf_head(self):
        start = SCRIPT.index('head = "CHEM341L Autumn 2099"')
        check = SCRIPT[start:SCRIPT.index("if starter:", start)]

        def compare(pdf, word):
            exec(check, {"pdf_lines": [pdf], "paragraph_text": str, "word_head": word})

        head = "CHEM341L Autumn 2099"
        compare(head, head)
        compare(head.upper(), head)
        with self.assertRaises(AssertionError):
            compare(head, head.upper())
        with self.assertRaises(AssertionError):
            compare("CHEM341L Autumn 2098", head)
