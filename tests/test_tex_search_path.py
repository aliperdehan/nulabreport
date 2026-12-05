"""Check the files exposed by the package-only TeX link."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "package"
TEX_SOURCES = {Path("nulabreport.sty"), Path("library/chemicals.tex")}


@unittest.skipUnless(shutil.which("kpsewhich") and shutil.which("git"),
                     "kpsewhich and the Git package inventory are needed")
class PackageSearchPathTests(unittest.TestCase):
    def test_package_only_exposes_owned_files(self):
        inventory = subprocess.run(
            ["git", "-C", ROOT, "ls-files", "-z", "--", "package/"],
            capture_output=True, text=True,
        )
        tracked = {Path(name).relative_to("package") for name in inventory.stdout.split("\0") if name}
        if not tracked:
            self.skipTest("the package inventory is only available in a Git checkout")
        # TeX sources have an explicit inventory so a committed scratch file
        # cannot become an allowed package input by accident.
        owned = TEX_SOURCES | {p for p in tracked if p.suffix.lower() not in {".aux", ".cls", ".sty", ".tex"}}
        # Local data the author keeps beside the package and Git ignores (the cached PubChem
        # SDS and CRC PDFs, say) are not TeX inputs; an ignored .aux, .cls, .sty or .tex
        # still counts, because that is exactly the stray file this test exists to catch.
        ignored = subprocess.run(
            ["git", "-C", ROOT, "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--", "package/"],
            capture_output=True, text=True,
        )
        local_data = {Path(name).relative_to("package") for name in ignored.stdout.split("\0")
                      if name and Path(name).suffix.lower() not in {".aux", ".cls", ".sty", ".tex"}}
        candidates = {"input.aux", "test.aux"}
        candidates.update(
            path.name for path in PACKAGE.rglob("*")
            if (path.is_file() or path.is_symlink())
            and path.relative_to(PACKAGE) not in owned and path.relative_to(PACKAGE) not in local_data
        )

        temp = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()).resolve()
        self.assertNotIn(ROOT, (temp, *temp.parents), "TMPDIR must be outside the checkout")
        with tempfile.TemporaryDirectory(dir=temp, prefix="nulabreport-tex-path-") as work:
            home = Path(work) / "texmf"
            link = home / "tex/latex/nulabreport"
            link.parent.mkdir(parents=True)
            link.symlink_to(PACKAGE, target_is_directory=True)
            env = {**os.environ, "TEXMFHOME": str(home), "TEXINPUTS": ""}

            def lookup(name):
                result = subprocess.run(
                    ["kpsewhich", "-all", "-format=tex", "--", name],
                    cwd=work, env=env, capture_output=True, text=True,
                )
                self.assertIn(result.returncode, (0, 1), result.stderr)
                return [Path(line) for line in result.stdout.splitlines()]

            for source in sorted(TEX_SOURCES):
                results = lookup(source.name)
                self.assertTrue(results, f"TeX could not find {source}")
                self.assertEqual(results[0].resolve(), (PACKAGE / source).resolve())

            for name in sorted(candidates):
                with self.subTest(name=name):
                    for match in lookup(name):
                        for prefix in (link, PACKAGE):
                            if prefix in match.parents:
                                relative = match.relative_to(prefix)
                                self.assertTrue(relative in owned, f"unexpected TeX input: {relative}")


if __name__ == "__main__":
    unittest.main()
