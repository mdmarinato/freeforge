import io
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen, Request
from unittest.mock import patch

import freeforge

ROOT = Path(__file__).resolve().parents[1]
TR = lambda pt, en: en


class AuditRegression(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.site = self.root / "sites/demo"
        self.site.mkdir(parents=True)
        self.page = self.site / "index.html"
        self.page.write_text("<h1>Test</h1>")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.site), *args], text=True)

    def test_sensitive_files_untracked_staged_and_committed(self):
        self.git("init", "-b", "main")
        secret = self.site / ".env"
        secret.write_text("FAKE_TOKEN=disposable")
        self.assertIn(".env", freeforge.publication_issues(self.site))
        self.git("add", ".env")
        self.assertIn(".env", freeforge.publication_issues(self.site))
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "fixture")
        secret.unlink()
        self.git("add", "-A")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "remove fixture")
        self.assertIn(".env", freeforge.publication_issues(self.site))

    def test_generated_ignore_and_stack(self):
        subprocess.run([sys.executable, str(ROOT / "freeforge.py")], cwd=self.root,
                       input="2\n1\nnew\n8\n1\nnew-stack\n0\n", text=True, check=True, capture_output=True)
        site = self.root / "sites/new"
        self.assertIn(".env", (site / ".gitignore").read_text())
        stack = self.root / "stacks/new-stack"
        settings = json.loads((stack / "wrangler.jsonc").read_text())
        self.assertEqual(settings["assets"]["run_worker_first"], ["/oracle-health"])
        self.assertNotIn("CIRCUIT_ORIGIN", (stack / "worker.mjs").read_text())
        self.assertIn("Configuração", (stack / "README.md").read_text())

    def test_bad_metadata_recoverable(self):
        path = freeforge.deployment_file(self.page)
        path.parent.mkdir()
        path.write_text("{}")
        with patch("builtins.input", return_value=""), redirect_stdout(io.StringIO()) as output:
            freeforge.published_site(self.page, TR)
        self.assertIn("Invalid saved deployment", output.getvalue())
        self.assertEqual(path.read_text(), "{}")

    def test_html_base_path(self):
        (self.site / "assets").mkdir()
        (self.site / "assets/image.jpg").write_bytes(b"expected")
        class Response(io.BytesIO):
            status = 200
        with patch("freeforge.open_asset", return_value=Response(b"expected")) as fetch:
            self.assertTrue(freeforge.check_assets(self.page, b'<base href="assets/"><img src="image.jpg">',
                             "https://example.test/demo/", TR))
        fetch.assert_called_once_with("https://example.test/demo/assets/image.jpg", timeout=15)

    def test_preview_protects_loopback_and_private_paths(self):
        (self.site / ".env").write_text("fake")
        (self.site / "asset.js").write_text("test")
        with freeforge.preview_server(self.page) as server:
            url = f"http://127.0.0.1:{server.server_port}"
            with urlopen(url + "/asset.js", timeout=5) as response:
                self.assertEqual(response.read(), b"test")
            for path in ["/.env", "/missing"]:
                with self.assertRaises(HTTPError):
                    urlopen(url + path, timeout=5)
            with self.assertRaises(HTTPError):
                urlopen(Request(url, headers={"Host":"untrusted.invalid"}), timeout=5)

    def test_export_skips_private_storage_and_blocks_content(self):
        (self.site / ".env").write_text("fake")
        (self.site / ".git").mkdir()
        (self.site / ".git/config").write_text("private")
        (self.site / ".gitignore").write_text(".env\n")
        (self.site / "style.css").write_text("body{}")
        with patch("builtins.input", return_value="y"):
            result = freeforge.public_export(self.page, TR)
        self.assertEqual({p.name for p in result.iterdir()}, {"index.html", "style.css"})
        (self.site / "config.js").write_text("api_key=synthetic_test_value_123456")
        with patch("builtins.input") as prompt:
            self.assertIsNone(freeforge.public_export(self.page, TR))
            prompt.assert_not_called()

    def test_publish_stops_before_any_gh_or_push(self):
        self.git("init", "-b", "main")
        secret = self.site / "config.js"
        secret.write_text("api_key=synthetic_test_value_123456")
        self.git("add", "config.js")
        secret.write_text("safe now")
        run = subprocess.run
        def guarded(args, **kwargs):
            self.assertNotEqual(args[0], "gh")
            self.assertNotEqual(args[:2], ("git", "push"))
            return run(args, **kwargs)
        with patch("freeforge.subprocess.run", side_effect=guarded), patch("builtins.input") as confirmation:
            with redirect_stdout(io.StringIO()) as output:
                freeforge.publish_site(self.site, TR)
        confirmation.assert_not_called()
        self.assertIn("config.js", output.getvalue())
        self.assertNotIn("synthetic_test_value", output.getvalue())

    def test_large_secret_after_chunk_boundary(self):
        name = self.site / "data.txt"
        name.write_bytes(b" " * (freeforge.SCAN_CHUNK + 3) + b"api_key=synthetic_test_value_123456")
        self.assertTrue(freeforge.sensitive_content(name))

    def test_same_origin_absolute_base(self):
        (self.site / "assets").mkdir()
        (self.site / "assets/image.jpg").write_bytes(b"expected")
        class Response(io.BytesIO):
            status = 200
        with patch("freeforge.open_asset", return_value=Response(b"expected")) as fetch:
            self.assertTrue(freeforge.check_assets(self.page,
                            b'<base href="https://example.test/demo/assets/"><img src="image.jpg">',
                            "https://example.test/demo/", TR))
        fetch.assert_called_once_with("https://example.test/demo/assets/image.jpg", timeout=15)

    def test_doctor_network_is_opt_in(self):
        with patch("freeforge.urlopen") as fetch, patch("builtins.input", return_value=""), redirect_stdout(io.StringIO()):
            freeforge.doctor(TR)
        fetch.assert_not_called()

    def test_asset_base_root_path_counts_and_safe_scope(self):
        (self.site / "assets").mkdir()
        (self.site / "assets/good.jpg").write_bytes(b"good")
        (self.site / "assets/.env").write_text("fake")
        html = (b'<base href="/demo/assets/"><img src="good.jpg"><img src=".env">'
                b'<img src="/outside.png"><img src="https://cdn.example/a.png">'
                b'<img src="https://[bad"><img src="data:image/png,abc">')
        class Response(io.BytesIO):
            status = 200
        with patch("freeforge.open_asset", return_value=Response(b"good")) as fetch:
            with redirect_stdout(io.StringIO()) as output:
                self.assertFalse(freeforge.check_assets(self.page, html, "https://example.test/demo/", TR))
        self.assertEqual(fetch.call_count, 1)
        self.assertEqual(fetch.call_args.args[0], "https://example.test/demo/assets/good.jpg")
        self.assertIn("Checked: 1; skipped: 2; failed: 3", output.getvalue())

    def test_external_base_no_fetch(self):
        with patch("freeforge.open_asset") as fetch, redirect_stdout(io.StringIO()) as output:
            self.assertTrue(freeforge.check_assets(self.page, b'<base href="https://cdn.example/"><img src="x.png">',
                                                  "https://example.test/demo/", TR))
        fetch.assert_not_called()
        self.assertIn("Checked: 0; skipped: 1; failed: 0", output.getvalue())

    def test_export_rechecks_snapshot_after_confirmation(self):
        source = self.site / "config.js"
        source.write_text("safe")
        def change(_):
            source.write_text("api_key=synthetic_test_value_123456")
            return "y"
        with patch("builtins.input", side_effect=change), redirect_stdout(io.StringIO()) as output:
            self.assertIsNone(freeforge.public_export(self.page, TR))
        self.assertNotIn("Upload only", output.getvalue())
        self.assertEqual(list((self.root / "exports").iterdir()), [])

    @unittest.skipIf(sys.platform == "win32", "Windows symlinks need additional privileges")
    def test_export_rejects_symlink_destination(self):
        (self.root / "exports").symlink_to(self.site, target_is_directory=True)
        with patch("builtins.input", return_value="y"), redirect_stdout(io.StringIO()):
            self.assertIsNone(freeforge.public_export(self.page, TR))
        self.assertEqual([p.name for p in self.site.iterdir()], ["index.html"])

    def test_rev_list_failure_fails_closed(self):
        self.git("init", "-b", "main")
        self.git("add", "index.html")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "fixture")
        real = subprocess.check_output
        def broken(args, **kwargs):
            if args[1] == "rev-list":
                raise subprocess.CalledProcessError(128, args)
            return real(args, **kwargs)
        with patch("freeforge.subprocess.check_output", side_effect=broken):
            with self.assertRaises(subprocess.CalledProcessError):
                freeforge.publication_issues(self.site)

    def test_common_secret_signatures_and_private_config_names(self):
        for name in (".npmrc", ".netrc", ".pypirc", ".dev.vars", "config/.aws/settings"):
            self.assertTrue(freeforge.private_path(name), name)
        for data in (b'{"api_key":"synthetic_test_value_123456"}',
                     b'Authorization: Bearer synthetic_test_value_123456',
                     b'AKIA' + b'A' * 16,
                     b'https://fixture:synthetic_pass@example.invalid'):
            self.assertTrue(freeforge.contains_secret(io.BytesIO(data)), data)

    def test_preview_blocks_extensionless_logs_and_json(self):
        for name in ("debug.log", "backup.bak", "settings", "settings.json"):
            (self.site / name).write_text('{"api_key":"synthetic_test_value_123456"}')
        with freeforge.preview_server(self.page) as server:
            url = f"http://127.0.0.1:{server.server_port}"
            for name in ("debug.log", "backup.bak", "settings", "settings.json"):
                with self.assertRaises(HTTPError) as error:
                    urlopen(url + "/" + name, timeout=5)
                self.assertEqual(error.exception.code, 403)

    def test_malformed_private_and_dns_public_urls(self):
        for url in ("https://localhost:abc", "https://127.0.0.1", "https://example.test:65536",
                    "https://bad%00.example", "https://[::1]", "https://service.local",
                    "https://192.168.1.1", "https://example.test:0"):
            self.assertFalse(freeforge.public_url_valid(url), url)
        self.assertTrue(freeforge.public_url_valid("https://example.test/demo/"))
        with patch("freeforge.socket.getaddrinfo", return_value=[(None,None,None,None,("127.0.0.1",443))]):
            with self.assertRaises(ValueError):
                freeforge.require_public_network("https://example.test/demo/")

    def test_historical_commit_message_blocked_without_disclosing_content(self):
        self.git("init", "-b", "main")
        self.git("add", "index.html")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit",
                 "-m", "api_key=synthetic_test_value_123456")
        self.assertEqual(freeforge.publication_issues(self.site), ["[commit message]"])

    def test_multiple_push_urls_refused(self):
        self.git("init", "-b", "main")
        self.git("remote", "add", "origin", "https://github.com/tester/demo")
        self.git("remote", "set-url", "--add", "--push", "origin", "https://github.com/tester/demo")
        self.git("remote", "set-url", "--add", "--push", "origin", "https://github.com/other/demo")
        run = subprocess.run
        def guarded(args, **kwargs):
            self.assertNotEqual(args[:2], ("git", "push"))
            if args[0] == "gh":
                self.assertEqual(args[1:3], ("api", "user"))
                return subprocess.CompletedProcess(args, 0, stdout="tester\n")
            return run(args, **kwargs)
        with patch("freeforge.subprocess.run", side_effect=guarded), patch("builtins.input") as confirmation, redirect_stdout(io.StringIO()) as output:
            freeforge.publish_site(self.site, TR)
        confirmation.assert_not_called()
        self.assertIn("origin destination differs", output.getvalue())

    def test_public_open_uses_pinned_dns_and_rejects_redirects(self):
        # No actual sockets: assert the connection uses a validated numeric address.
        def build(*handlers):
            self.assertTrue(any(isinstance(h, freeforge.NoAssetRedirect) for h in handlers))
            self.assertTrue(any(getattr(h, "proxies", None) == {} for h in handlers))
            handler = next(h for h in handlers if type(h).__name__ == "PublicHTTPSHandler")
            def fake_open(request, timeout):
                def do_open(factory, req, **kwargs):
                    connection = factory("example.test")
                    with patch("freeforge.socket.create_connection", return_value="socket") as connect:
                        self.assertEqual(connection._create_connection(("example.test", 443), 5), "socket")
                    connect.assert_called_once_with(("93.184.216.34", 443), 5, None)
                    self.assertEqual(connection.host, "example.test")
                    return "verified"
                with patch.object(handler, "do_open", side_effect=do_open):
                    return handler.https_open(request)
            return type("FakeOpener", (), {"open": staticmethod(fake_open)})()
        with patch("freeforge.require_public_network", return_value=("93.184.216.34",)), patch("freeforge.build_opener", side_effect=build):
            self.assertEqual(freeforge.open_public("https://example.test"), "verified")
        self.assertIsNone(freeforge.NoAssetRedirect().redirect_request(None,None,302,"",{}, "https://127.0.0.1"))

    def test_database_credential_urls_are_detected(self):
        for protocol in ("postgres", "postgresql", "mysql", "mongodb", "mongodb+srv", "redis", "amqp", "mssql"):
            data = f"{protocol}://user:synthetic_test_value_123456@localhost/".encode()
            self.assertTrue(freeforge.contains_secret(io.BytesIO(data)), protocol)
        self.assertFalse(freeforge.contains_secret(io.BytesIO(b"https://example.invalid/public")))
