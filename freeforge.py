"""freeforge local site manager and publishing guide."""
import json
import http.client
import ipaddress
import os
import posixpath
import re
import shlex
import shutil
import socket
import sys
import subprocess
import tempfile
import threading
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import webbrowser
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, ProxyHandler, build_opener, urlopen

PAGES_DASHBOARD = "https://dash.cloudflare.com/?to=/:account/workers-and-pages"
SENSITIVE_FILE = re.compile(r"^(?:\.env(?:\..*)?|\.npmrc|\.netrc|\.pypirc|\.dev\.vars|\.git-credentials|\.dockercfg|id_(?:rsa|ed25519|ecdsa|dsa)(?:\..*)?|credentials(?:\..*)?|secrets(?:\..*)?|.*\.(?:pem|key|p12|pfx))$", re.I)
SECRET_CONTENT = re.compile(rb"(?:-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|(?:api[_-]?key|secret|token|password)['\"]?\s*[=:]\s*['\"]?[A-Za-z0-9_+/.=-]{12,}|authorization['\"]?\s*:\s*['\"]?bearer\s+[A-Za-z0-9_+/.=-]{12,}|(?:AKIA|ASIA)[A-Z0-9]{16}|[a-z][a-z0-9+.-]*://[^\s:/@]+:[^\s/@]+@)", re.I)
SCAN_CHUNK = 1024 * 1024
GITHUB_PAGES_GUIDE = "https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site"



def private_path(path):
    parts = Path(path).parts
    return any(part.lower() in {".git", ".freeforge", ".ssh", ".aws", ".wrangler"} or SENSITIVE_FILE.fullmatch(part)
               for part in parts)


def contains_secret(stream):
    # Stream instead of loading large audio/video assets into memory.
    overlap = b""
    while chunk := stream.read(SCAN_CHUNK):
        data = overlap + chunk
        if SECRET_CONTENT.search(data):
            return True
        overlap = data[-512:]
    return False


def sensitive_content(path):
    with path.open("rb") as source:
        return contains_secret(source)


def public_export(page, tr):
    """Create a fresh, reviewed snapshot outside the site; never upload it."""
    root = page.parent.resolve()
    files = []
    blocked = []
    for parent, dirs, names in os.walk(root, followlinks=False):
        parent = Path(parent)
        dirs[:] = [d for d in dirs if not private_path(d) and d not in {"node_modules", "__pycache__"} and not (parent / d).is_symlink()]
        for name in names:
            source = parent / name
            relative = source.relative_to(root)
            if name == ".gitignore" or private_path(relative) or source.is_symlink():
                continue
            if not source.is_file():
                continue
            if sensitive_content(source):
                blocked.append(relative)
            else:
                files.append((source, relative))
    if blocked:
        print(tr("Exportação bloqueada por possíveis segredos:", "Export blocked by potential secrets:"))
        for name in blocked:
            print(repr(str(name)))
        return None
    print(tr("Revise todos os arquivos; regras Git personalizadas podem não ser aplicadas.",
             "Review all files; custom Git ignore rules may not be applied."))
    print(tr("Arquivos que serão copiados para a pasta pública:", "Files to copy into the public folder:"))
    for _, name in sorted(files):
        print(repr(str(name)))
    if input(tr("Exportar? [s/N] › ", "Export? [y/N] › ")).strip().lower() not in ("y", "s"):
        return None
    workspace = root.parent.parent
    destination = workspace / "exports"
    if destination.is_symlink() or destination.resolve().parent != workspace:
        print(tr("Pasta de exportação não segura.", "Unsafe export directory."))
        return None
    destination.mkdir(exist_ok=True)
    export = Path(tempfile.mkdtemp(prefix=root.name + "-", dir=destination))
    if destination.is_symlink() or export.resolve().parent != destination or export.resolve().is_relative_to(root):
        print(tr("Pasta de exportação não segura.", "Unsafe export directory."))
        return None
    try:
        for source, relative in files:
            if source.is_symlink() or source.resolve() != source or not source.is_file():
                raise ValueError("source changed")
            target = export / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            # Recheck the actual snapshot, not only the source seen before confirmation.
            if sensitive_content(target):
                print(tr("Exportação bloqueada por possíveis segredos:", "Export blocked by potential secrets:"), repr(str(relative)))
                shutil.rmtree(export)
                return None
    except (OSError, ValueError):
        shutil.rmtree(export, ignore_errors=True)
        print(tr("A exportação mudou ou falhou.", "Export changed or failed."))
        return None
    print(tr("Envie somente esta pasta ao provedor:", "Upload only this folder to your provider:"), export)
    return export


