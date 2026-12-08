import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class FreeforgeCLI(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.workspace = Path(workspace.name)

    def run_cli(self, commands):
        result = subprocess.run(
            [sys.executable, str(ROOT / "freeforge.py")],
            input=commands, cwd=self.workspace, text=True, capture_output=True,
            check=True, timeout=10,
        )
        self.assertEqual(result.stderr, "")
        return result.stdout

    def test_create_static_site(self):
        output = self.run_cli("\n1\ngarden\n2\n0\n")
        self.assertIn("1. garden", output)
        page = self.workspace / "sites/garden/index.html"
        self.assertIn('<html lang="en">', page.read_text(encoding="utf-8"))
        self.assertFalse((self.workspace / "stacks").exists())

    def test_add_oracle_project_to_existing_site(self):
        self.run_cli("\n1\ngarden\n0\n")
        page = self.workspace / "sites/garden/index.html"
        original = page.read_bytes()

        self.run_cli("2\n+\n2\n1\ngarden-vps\n0\n")

        stack = self.workspace / "stacks/garden-vps"
        self.assertEqual(page.read_bytes(), original)
        settings = json.loads((stack / "wrangler.jsonc").read_text(encoding="utf-8"))
        self.assertEqual(settings["vars"]["ORACLE_HEALTH_URL"], "")
        self.assertEqual(settings["assets"]["directory"], "./public")
        self.assertEqual((stack / "backend/health").read_text(encoding="utf-8"), "freeforge-ok\n")
        self.assertTrue((stack / "backend/freeforge-health.service").is_file())
        self.assertTrue((stack / "setup_stack.py").is_file())
        guide = (stack / "README.md").read_text(encoding="utf-8")
        self.assertIn("Connect your existing site (garden)", guide)
