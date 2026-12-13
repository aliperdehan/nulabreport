"""Exercise sandbox setup with package managers and system writes stubbed."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class SetupTests(unittest.TestCase):
    @unittest.skipIf(sys.platform == "win32", "Linux sandbox setup creates directories under /usr/local")
    @unittest.skipUnless(shutil.which("bash"), "sandbox setup needs Bash")
    def test_numpy_is_installed_and_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            log = root / "pip-args"
            stub = '#!/bin/sh\nexit 0\n'
            for name in ("apt-get", "mkdir", "cp", "fc-cache", "ln", "mktexlsr", "texhash", "dpkg"):
                path = root / name
                path.write_text(stub, encoding="utf-8")
                path.chmod(0o755)
            pip = root / "pip"
            pip.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$SETUP_PIP_LOG"\n', encoding="utf-8")
            pip.chmod(0o755)
            kpse = root / "kpsewhich"
            kpse.write_text('#!/bin/sh\nprintf "%s\\n" "$SETUP_FAKE_TEXMF"\n', encoding="utf-8")
            kpse.chmod(0o755)
            python = root / "python3"
            python.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n', encoding="utf-8")
            python.chmod(0o755)
            env = {**os.environ, "PATH": str(root) + os.pathsep + os.environ.get("PATH", ""),
                   "SETUP_PIP_LOG": str(log), "SETUP_FAKE_TEXMF": str(root)}
            result = subprocess.run(["bash", str(Path(__file__).with_name("setup-sandbox.sh"))],
                                    env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("numpy", log.read_text(encoding="utf-8").splitlines())
            self.assertIn("python numpy", result.stdout)


if __name__ == "__main__":
    unittest.main()