def publication_issues(folder):
    """Inspect the proposed tree, index and reachable HEAD history; never print secret values."""
    issues = set()
    scanned = {}

    def git(*args):
        return subprocess.check_output(("git", *args), cwd=folder, stderr=subprocess.DEVNULL)

    def inspect_blob(name, oid):
        if private_path(name):
            issues.add(name)
            return
        if oid not in scanned:
            with subprocess.Popen(("git", "cat-file", "blob", oid), cwd=folder,
                                  stderr=subprocess.DEVNULL, stdout=subprocess.PIPE) as proc:
                try:
                    scanned[oid] = contains_secret(proc.stdout)
                finally:
                    # Drain or close stdout before waiting, including early matches.
                    proc.stdout.close()
                    code = proc.wait()
                if code != 0 and not scanned[oid]:
                    raise subprocess.CalledProcessError(code, "git cat-file")
        if scanned[oid]:
            issues.add(name)

    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    for raw in set(names.split(b"\0")) - {b""}:
        name = os.fsdecode(raw)
        path = folder / name
        if private_path(name) or path.is_symlink():
            issues.add(name)
        elif path.is_file():
            if sensitive_content(path):
                issues.add(name)
    for row in git("ls-files", "--stage", "-z").split(b"\0"):
        if row:
            info, raw = row.split(b"\t", 1)
            mode, oid, stage = info.split()
            name = os.fsdecode(raw)
            if mode == b"160000" or mode == b"120000":
                issues.add(name)
            else:
                inspect_blob(name, oid.decode())
    try:
        objects = git("rev-list", "--objects", "HEAD")
    except subprocess.CalledProcessError:
        # Only an unborn symbolic HEAD with no branch ref has no history.
        # Any other Git error must block publishing.
        ref = git("symbolic-ref", "--quiet", "HEAD").strip()
        if not ref.startswith(b"refs/heads/"):
            raise
        probe = subprocess.run(("git", "show-ref", "--verify", "--quiet", os.fsdecode(ref)),
                               cwd=folder, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if probe.returncode != 1:
            raise
        return sorted(issues)
    with subprocess.Popen(("git", "log", "--format=%B", "HEAD"), cwd=folder,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        message_secret = contains_secret(proc.stdout)
        proc.stdout.close()
        code = proc.wait()
        if message_secret:
            issues.add("[commit message]")
        elif code != 0:
            raise subprocess.CalledProcessError(code, "git log")
    for raw in git("log", "--format=", "--name-only", "-z", "HEAD").split(b"\0"):
        if raw.strip() and private_path(os.fsdecode(raw).strip()):
            issues.add(os.fsdecode(raw).strip())
    for row in objects.splitlines():
        oid, _, name = row.partition(b" ")
        if name and git("cat-file", "-t", oid.decode()).strip() == b"blob":
            inspect_blob(os.fsdecode(name), oid.decode())
    return sorted(issues)


def public_url_valid(url):
    if not isinstance(url, str):
        return False
    try:
        parts = urlsplit(url)
        if (parts.scheme != "https" or not parts.hostname or parts.username is not None
                or parts.query or parts.fragment or any(ch.isspace() or ord(ch) < 32 for ch in url)):
            return False
        if parts.port == 0:
            return False
        host = parts.hostname.rstrip(".").lower()
        try:
            address = ipaddress.ip_address(host)
            return address.is_global
        except ValueError:
            pass
        host = host.encode("idna").decode("ascii")
        labels = host.split(".")
        return (len(host) <= 253 and len(labels) >= 2 and
                labels[-1] not in {"localhost", "local", "internal", "lan", "home", "arpa"} and
                all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label) for label in labels)
                and not labels[-1].isdigit())
    except (ValueError, UnicodeError):
        return False


