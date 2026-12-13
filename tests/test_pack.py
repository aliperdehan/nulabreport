"""Archive regressions, including a real pdfmd build from the unpacked examples."""
import os
from pathlib import Path, PureWindowsPath
import runpy
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


class WindowsPathTests(unittest.TestCase):
    def test_extended_link_targets(self):
        relative = runpy.run_path(str(ROOT / "scripts/pack.py"))["internal_relative"]
        root = PureWindowsPath(r"D:\repo")
        target = PureWindowsPath(r"\\?\D:\repo\data")
        self.assertEqual(relative(target, root), PureWindowsPath("data"))
        self.assertEqual(relative(root / "data", target.parent), PureWindowsPath("data"))
        share = PureWindowsPath(r"\\server\share\repo")
        self.assertEqual(relative(PureWindowsPath(r"\\?\UNC\server\share\repo\data"), share),
                         PureWindowsPath("data"))
        for path in (r"\\?\D:\repo-other\data", r"\\?\E:\repo\data"):
            with self.assertRaises(ValueError):
                relative(PureWindowsPath(path), root)


class PackTests(unittest.TestCase):
    def setUp(self):
        parent = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()).resolve()
        if ROOT in (parent, *parent.parents):
            raise ValueError("TMPDIR must be outside the checkout")
        self.tmp = tempfile.TemporaryDirectory(dir=parent, prefix="nulabreport-pack-")
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name).resolve()
        self.repo = self.work / "repo"
        self.repo.mkdir()
        self.env = {**os.environ, "PDFMD_CONFIG": "off", "PDFMD_NO_PROMPT": "1",
                    "XDG_CONFIG_HOME": str(self.work / "config"),
                    "XDG_CACHE_HOME": str(self.work / "cache"),
                    "XDG_DATA_HOME": str(self.work / "data"),
                    "TMPDIR": str(self.work)}
        self.run_command(["git", "init", "-q"], cwd=self.repo)
        self.write("scripts/pack.py", (ROOT / "scripts/pack.py").read_text())
        self.write("package/nulabreport.sty", "\\ProvidesPackage{nulabreport}[2026/11/12 v1.31.36 Test]\n")
        self.write("metadata.yaml", "parts: auto\n")
        self.write("examples/report.md", "Example\n")

    def test_work_directory_is_outside_checkout(self):
        self.assertNotIn(ROOT, (self.work, *self.work.parents))

    def run_command(self, command, **kwargs):
        return subprocess.run(command, env=self.env, capture_output=True, text=True,
                              check=True, **kwargs)

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def link(self, rel, target):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.is_symlink():
            path.unlink()
        path.symlink_to(target)

    def pack(self, *args, repo=None, success=True):
        repo = repo or self.repo
        out = self.work / "package.zip"
        out.unlink(missing_ok=True)
        result = subprocess.run([sys.executable, str(repo / "scripts/pack.py"),
                                 "-o", str(out), *args], cwd=repo, env=self.env,
                                capture_output=True, text=True)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertFalse(out.exists(), "refusal must happen before opening the archive")
        return out, result

    def example_links(self):
        self.write("sources/nested/scheme.tex", "\\chemfig{H-O-H}\n")
        self.write(".gitignore", "sources/ignored.txt\n")
        self.write("sources/ignored.txt", "not for sharing\n")
        self.write("sources/.private", "not for sharing\n")
        self.write("sources/backups/old.tex", "not for sharing\n")
        self.link("sources/nested/metadata.yaml", "../../metadata.yaml")
        self.link("examples/metadata.yaml", "../metadata.yaml")
        self.link("examples/tex", "../sources")

    def test_default_materialises_file_directory_and_nested_links(self):
        self.example_links()
        for args in (("--with", "examples"), ("--all",)):
            with self.subTest(args=args):
                out, _ = self.pack(*args)
                with zipfile.ZipFile(out) as archive:
                    self.assertEqual(archive.read("nulabreport/examples/metadata.yaml"), b"parts: auto\n")
                    self.assertEqual(archive.read("nulabreport/examples/tex/nested/scheme.tex"),
                                     b"\\chemfig{H-O-H}\n")
                    self.assertEqual(archive.read("nulabreport/examples/tex/nested/metadata.yaml"),
                                     b"parts: auto\n")
                    self.assertFalse(any(stat.S_ISLNK(i.external_attr >> 16) for i in archive.infolist()))
                    self.assertFalse(any("ignored.txt" in p or ".private" in p or "/backups/" in p
                                         for p in archive.namelist()))

    def test_a_built_manual_pdf_is_packed_although_git_ignores_it(self):
        # The manual PDF is a build output (docs/build-manual.sh makes it), ignored by git;
        # `--with manual` must still pack it when it exists, and not invent it when it does not.
        self.write(".gitignore", "/docs/nulabreport-manual.pdf\n")
        _, result = self.pack("--with", "manual", success=False)      # not built yet: no such group
        self.assertIn("unknown group", result.stdout + result.stderr)
        manual = self.repo / "docs/nulabreport-manual.pdf"
        manual.parent.mkdir(exist_ok=True)
        manual.write_bytes(b"%PDF-1.5 built locally\n")
        out, _ = self.pack("--with", "manual")
        with zipfile.ZipFile(out) as archive:
            self.assertEqual(archive.read("nulabreport/docs/nulabreport-manual.pdf"),
                             b"%PDF-1.5 built locally\n")
        out, _ = self.pack()
        with zipfile.ZipFile(out) as archive:
            self.assertNotIn("nulabreport/docs/nulabreport-manual.pdf", archive.namelist())

    def test_keep_symlinks_preserves_links_and_includes_their_dependencies(self):
        self.example_links()
        out, _ = self.pack("--with", "examples", "--keep-symlinks")
        with zipfile.ZipFile(out) as archive:
            for rel, target in (("examples/metadata.yaml", "../metadata.yaml"),
                                ("examples/tex", "../sources"),
                                ("sources/nested/metadata.yaml", "../../metadata.yaml")):
                info = archive.getinfo("nulabreport/" + rel)
                self.assertEqual(info.create_system, 3)
                self.assertTrue(stat.S_ISLNK(info.external_attr >> 16))
                self.assertEqual(archive.read(info).decode(), target)
            self.assertIn("nulabreport/sources/nested/scheme.tex", archive.namelist())
            self.assertNotIn("nulabreport/examples/tex/nested/scheme.tex", archive.namelist())

    def test_absolute_link_cannot_escape_and_return(self):
        outside = self.work / "outside"
        outside.symlink_to(self.repo, target_is_directory=True)
        self.link("examples/unsafe", outside / "metadata.yaml")
        _, result = self.pack("--with", "examples", success=False)
        self.assertIn("outside", result.stderr)

    def test_internal_chain_and_absolute_links(self):
        self.link("examples/chain", "../sources/next")
        self.link("sources/next", "../metadata.yaml")
        self.link("examples/absolute", str(self.repo / "metadata.yaml"))
        self.run_command(["git", "add", "."], cwd=self.repo)
        for mode in ((), ("--keep-symlinks",)):
            with self.subTest(mode=mode):
                out, _ = self.pack("--with", "examples", *mode)
                with zipfile.ZipFile(out) as archive:
                    if mode:
                        self.assertEqual(archive.read("nulabreport/examples/chain"), b"../sources/next")
                        self.assertEqual(archive.read("nulabreport/sources/next"), b"../metadata.yaml")
                        self.assertEqual(archive.read("nulabreport/examples/absolute"), b"../metadata.yaml")
                    else:
                        self.assertEqual(archive.read("nulabreport/examples/chain"), b"parts: auto\n")
                        self.assertEqual(archive.read("nulabreport/examples/absolute"), b"parts: auto\n")

    def test_empty_directory_is_materialised(self):
        (self.repo / "sources").mkdir()
        self.link("examples/empty", "../sources")
        out, _ = self.pack("--with", "examples")
        with zipfile.ZipFile(out) as archive:
            self.assertTrue(archive.getinfo("nulabreport/examples/empty/").is_dir())

    def test_excluded_target_is_refused(self):
        self.write(".gitignore", "sources/ignored.txt\n")
        self.write("sources/ignored.txt", "not for sharing\n")
        self.link("examples/unsafe", "../sources/ignored.txt")
        for mode in ((), ("--keep-symlinks",)):
            with self.subTest(mode=mode):
                _, result = self.pack("--with", "examples", *mode, success=False)
                self.assertIn("examples/unsafe", result.stderr)
                self.assertIn("excluded", result.stderr)

    def test_outside_file_directory_and_dangling_links_are_refused(self):
        outside = self.work / "outside"
        outside.mkdir()
        (outside / "secret.txt").write_text("not for sharing\n")
        for target in ("../../outside/secret.txt", "../../outside", "../../outside/missing", str(outside)):
            for mode in ((), ("--keep-symlinks",)):
                with self.subTest(target=target, mode=mode):
                    self.link("examples/unsafe", target)
                    _, result = self.pack("--with", "examples", *mode, success=False)
                    self.assertIn("examples/unsafe", result.stderr)
                    self.assertIn("outside", result.stderr)
                    (self.repo / "examples/unsafe").unlink()

    def test_link_chain_cannot_escape_and_return_to_the_repository(self):
        (self.work / "outside").symlink_to(self.repo, target_is_directory=True)
        self.link("examples/unsafe", "../../outside/metadata.yaml")
        _, result = self.pack("--with", "examples", success=False)
        self.assertIn("examples/unsafe", result.stderr)

    def test_nested_outside_link_is_refused_in_both_modes(self):
        self.write("sources/scheme.tex", "scheme\n")
        self.link("sources/unsafe", "../../outside")
        self.link("examples/tex", "../sources")
        for mode in ((), ("--keep-symlinks",)):
            with self.subTest(mode=mode):
                _, result = self.pack("--with", "examples", *mode, success=False)
                self.assertIn("unsafe", result.stderr)

    def test_broken_and_cyclic_internal_links_are_refused(self):
        for target in ("missing", "broken"):
            with self.subTest(target=target):
                self.link("examples/broken", target)
                _, result = self.pack("--with", "examples", success=False)
                self.assertIn("examples/broken", result.stderr)
                (self.repo / "examples/broken").unlink()

    def test_directory_cycle_is_refused_when_materialising(self):
        self.write("sources/scheme.tex", "scheme\n")
        self.link("sources/self", ".")
        self.link("examples/tex", "../sources")
        _, result = self.pack("--with", "examples", success=False)
        self.assertIn("cycl", result.stderr)

    def test_list_includes_links(self):
        self.link("examples/metadata.yaml", "../metadata.yaml")
        result = self.run_command([sys.executable, str(self.repo / "scripts/pack.py"), "--list"])
        self.assertRegex(result.stdout, r"examples\s+2 files")

    def test_real_examples_archive_contains_all_required_sources(self):
        out, _ = self.pack("--with", "examples", repo=ROOT)
        sources = {
            "metadata.yaml": ROOT / "package/metadata/metadata.yaml",
            "nulab.bib": ROOT / "package/library/nulab.bib",
            "nulabreport.lua": ROOT / "package/metadata/nulabreport.lua",
        }
        with zipfile.ZipFile(out) as archive:
            for folder in ("examples/tex", "examples/tex/split-report-demo"):
                for name, source in sources.items():
                    self.assertEqual(archive.read(f"nulabreport/{folder}/{name}"), source.read_bytes())
            name = "examples/tex/split-report-demo/tex/scheme-demo.tex"
            self.assertEqual(archive.read("nulabreport/" + name), (ROOT / name).read_bytes())

    @unittest.skipUnless(all(shutil.which(t) for t in ("pdfmd", "pandoc", "lualatex", "pdftotext")),
                         "pdfmd, Pandoc, LuaLaTeX and pdftotext are needed")
    def test_archived_split_report_builds_using_its_own_package(self):
        out, _ = self.pack("--with", "examples", repo=ROOT)
        with zipfile.ZipFile(out) as archive:
            archive.extractall(self.work / "unpacked")
        repo = self.work / "unpacked/nulabreport"
        package = repo / "package"
        demo = repo / "examples/tex/split-report-demo"
        self.assertTrue((demo / "tex/scheme-demo.tex").is_file())
        texmf = self.work / "texmf"
        (texmf / "tex/latex").mkdir(parents=True)
        (texmf / "tex/latex/nulabreport").symlink_to(package, target_is_directory=True)
        # Since v2.0.0 the report loads irspec.sty; pack.py bundles it in the archive's package folder.
        self.assertTrue((package / "irspec/irspec.sty").is_file())
        env = {**self.env, "TEXMFHOME": str(texmf),
               "TEXMFVAR": str(self.work / "texmf-var"),
               "TEXMFCONFIG": str(self.work / "texmf-config"),
               "TEXMFCACHE": str(self.work / "texmf-cache"),
               "TEXINPUTS": str(package) + "//" + os.pathsep,
               "OSFONTDIR": str(ROOT / "vendor/fonts") + "//",
               # LuaTeX's restrictive default forbids absolute cache writes;
               # these caches are isolated inside this test's scratch folder.
               "openout_any": "a"}
        for key in ("TEXMFVAR", "TEXMFCONFIG", "TEXMFCACHE"):
            Path(env[key]).mkdir(parents=True)
        # The bibliography and filter must come from this archive, and the CSL
        # must be discoverable without the maintainer's installed pandoc data.
        shutil.copy(package / "metadata/nu-labreport.csl", demo)
        result = subprocess.run(["pdfmd", "report.md", "--no-cache", "--no-stamp", "--no-backup", "--verbose"],
                                cwd=demo, env=env, capture_output=True, text=True)
        logs = "".join(p.read_text(errors="replace") for p in (self.work / "cache").rglob("*-failed.log"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr + logs)
        pdf = demo / "report.pdf"
        self.assertTrue(pdf.is_file(), result.stdout + result.stderr)
        text = self.run_command(["pdftotext", str(pdf), "-"]).stdout
        for content in ("Introduction", "Materials", "Discussion", "References", "Streaking"):
            self.assertIn(content.casefold(), text.casefold())


if __name__ == "__main__":
    unittest.main()
