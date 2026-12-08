"""FreeForge local control panel."""
import json
import os
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

LANGUAGES = {"1": "pt_BR", "2": "en_US"}
LOCALES = Path(__file__).resolve().parent / "locales"


def select_language():
    print("1. Português (Brasil)\n2. English")
    while True:
        choice = input("> ").strip()
        if choice in LANGUAGES:
            return LANGUAGES[choice]
        print("Escolha 1 ou 2 / Choose 1 or 2")


def main():
    print("FreeForge v0.0.1-beta")
    directory = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    preference = directory / "freeforge" / "language"
    try:
        language = preference.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        language = ""
    except OSError:
        print("Falha ao ler o idioma / Could not read language preference", file=sys.stderr)
        return 1

    while True:
        changed = language not in LANGUAGES.values()
        if changed:
            language = select_language()
        messages = json.loads((LOCALES / f"{language}.json").read_text(encoding="utf-8"))
        if changed:
            try:
                preference.parent.mkdir(parents=True, exist_ok=True)
                with NamedTemporaryFile(dir=preference.parent, delete=False) as temp:
                    temp.write(language.encode("ascii"))
                os.replace(temp.name, preference)
            except OSError:
                print(messages["save_error"], file=sys.stderr)
                return 1
        print(messages["menu"])
        choice = input("> ").strip()
        if choice == "0":
            return 0
        if choice == "1":
            language = ""
        else:
            print(messages["invalid"])


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (EOFError, KeyboardInterrupt):
        print()