def require_public_network(url):
    parts = urlsplit(url)
    # Asset queries are allowed, but host validation and DNS checks still apply.
    clean = parts._replace(query="", fragment="").geturl()
    if not public_url_valid(clean):
        raise ValueError("not a public HTTPS URL")
    addresses = socket.getaddrinfo(parts.hostname, parts.port or 443, type=socket.SOCK_STREAM)
    if not addresses or not all(ipaddress.ip_address(result[4][0]).is_global for result in addresses):
        raise ValueError("non-public address")
    return tuple(dict.fromkeys(result[4][0] for result in addresses))


class LocalPreviewHandler(SimpleHTTPRequestHandler):
    def send_head(self):
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            self.send_error(403)
            return None
        relative = unquote(urlsplit(self.path).path).lstrip("/")
        path = Path(self.translate_path(self.path))
        root = Path(self.directory).resolve()
        if (private_path(relative) or not path.resolve().is_relative_to(root)
                or any(p.is_symlink() for p in [path, *path.parents] if p != root and p.is_relative_to(root))):
            self.send_error(403)
            return None
        # Do not serve a symlinked directory index.
        if path.is_dir():
            for candidate in ("index.html", "index.htm"):
                index = path / candidate
                if index.is_symlink() or (index.is_file() and sensitive_content(index)):
                    self.send_error(403)
                    return None
        if path.is_file() and sensitive_content(path):
            self.send_error(403)
            return None
        return super().send_head()

    def list_directory(self, path):
        self.send_error(403)
        return None


@contextmanager
def preview_server(page):
    handler = partial(LocalPreviewHandler, directory=str(page.parent))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


def doctor(tr):
    print(f"Python {sys.version.split()[0]}")
    for tool in ("git", "gh", "node", "npm", "curl"):
        print(f"{tool}: {shutil.which(tool) or tr('não instalado (opcional)', 'not installed (optional)')}")
    try:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
        print(tr("Servidor local: disponível", "Local server: available"))
    except OSError:
        print(tr("Servidor local: indisponível", "Local server: unavailable"))
    print(tr("Prévia local não requer conta. Publicação e VPS são opcionais; verifique limites gratuitos.",
             "Local preview requires no account. Publishing and VPS are optional; check free plan limits."))
    if input(tr("Testar conectividade pública (sem login)? [s/N] › ",
                "Check public connectivity (no login)? [y/N] › ")).strip().lower() in ("y", "s"):
        for label, url in (("GitHub", "https://github.com/"), ("Cloudflare", "https://developers.cloudflare.com/")):
            try:
                with urlopen(url, timeout=5) as response:
                    print(f"{label}: HTTP {response.status}")
            except OSError:
                print(f"{label}: " + tr("indisponível", "unavailable"))


def print_publishing_guide(tr):
    print(tr(
        "Cloudflare Pages: use a opção 11 e envie apenas a pasta exportada pelo Direct Upload.",
        "Cloudflare Pages: use option 11 and upload only the exported folder via Direct Upload.",
    ))
    print(PAGES_DASHBOARD)
    print(tr(
        "GitHub Pages: envie seu site pela opção 6. Em Settings → Pages, publique main a partir de /(root).",
        "GitHub Pages: push your site with option 6. In Settings → Pages, publish main from /(root).",
    ))
    print(GITHUB_PAGES_GUIDE)


