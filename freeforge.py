"""freeforge local site manager and publishing guide."""
import re
import subprocess
from urllib.error import URLError
from urllib.request import urlopen
import webbrowser
from pathlib import Path


def publication_guide():
    repo = None
    confirmed = False
    while True:
        print("\n╭── freeforge · Assistente de publicação ──╮")
        print("  1  Criar conta gratuita no GitHub")
        print("  2  Copiar o projeto e informar o repositório")
        print("  3  Personalizar a página")
        print("  4  Ativar o GitHub Pages")
        print("  5  Conferir a publicação")
        print("  0  Sair\n╰─────────────────────────────────────────╯")
        if repo:
            print(f"Projeto: {repo}" + (" · conferido por você" if confirmed else ""))
        choice = input("Escolha um número › ").strip()
        if choice == "0":
            return
        if choice == "1":
            print("Crie sua conta gratuita, confirme seu e-mail e volte para a opção 2."
                  "\nhttps://github.com/signup")
        elif choice == "2":
            print("Abra o link, escolha o nome de sua cópia pública e clique em Create fork."
                  "\nhttps://github.com/mdmarinato/freeforge/fork")
            value = input("Cole a URL da sua cópia (Enter para voltar) › ").strip()
            if not value:
                continue
            match = re.fullmatch(r"https://github\.com/([a-zA-Z0-9-]+)/([\w.-]+)/?", value, re.ASCII)
            if not match or match[2] in (".", ".."):
                print("Use o endereço público no formato https://github.com/usuario/projeto")
                continue
            repo = f"{match[1]}/{match[2]}"
            confirmed = False
        elif choice not in ("3", "4", "5"):
            print("Escolha uma opção de 0 a 5.")
        elif not repo:
            print("Primeiro informe sua cópia na opção 2.")
        elif choice == "3":
            print("Edite o texto entre <h1> e </h1> e os parágrafos. Salve em Commit changes."
                  f"\nhttps://github.com/{repo}/edit/main/docs/index.html")
        elif choice == "4":
            print("Em Source, escolha Deploy from a branch, selecione main e /docs e clique em Save."
                  f"\nhttps://github.com/{repo}/settings/pages")
        else:
            owner, name = repo.split("/")
            base = f"https://{owner.lower()}.github.io/"
            url = base if name.lower() == f"{owner.lower()}.github.io" else base + name + "/"
            print(f"Abra em uma janela anônima e confira o título que você escreveu.\n{url}")
            confirmed = input("Sua página apareceu? [s/N] › ").strip().lower() in ("s", "sim")
            if confirmed:
                print(f"Endereço para compartilhar: {url}")
            else:
                print(f"Confira o andamento da publicação e tente novamente.\nhttps://github.com/{repo}/actions")


