"""Build a PubChem index from the synthetic record shipped in parsed/."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


PUBCHEM = Path(__file__).resolve().parents[1] / "package/library/pubchem"
SAMPLE = Path("parsed/COMPOUND_CID_-1.json")


class PubChemIndexTests(unittest.TestCase):
    def test_indexes_the_synthetic_parsed_record(self):
        with tempfile.TemporaryDirectory(prefix="nulabreport-pubchem-") as tmp:
            scratch = Path(tmp)
            (scratch / SAMPLE.parent).mkdir()
            shutil.copyfile(PUBCHEM / SAMPLE, scratch / SAMPLE)
            shutil.copyfile(PUBCHEM / "build_index.py", scratch / "build_index.py")

            subprocess.run([sys.executable, str(scratch / "build_index.py")],
                           cwd=scratch, check=True, capture_output=True, text=True)
            index = (scratch / "chemicals_index.tsv").read_text().splitlines()
            self.assertEqual(index, ["cid\tname\tformula\tcas\taliases", "-1\tPUBCHEM-dummy\t\t\t"])


if __name__ == "__main__":
    unittest.main()