def publish_site(folder, tr):
    def run(*args, capture=False):
        return subprocess.run(args, cwd=folder, check=True, text=True,
                              stdout=subprocess.PIPE if capture else None).stdout

    if not (folder / ".git").exists():
        run("git", "init", "-b", "main")
    root = Path(run("git", "rev-parse", "--show-toplevel", capture=True).strip())
    if root.resolve() != folder.resolve():
        raise ValueError("Git root")
    issues = publication_issues(folder)
    if issues:
        print(tr("Publicação bloqueada por arquivos possivelmente privados:", "Publication blocked by potentially private files:"))
        for name in issues:
            print(repr(name))
        print(tr("Revise os arquivos e o histórico; nada foi apagado.", "Review files and history; nothing was deleted."))
        return
    owner = run("gh", "api", "user", "--jq", ".login", capture=True).strip()
    repository = f"{owner}/{folder.name}"
    url = f"https://github.com/{repository}"
    remotes = run("git", "remote", capture=True).splitlines()
    if "origin" in remotes:
        targets = run("git", "remote", "get-url", "--push", "--all", "origin", capture=True).splitlines()
        if len(targets) != 1 or targets[0] not in (url, url + ".git", f"git@github.com:{repository}.git"):
            print(tr("O destino de origin difere do projeto selecionado.",
                     "The origin destination differs from the selected project."))
            return
    changes = run("git", "status", "--short", "--untracked-files=all", capture=True)
    print(tr("Destino público", "Public destination"), url)
    print(tr("Alterações na pasta do site", "Changes in the site folder"))
    print(changes.rstrip() or tr("Nenhuma alteração local.", "No local changes."))
    if input(tr("Publicar? [s/N] › ", "Publish? [y/N] › ")).strip().lower() not in ("y", "s"):
        return
    if changes:
        run("git", "add", "-A", "--", ".")
        if publication_issues(folder):
            print(tr("Publicação bloqueada: arquivos privados.", "Publication blocked: private files."))
            return
        if run("git", "diff", "--cached", "--name-only", capture=True):
            run("git", "commit", "-m", "Update freeforge site")
    if publication_issues(folder):
        print(tr("Publicação bloqueada: arquivos privados.", "Publication blocked: private files."))
        return
    if "origin" not in remotes:
        run("gh", "repo", "create", repository, "--public", "--source=.", "--remote=origin")
    targets = run("git", "remote", "get-url", "--push", "--all", "origin", capture=True).splitlines()
    if len(targets) != 1 or targets[0] not in (url, url + ".git", f"git@github.com:{repository}.git"):
        print(tr("O destino de origin difere do projeto selecionado.",
                 "The origin destination differs from the selected project."))
        return
    run("git", "push", "--no-follow-tags", "--no-recurse-submodules", "origin", "HEAD:main")
    print(url)


def connect_pages(page, tr):
    print(tr("Primeiro envie o site pela opção 6. Na Cloudflare, entre ou crie sua conta gratuita.",
             "First push the site with option 6. Sign in to Cloudflare or create your free account."))
    print("https://dash.cloudflare.com/sign-up")
    print(tr("Abra Pages, escolha importar um repositório Git e autorize o GitHub. Selecione o repositório",
             "Open Pages, choose to import a Git repository and authorize GitHub. Select repository"), page.parent.name)
    print(PAGES_DASHBOARD)
    print(tr("Use main, sem framework, comando de build vazio e pasta de saída /. Publique e copie a URL de produção.",
             "Use main, no framework, an empty build command and / as output directory. Deploy and copy the production URL."))
    url = input(tr("URL https://projeto.pages.dev (Enter para voltar) › ",
                   "URL https://project.pages.dev (Enter to return) › ")).strip()
    if not url:
        return
    if not re.fullmatch(r"https://[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.pages\.dev/?", url):
        print(tr("Use a URL HTTPS de produção fornecida pelo Pages.", "Use the production HTTPS URL provided by Pages."))
        return
    save_deployment(page, "Cloudflare Pages", url)
    check_deployment(page, url, tr)