def publish_site(folder, tr):
    def run(*args, capture=False):
        return subprocess.run(args, cwd=folder, check=True, text=True,
                              stdout=subprocess.PIPE if capture else None).stdout

    owner = run("gh", "api", "user", "--jq", ".login", capture=True).strip()
    repository = f"{owner}/{folder.name}"
    url = f"https://github.com/{repository}"
    print(tr("Destino público", "Public destination"), url)
    print(tr("Arquivos selecionados", "Selected files"), "index.html, README.md")
    if input(tr("Publicar? [s/N] › ", "Publish? [y/N] › ")).strip().lower() not in ("y", "s"):
        return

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
    files = ["index.html", "README.md"]
    run("git", "add", "--", *files)
    changed = run("git", "diff", "--cached", "--name-only", "--", *files, capture=True)
    if changed:
        run("git", "commit", "--only", "-m", "Update freeforge site", "--", *files)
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
    print("https://dash.cloudflare.com/?to=/:account/workers-and-pages")
    print(tr("Use main, sem framework, comando de build vazio e pasta de saída /. Publique e copie a URL de produção.",
             "Use main, no framework, an empty build command and / as output directory. Deploy and copy the production URL."))
    url = input(tr("URL https://projeto.pages.dev (Enter para voltar) › ",
                   "URL https://project.pages.dev (Enter to return) › ")).strip()
    if not url:
        return
    if not re.fullmatch(r"https://[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.pages\.dev/?", url):
        print(tr("Use a URL HTTPS de produção fornecida pelo Pages.", "Use the production HTTPS URL provided by Pages."))
        return
    expected = page.read_bytes()
    try:
        with urlopen(url, timeout=15) as response:
            matches = response.status == 200 and response.read(len(expected) + 1) == expected
    except (URLError, OSError):
        print(tr("Página indisponível. Confira o deploy e tente novamente.", "Page unavailable. Check the deployment and try again."))
        return
    if matches:
        print(tr("HTML publicado confere com o arquivo local.", "Published HTML matches the local file."), url)
    else:
        print(tr("O conteúdo recebido difere do index.html local. Confira o commit publicado.",
                 "The response differs from the local index.html. Check the deployed commit."))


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
        print(tr("1. Criar site HTML\n2. Listar sites\n3. Editar HTML\n4. Abrir site\n5. Guia de publicação\n6. Enviar site ao GitHub\n7. Conectar Cloudflare Pages\n0. Sair",
                 "1. Create HTML site\n2. List sites\n3. Edit HTML\n4. Open site\n5. Publishing guide\n6. Push site to GitHub\n7. Connect Cloudflare Pages\n0. Exit"))
        choice = input("› ").strip()
        try:
            if choice == "0":
                return
            if choice == "1":
                name = input(tr("Nome da pasta › ", "Folder name › ")).strip()
                if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", name):
                    print(tr("Use letras minúsculas, números e hífens (1–63).", "Use lowercase letters, digits and hyphens (1–63)."))
                    continue
                folder = root / name
                folder.mkdir(parents=True)
                title = "My first website"
                body = "Edit this page to tell your story."
                lang = "en"
                page = folder / "index.html"
                page.write_text(f'<!doctype html>\n<html lang="{lang}"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><main><h1>{title}</h1><p>{body}</p></main></html>\n', encoding="utf-8")
                (folder / "README.md").write_text("Open index.html in your browser. To publish, upload this folder using Cloudflare Pages Direct Upload." + "\n\nhttps://dash.cloudflare.com/?to=/:account/workers-and-pages\n", encoding="utf-8")
                print(page)
            elif choice in ("2", "3", "4", "6", "7"):
                pages = sorted(p for p in root.glob("*/index.html") if p.is_file() and not p.is_symlink() and not p.parent.is_symlink())
                if not pages:
                    print(tr("Crie seu primeiro site na opção 1.", "Create your first site with option 1."))
                    continue
                for number, page in enumerate(pages, 1):
                    print(f"{number}. {page.parent.name}")
                if choice == "2":
                    continue
                selected = input(tr("Número do site › ", "Site number › ")).strip()
                if selected not in map(str, range(1, len(pages) + 1)):
                    print(tr("Número inválido.", "Invalid number."))
                    continue
                page = pages[int(selected) - 1]
                if choice == "7":
                    connect_pages(page, tr)
                elif choice == "6":
                    publish_site(page.parent, tr)
                elif choice == "3":
                    import shlex
                    import os
                    editor = os.environ.get("EDITOR")
                    command = shlex.split(editor) if editor else ["notepad" if os.name == "nt" else "vi"]
                    subprocess.run([*command, str(page)], check=False)
                else:
                    print(page.as_uri())
                    webbrowser.open(page.as_uri())
            elif choice == "5":
                print(tr("No Cloudflare Pages, escolha Direct Upload e envie a pasta do seu site.",
                         "In Cloudflare Pages, select Direct Upload and upload your site folder."))
                print("https://dash.cloudflare.com/?to=/:account/workers-and-pages")
                if language == "2" and input("Abrir também o guia do GitHub Pages? [s/N] › ").lower() == "s":
                    publication_guide()
                elif language == "1":
                    print("For the freeforge GitHub Pages template, fork the repository, then select Settings → Pages → main → /docs.\nhttps://github.com/mdmarinato/freeforge/fork")
            else:
                print(tr("Escolha uma opção de 0 a 7.", "Choose an option from 0 to 7."))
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
