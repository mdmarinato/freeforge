"""Guia interativo do FreeForge para GitHub Pages."""
import re


def main():
    repo = None
    confirmed = False
    while True:
        print("\n╭── FreeForge · Assistente de publicação ──╮")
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


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