def deployment_file(page):
    return page.parent.parent.parent / ".freeforge" / f"{page.parent.name}.json"


def save_deployment(page, provider, url):
    path = deployment_file(page)
    path.parent.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        json.dump({"provider": provider, "url": url}, file, indent=2)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def published_site(page, tr):
    path = deployment_file(page)
    if path.exists():
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(saved, dict) or saved.get("provider") not in {"Cloudflare Pages", "GitHub Pages"} or not public_url_valid(saved.get("url")):
                raise ValueError("schema")
        except (OSError, ValueError, TypeError):
            print(tr("Publicação salva inválida. Escolha o provedor para corrigir.", "Invalid saved deployment. Choose a provider to repair."))
        else:
            print(saved["provider"], saved["url"])
            if not input(tr("Enter para verificar ou digite 1 para editar › ",
                            "Enter to check or type 1 to edit › ")).strip():
                check_deployment(page, saved["url"], tr)
                return
    choice = input("1. Cloudflare Pages / 2. GitHub Pages › ").strip()
    if choice not in ("1", "2"):
        return
    url = input(tr("URL pública HTTPS › ", "Public HTTPS URL › ")).strip()
    if not public_url_valid(url):
        print(tr("Informe a URL pública HTTPS do site.", "Enter the public HTTPS site URL."))
        return
    save_deployment(page, {"1": "Cloudflare Pages", "2": "GitHub Pages"}[choice], url)
    check_deployment(page, url, tr)


def srcset_urls(value):
    """Read URLs before optional width or density descriptors."""
    # Commas can occur inside URLs, including inline data images.
    token = re.compile(r"[^,\s]\S*", re.ASCII)
    pos = 0
    while match := token.search(value, pos):
        url = match.group()
        yield url.rstrip(",")
        pos = match.end()
        if not url.endswith(","):
            comma = value.find(",", pos)
            if comma == -1:
                break
            pos = comma + 1


class PageAssets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = {}
        self.base = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "base" and self.base is None and attributes.get("href") is not None:
            self.base = attributes["href"]
            return
        if tag == "link" and set((attributes.get("rel") or "").lower().split()) & {
            "stylesheet", "icon", "modulepreload",
        }:
            source = attributes.get("href")
        elif tag in ("script", "img", "source", "audio", "video", "track"):
            source = attributes.get("src")
        else:
            return
        if source and source.strip():
            self.sources[source.strip()] = None
        if tag in ("img", "source") and attributes.get("srcset"):
            for url in srcset_urls(attributes["srcset"]):
                self.sources[url] = None
        if tag == "video" and (poster := (attributes.get("poster") or "").strip()):
            self.sources[poster] = None


class NoAssetRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # A redirect may escape the deployment path or contact an unrelated host.
        return None


def open_public(url, timeout=15):
    addresses = require_public_network(url)

    class PinnedHTTPSConnection(http.client.HTTPSConnection):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            # Keep original hostname for TLS verification and SNI but connect to
            # the validated address, not a second potentially changed DNS answer.
            self._create_connection = self.connect_validated

        def connect_validated(self, address, timeout=None, source_address=None):
            last_error = None
            for ip in addresses:
                try:
                    return socket.create_connection((ip, address[1]), timeout, source_address)
                except OSError as error:
                    last_error = error
            raise last_error or OSError("No public addresses")

    class PublicHTTPSHandler(HTTPSHandler):
        def https_open(self, req):
            return self.do_open(PinnedHTTPSConnection, req, context=self._context)

    # Direct HTTPS avoids a proxy performing a second uncontrolled DNS lookup.
    return build_opener(ProxyHandler({}), PublicHTTPSHandler(), NoAssetRedirect()).open(url, timeout=timeout)


def open_asset(url, timeout=15):
    return open_public(url, timeout)


def open_deployment(url, timeout=15):
    return open_public(url, timeout)


