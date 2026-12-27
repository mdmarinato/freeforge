"""freeforge local site manager and publishing guide."""
import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import webbrowser
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin, urlsplit
from urllib.request import urlopen

PAGES_DASHBOARD = "https://dash.cloudflare.com/?to=/:account/workers-and-pages"
GITHUB_PAGES_GUIDE = "https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site"


def print_publishing_guide(tr):
    print(tr(
        "Cloudflare Pages: escolha Direct Upload e envie a pasta em sites/ que contém index.html.",
        "Cloudflare Pages: choose Direct Upload and upload the folder in sites/ containing index.html.",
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

    owner = run("gh", "api", "user", "--jq", ".login", capture=True).strip()
    repository = f"{owner}/{folder.name}"
    url = f"https://github.com/{repository}"
    if not (folder / ".git").exists():
        run("git", "init", "-b", "main")
    root = Path(run("git", "rev-parse", "--show-toplevel", capture=True).strip())
    if root.resolve() != folder.resolve():
        raise ValueError("Git root")
    remotes = run("git", "remote", capture=True).splitlines()
    if "origin" in remotes:
        target = run("git", "remote", "get-url", "--push", "origin", capture=True).strip()
        if target not in (url, url + ".git", f"git@github.com:{repository}.git"):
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
        if run("git", "diff", "--cached", "--name-only", capture=True):
            run("git", "commit", "-m", "Update freeforge site")
    if "origin" not in remotes:
        run("gh", "repo", "create", repository, "--public", "--source=.", "--remote=origin")
    run("git", "push", "origin", "HEAD:main")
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
        saved = json.loads(path.read_text(encoding="utf-8"))
        print(saved["provider"], saved["url"])
        if not input(tr("Enter para verificar ou digite 1 para editar › ",
                        "Enter to check or type 1 to edit › ")).strip():
            check_deployment(page, saved["url"], tr)
            return
    choice = input("1. Cloudflare Pages / 2. GitHub Pages › ").strip()
    if choice not in ("1", "2"):
        return
    url = input(tr("URL pública HTTPS › ", "Public HTTPS URL › ")).strip()
    parts = urlsplit(url)
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None
            or parts.query or parts.fragment or any(character.isspace() for character in url)):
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

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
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


def check_assets(page, html, public_url, tr):
    parser = PageAssets()
    parser.feed(html.decode("utf-8-sig", errors="replace"))
    root = page.parent.resolve()
    failed = False
    for source in parser.sources:
        parts = urlsplit(source)
        if parts.scheme or parts.netloc or not parts.path or source.startswith("//"):
            continue
        local = (root / unquote(parts.path).lstrip("/")).resolve()
        if not local.is_relative_to(root):
            continue
        target = urldefrag(urljoin(public_url, source))[0]
        try:
            expected = local.read_bytes()
            with urlopen(target, timeout=15) as response:
                if response.status == 200 and response.read(len(expected) + 1) == expected:
                    continue
        except (OSError, ValueError):
            pass
        print(tr("Recurso ausente ou diferente", "Missing or different asset"), source)
        failed = True
    return not failed


def check_deployment(page, url, tr):
    expected = page.read_bytes()
    try:
        with urlopen(url, timeout=15) as response:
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
    shutil.copyfile(source / "src/worker.mjs", folder / "worker.mjs")
    config = json.loads((source / "wrangler.jsonc").read_text(encoding="utf-8"))
    config.update(name=name, main="worker.mjs", vars={"ORACLE_HEALTH_URL": ""})
    config.pop("routes", None)
    config.pop("previews", None)
    config["assets"].update(directory="./public", run_worker_first=["/oracle-health", "/circuit2vult", "/circuit2vult/*"])
    (folder / "wrangler.jsonc").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    guide = (source / "guides/stack.md").read_text(encoding="utf-8")
    (folder / "README.md").write_text(guide.replace("(../LICENSE)", "(LICENSE)"), encoding="utf-8")
    shutil.copyfile(source / "LICENSE", folder / "LICENSE")
    if existing:
        with (folder / "README.md").open("a", encoding="utf-8") as guide:
            guide.write(
                f"\n## Connect your existing site ({existing.parent.name})\n\n"
                "Keep it on its current host. Deploy this Worker separately and verify its health route. "
                "Add a link to the full Worker URL ending in /oracle-health to your existing index.html "
                "and publish that change through your current provider. "
                "The Worker's own landing page also links to the health route.\n"
            )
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
            "\nOpcional\n8. [+] Configurar VPS Oracle\n0. Sair",
            "Local site\n1. Create HTML site\n2. List sites\n3. Edit HTML\n4. Open site\n"
            "\nPublish\n5. Publishing guide\n6. Push to GitHub\n7. Connect Cloudflare Pages\n9. Save or check deployment\n"
            "\nOptional\n8. [+] Set up Oracle VPS\n0. Exit",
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
                shutil.copyfile(Path(__file__).resolve().with_name("LICENSE"), folder / "LICENSE")
                page = folder / "index.html"
                write_page(page, tr("Meu primeiro site", "My first website"),
                           tr("<p>Edite esta página para contar sua história.</p>",
                              "<p>Edit this page to tell your story.</p>"), tr("pt-BR", "en"))
                instructions = tr(
                    "Abra index.html no navegador. Para publicar, envie esta pasta pelo Cloudflare Pages Direct Upload.",
                    "Open index.html in your browser. To publish, upload this folder using Cloudflare Pages Direct Upload.",
                )
                license_note = tr("O modelo do freeforge usa a licença MIT. Consulte [LICENSE](LICENSE).",
                                  "The freeforge starter template is MIT-licensed. See [LICENSE](LICENSE).")
                (folder / "README.md").write_text(
                    f"# {name}\n\n{instructions}\n\n{PAGES_DASHBOARD}\n\n{license_note}\n", encoding="utf-8",
                )
                print(page)
            elif choice in ("2", "3", "4", "6", "7", "9"):
                page = select_site(root, tr, list_only=choice == "2")
                if page is None:
                    continue
                if choice == "9":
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
                    print(page.as_uri())
                    webbrowser.open(page.as_uri())
            elif choice == "5":
                print_publishing_guide(tr)
            else:
                print(tr("Escolha uma opção de 0 a 9.", "Choose an option from 0 to 9."))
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
