"""Exercise the CLI in a user directory with spaces outside the package."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from urllib.request import urlopen


class Package(unittest.TestCase):
    def test_languages_and_update(self):
        with tempfile.TemporaryDirectory(prefix="freeforge são paulo ") as workspace:
            root = Path(workspace)
            def run(lines):
                subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve().parents[1] / "freeforge.py")],
                               cwd=root, input=lines.encode(), capture_output=True, check=True, timeout=20)

            run("2\n1\njardim\n8\n1\nteste\n0\n")
            run("1\n1\ngarden\n0\n")
            for name, lang, heading in [("jardim", "pt-BR", "Meu primeiro site"), ("garden", "en", "My first website")]:
                page = (root / "sites" / name / "index.html").read_text(encoding="utf-8")
                self.assertIn(f'lang="{lang}"', page)
                self.assertIn(f"<title>{heading}</title>", page)
            site = root / "sites/jardim"
            self.assertIn("Abra index.html", (site / "README.md").read_text(encoding="utf-8"))
            self.assertIn("Verificar VPS", (root / "stacks/teste/public/index.html").read_text(encoding="utf-8"))
            self.assertTrue((site / '.gitignore').exists())
            self.assertIn('Configuração', (root / 'stacks/teste/README.md').read_text(encoding='utf-8'))
            handler = partial(SimpleHTTPRequestHandler, directory=str(site))
            with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    url = f"http://127.0.0.1:{server.server_port}/"
                    with urlopen(url, timeout=5) as response:
                        self.assertIn(b"Meu primeiro site", response.read())
                    (site / "index.html").write_text("Updated", encoding="utf-8")
                    run("1\n1\njardim\n0\n")
                    with urlopen(url, timeout=5) as response:
                        self.assertEqual(response.read(), b"Updated")
                finally:
                    server.shutdown()
                    thread.join()