def asset_origin(parts):
    if parts.scheme not in ("https", "http"):
        return None
    if not parts.hostname or parts.username is not None:
        raise ValueError("invalid asset origin")
    return parts.scheme, parts.hostname.lower(), parts.port or (443 if parts.scheme == "https" else 80)


def asset_path(path):
    if re.search(r"%(?![0-9a-fA-F]{2})", path):
        raise ValueError("invalid percent encoding")
    decoded = unquote(path, errors="strict")
    if "\\" in decoded or "\0" in decoded:
        raise ValueError("invalid path")
    return posixpath.normpath("/" + decoded.lstrip("/"))


def check_assets(page, html, public_url, tr):
    parser = PageAssets()
    parser.feed(html.decode("utf-8-sig", errors="replace"))
    root = page.parent.resolve()
    checked = skipped = failed = 0
    try:
        public_parts = urlsplit(public_url)
        public_origin = asset_origin(public_parts)
        if public_origin is None:
            raise ValueError("invalid public URL")
        # The deployed page's directory is the URL scope of the local site.
        public_directory = asset_path(public_parts.path.rsplit("/", 1)[0] + "/")
        if public_directory != "/":
            public_directory += "/"
        remote_base = urljoin(public_url, parser.base or "")
        asset_origin(urlsplit(remote_base))
    except (ValueError, UnicodeError):
        print(tr("URL base inválida", "Invalid base URL"))
        failed = len(parser.sources) or 1
        remote_base = None
    for source in parser.sources if remote_base is not None else ():
        try:
            parts = urlsplit(source)
            if parts.scheme or parts.netloc or not parts.path:
                skipped += 1
                continue
            target = urldefrag(urljoin(remote_base, source))[0]
            target_parts = urlsplit(target)
            if asset_origin(target_parts) != public_origin:
                skipped += 1
                continue
            path = asset_path(target_parts.path)
            if not path.startswith(public_directory):
                raise ValueError("outside deployment")
            relative = path[len(public_directory):]
            local_path = root / relative
            local = local_path.resolve()
            if (not relative or private_path(relative) or not local.is_relative_to(root)
                    or local != local_path or not local.is_file() or sensitive_content(local)):
                raise ValueError("private or unavailable asset")
            expected = local.read_bytes()
            with open_asset(target, timeout=15) as response:
                if response.status == 200 and response.read(len(expected) + 1) == expected:
                    checked += 1
                    continue
        except (OSError, ValueError, UnicodeError):
            pass
        print(tr("Recurso ausente ou diferente", "Missing or different asset"), source)
        failed += 1
    print(tr(f"Verificados: {checked}; ignorados: {skipped}; falhas: {failed}",
             f"Checked: {checked}; skipped: {skipped}; failed: {failed}"))
    return failed == 0


def check_deployment(page, url, tr):
    expected = page.read_bytes()
    try:
        with open_deployment(url, timeout=15) as response:
            matches = response.status == 200 and response.read(len(expected) + 1) == expected
            public_url = response.geturl()
    except (OSError, ValueError):
        print(tr("Página indisponível. Confira o deploy e tente novamente.", "Page unavailable. Check the deployment and try again."))
        return
    if not matches:
        print(tr("O conteúdo recebido difere do index.html local. Confira o commit publicado.",
                 "The response differs from the local index.html. Check the deployed commit."))
    elif check_assets(page, expected, public_url, tr):
        print(tr("O HTML e os recursos locais verificados conferem.",
                 "Published HTML and checked local assets match."), public_url)


def write_page(path, title, content, language="en"):
    title = escape(title)
    path.write_text(
        f"""<!doctype html>
<html lang="{language}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
</head>
<body>
  <main>
    <h1>{title}</h1>
    {content}
  </main>
</body>
</html>
""",
        encoding="utf-8",
    )


