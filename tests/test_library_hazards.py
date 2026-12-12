"""Check the shared declarations without requiring the private source cache."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import update

MIN_HAZARD_LENGTH = 60


class LibraryHazardsTests(unittest.TestCase):
    def test_hazards_have_substance(self):
        library = ROOT / "package/library/chemicals.tex"
        entries = update.parse(library.read_text(encoding="utf-8"), "chem")
        self.assertTrue(entries)
        for entry in entries:
            with self.subTest(compound=entry.key):
                # The normalised declaration omits comments and joins wrapped lines.
                match = re.search(r"(?:\{|,)\s*hazards\s*=\s*(\{.*?\}|[^,}]*)"
                                  r"\s*(?=,\s*(?:\w+\s*=|\})|\}$)", entry.norm)
                self.assertIsNotNone(match)
                self.assertGreaterEqual(len(match[1].strip()), MIN_HAZARD_LENGTH)
