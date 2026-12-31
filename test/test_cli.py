import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import call, patch
from urllib.error import HTTPError

import freeforge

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
        self.assertEqual(page.with_name("LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())
        self.assertFalse((self.workspace / "stacks").exists())

    def test_add_oracle_project_to_existing_site(self):
        self.run_cli("\n1\ngarden\n0\n")
        page = self.workspace / "sites/garden/index.html"
        original = page.read_bytes()

        self.run_cli("2\n+\n2\n1\ngarden-vps\n0\n")

        stack = self.workspace / "stacks/garden-vps"
        self.assertEqual(page.read_bytes(), original)
        self.assertEqual((stack / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())
        settings = json.loads((stack / "wrangler.jsonc").read_text(encoding="utf-8"))
        self.assertEqual(settings["vars"]["ORACLE_HEALTH_URL"], "")
        self.assertEqual(settings["assets"]["directory"], "./public")
        self.assertNotIn("routes", settings)
        self.assertNotIn("previews", settings)
        self.assertEqual((stack / "backend/health").read_text(encoding="utf-8"), "freeforge-ok\n")
        self.assertTrue((stack / "backend/freeforge-health.service").is_file())
        self.assertTrue((stack / "setup_stack.py").is_file())
        guide = (stack / "README.md").read_text(encoding="utf-8")
        self.assertIn("Conecte seu site existente (garden)", guide)


class Publishing(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.folder = Path(workspace.name) / "garden"
        self.folder.mkdir()

    def test_publish_commits_assets_and_respects_gitignore(self):
        (self.folder / "index.html").write_text("<h1>Garden</h1>", encoding="utf-8")
        (self.folder / "style.css").write_text("main { color: green; }", encoding="utf-8")
        (self.folder / ".gitignore").write_text("private.txt\n", encoding="utf-8")
        (self.folder / "private.txt").write_text("local settings", encoding="utf-8")
        run = subprocess.run

        def mock_remote(args, **kwargs):
            if args[0] == "gh" or args[:2] == ("git", "push"):
                return subprocess.CompletedProcess(args, 0, stdout="tester\n")
            if args[:6] == ("git", "remote", "get-url", "--push", "--all", "origin"):
                return subprocess.CompletedProcess(args, 0, stdout="https://github.com/tester/garden\n")
            if args[:2] == ("git", "commit"):
                args = ("git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args[1:])
            return run(args, **kwargs)

        with patch("freeforge.subprocess.run", side_effect=mock_remote), patch("builtins.input", return_value="y"):
            with redirect_stdout(io.StringIO()) as output:
                freeforge.publish_site(self.folder, lambda pt, en: en)

        files = subprocess.check_output(
            ["git", "ls-tree", "--name-only", "HEAD"], cwd=self.folder, text=True,
        ).splitlines()
        self.assertEqual(files, [".gitignore", "index.html", "style.css"])
        self.assertIn("style.css", output.getvalue())

        (self.folder / "style.css").unlink()
        with patch("freeforge.subprocess.run", side_effect=mock_remote), patch("builtins.input", return_value="y"):
            with redirect_stdout(io.StringIO()):
                freeforge.publish_site(self.folder, lambda pt, en: en)
        files = subprocess.check_output(
            ["git", "ls-tree", "--name-only", "HEAD"], cwd=self.folder, text=True,
        ).splitlines()
        self.assertEqual(files, [".gitignore", "index.html"])

    def test_check_flags_missing_css_even_when_html_matches(self):
        page = self.folder / "index.html"
        html = b'<link rel="stylesheet" href="style.css?v=1"><script src="https://cdn.example.com/app.js"></script>'
        page.write_bytes(html)
        css = b"main { color: green; }"
        (self.folder / "style.css").write_bytes(css)

        class Response(io.BytesIO):
            status = 200

            def geturl(self):
                return "https://example.github.io/garden/"

        url = "https://example.github.io/garden/"
        asset_url = url + "style.css?v=1"
        cases = [
            (HTTPError(asset_url, 404, "Not Found", None, None), "Missing or different asset"),
            (Response(css), "Published HTML and checked local assets match."),
        ]
        for asset, expected in cases:
            with self.subTest(expected=expected):
                with patch("freeforge.open_deployment", return_value=Response(html)) as fetch, patch("freeforge.open_asset", side_effect=[asset]) as asset_fetch:
                    with redirect_stdout(io.StringIO()) as output:
                        freeforge.check_deployment(page, url, lambda pt, en: en)
                self.assertIn(expected, output.getvalue())
                self.assertEqual(fetch.call_args_list, [call(url, timeout=15)])
                self.assertEqual(asset_fetch.call_args_list, [call(asset_url, timeout=15)])

    def test_check_responsive_images_and_video_poster(self):
        page = self.folder / "index.html"
        html = (b'<picture><source srcset="wide.webp 800w,large.webp 1600w">'
                b'<img src="small.jpg" srcset="small.jpg, retina.jpg?v=2 2x"></picture>'
                b'<video src="clip.mp4" poster="cover.jpg"></video>')
        page.write_bytes(html)
        url = "https://example.github.io/garden/"
        sources = ("wide.webp", "large.webp", "small.jpg", "retina.jpg?v=2", "clip.mp4", "cover.jpg")
        for source in sources:
            (self.folder / source.split("?")[0]).write_bytes(b"expected")

        class Response(io.BytesIO):
            status = 200

            def geturl(self):
                return url

        for missing in (None, "large.webp", "retina.jpg?v=2", "cover.jpg"):
            with self.subTest(missing=missing):
                replies = [Response(html)] + [
                    Response(b"old" if source == missing else b"expected") for source in sources
                ]
                with patch("freeforge.open_deployment", return_value=replies[0]) as fetch, patch("freeforge.open_asset", side_effect=replies[1:]) as asset_fetch:
                    with redirect_stdout(io.StringIO()) as output:
                        freeforge.check_deployment(page, url, lambda pt, en: en)
                self.assertEqual(fetch.call_args_list, [call(url, timeout=15)])
                self.assertEqual(asset_fetch.call_args_list, [call(url + s, timeout=15) for s in sources])
                self.assertEqual("Published HTML" in output.getvalue(), missing is None)
                if missing:
                    self.assertIn("Missing or different asset " + missing, output.getvalue())

    def test_srcset_ignores_inline_and_external_images_without_splitting_url_commas(self):
        html = (b'<img srcset="data:image/png;base64,AAAA 1x, //cdn.example/a.jpg 2x, '
                b'https://example.org/b.jpg 3x, local,4.jpg 4x">')
        with patch("freeforge.open_asset") as fetch:
            with redirect_stdout(io.StringIO()) as output:
                self.assertFalse(freeforge.check_assets(self.folder / "index.html", html,
                                                        "https://example.org/", lambda pt, en: en))
            fetch.assert_not_called()
        self.assertIn("Missing or different asset local,4.jpg", output.getvalue())
        self.assertIn("Checked: 0; skipped: 3; failed: 1", output.getvalue())