def create_stack(name, existing=None, language="en"):
    source = Path(__file__).resolve().parent
    folder = Path.cwd() / "stacks" / name
    folder.mkdir(parents=True)
    (folder / "public").mkdir()
    (folder / "backend").mkdir()
    link = "Verificar VPS" if language == "pt-BR" else "Check VPS"
    write_page(folder / "public/index.html", name, f'<a href="/oracle-health">{link}</a>', language)
    (folder / "backend/health").write_text("freeforge-ok\n", encoding="utf-8")
    shutil.copyfile(source / "templates/health-worker.mjs", folder / "worker.mjs")
    config = json.loads((source / "wrangler.jsonc").read_text(encoding="utf-8"))
    config.update(name=name, main="worker.mjs", vars={"ORACLE_HEALTH_URL": ""})
    config.pop("routes", None)
    config.pop("previews", None)
    config["assets"].update(directory="./public", run_worker_first=["/oracle-health"])
    (folder / "wrangler.jsonc").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    guide = (source / "templates" / ("stack-pt-BR.md" if language == "pt-BR" else "stack-en.md")).read_text(encoding="utf-8")
    (folder / "README.md").write_text(guide.replace("(../LICENSE)", "(LICENSE)"), encoding="utf-8")
    shutil.copyfile(source / "LICENSE", folder / "LICENSE")
    if existing:
        with (folder / "README.md").open("a", encoding="utf-8") as guide:
            if language == "pt-BR":
                guide.write(f"\n## Conecte seu site existente ({existing.parent.name})\n\n"
                            "Mantenha o site no provedor atual. Publique o Worker separadamente, verifique sua rota "
                            "e adicione ao index.html um link para o URL completo terminado em /oracle-health.\n")
            else:
                guide.write(f"\n## Connect your existing site ({existing.parent.name})\n\n"
                            "Keep it on its current host. Deploy this Worker separately and verify its health route. "
                            "Add a link to the full Worker URL ending in /oracle-health to your existing index.html.\n")
    shutil.copyfile(source / "templates/freeforge-health.service", folder / "backend/freeforge-health.service")
    shutil.copyfile(source / "templates/setup_stack.py", folder / "setup_stack.py")
    return folder


def select_site(root, tr, list_only=False):
    pages = sorted(page for page in root.glob("*/index.html")
                   if page.is_file() and not page.is_symlink() and not page.parent.is_symlink())
    if not pages:
        print(tr("Crie seu primeiro site na opção 1.", "Create your first site with option 1."))
        return None
    for number, page in enumerate(pages, 1):
        print(f"{number}. {page.parent.name}")
    if list_only:
        return None
    selected = input(tr("Número do site (Enter para voltar) › ", "Site number (Enter to go back) › ")).strip()
    if not selected:
        return None
    if selected not in map(str, range(1, len(pages) + 1)):
        print(tr("Número inválido.", "Invalid number."))
        return None
    return pages[int(selected) - 1]


def main():
    print("freeforge\n1. English (default)\n2. Português (Brasil)")
    language = input("Language / Idioma › ").strip() or "1"
    while language not in ("1", "2"):
        language = input("1 / 2 › ").strip()

    def tr(pt, en):
        return pt if language == "2" else en

    root = Path.cwd() / "sites"
    while True:
        print("\n── freeforge ──")
        print(tr(
            "Site local\n1. Criar site HTML\n2. Listar sites\n3. Editar HTML\n4. Abrir site\n"
            "\nPublicação\n5. Guia de publicação\n6. Enviar ao GitHub\n7. Conectar Cloudflare Pages\n9. Salvar ou verificar publicação\n"
            "\nOpcional\n8. [+] Configurar VPS Oracle\n10. Diagnóstico\n11. Exportar site público\n0. Sair",
            "Local site\n1. Create HTML site\n2. List sites\n3. Edit HTML\n4. Open site\n"
            "\nPublish\n5. Publishing guide\n6. Push to GitHub\n7. Connect Cloudflare Pages\n9. Save or check deployment\n"
            "\nOptional\n8. [+] Set up Oracle VPS\n10. Doctor\n11. Export public site\n0. Exit",
        ))
        choice = input("› ").strip()
        try:
            if choice == "0":
                return
            if choice in ("8", "+"):
                mode = input(tr("1. Novo projeto (padrão) / 2. Site existente › ",
                                "1. New project (default) / 2. Existing site › ")).strip()
                if mode not in ("", "1", "2"):
                    continue
                existing = select_site(root, tr) if mode == "2" else None
                if mode == "2" and existing is None:
                    continue
                name = input(tr("Nome do projeto › ", "Project name › ")).strip()
                if not re.fullmatch(r"[a-z](?:[a-z0-9-]{0,60}[a-z0-9])?", name):
                    print(tr("Use até 62 caracteres. Comece com letra minúscula e termine com letra ou número.",
                             "Use up to 62 characters. Start with a lowercase letter and end with a letter or digit."))
                    continue
                print(create_stack(name, existing, tr("pt-BR", "en")) / "README.md")
            elif choice == "1":
                name = input(tr("Nome da pasta › ", "Folder name › ")).strip()
                if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", name):
                    print(tr("Use letras minúsculas, números e hífens (1–63).", "Use lowercase letters, digits and hyphens (1–63)."))
                    continue
                folder = root / name
                folder.mkdir(parents=True)
                shutil.copyfile(Path(__file__).resolve().parent / "templates/site.gitignore", folder / ".gitignore")
                shutil.copyfile(Path(__file__).resolve().with_name("LICENSE"), folder / "LICENSE")
                page = folder / "index.html"
                write_page(page, tr("Meu primeiro site", "My first website"),
                           tr("<p>Edite esta página para contar sua história.</p>",
                              "<p>Edit this page to tell your story.</p>"), tr("pt-BR", "en"))
                instructions = tr(
                    "Abra index.html no navegador. Para publicar, use a opção 11 e envie somente a pasta exportada pelo Cloudflare Pages Direct Upload.",
                    "Open index.html in your browser. To publish, use option 11 and upload only the exported folder via Cloudflare Pages Direct Upload.",
                )
                license_note = tr("O modelo do freeforge usa a licença MIT. Consulte [LICENSE](LICENSE).",
                                  "The freeforge starter template is MIT-licensed. See [LICENSE](LICENSE).")
                (folder / "README.md").write_text(
                    f"# {name}\n\n{instructions}\n\n{PAGES_DASHBOARD}\n\n{license_note}\n", encoding="utf-8",
                )
                print(page)
            elif choice in ("2", "3", "4", "6", "7", "9", "11"):
                page = select_site(root, tr, list_only=choice == "2")
                if page is None:
                    continue
                if choice == "11":
                    public_export(page, tr)
                elif choice == "9":
                    published_site(page, tr)
                elif choice == "7":
                    connect_pages(page, tr)
                elif choice == "6":
                    publish_site(page.parent, tr)
                elif choice == "3":
                    editor = os.environ.get("EDITOR")
                    command = shlex.split(editor) if editor else ["notepad" if os.name == "nt" else "vi"]
                    subprocess.run([*command, str(page)], check=False)
                else:
                    with preview_server(page) as server:
                        url = f"http://127.0.0.1:{server.server_port}/"
                        print(url)
                        webbrowser.open(url)
                        input(tr("Enter para parar a prévia › ", "Enter to stop preview › "))
            elif choice == "10":
                doctor(tr)
            elif choice == "5":
                print_publishing_guide(tr)
            else:
                print(tr("Escolha uma opção de 0 a 11.", "Choose an option from 0 to 11."))
        except (subprocess.CalledProcessError, ValueError):
            print(tr("Confira o erro, a identidade Git e o login com gh auth login.",
                     "Check the error, your Git identity and your login with gh auth login."))
        except FileExistsError:
            print(tr("Essa pasta já existe.", "That folder already exists."))
        except OSError as error:
            print(tr("Falha ao acessar o arquivo ou programa.", "Could not access the file or application."), error.filename)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
