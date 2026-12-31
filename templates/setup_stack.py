"""Configure and test a generated freeforge stack with Python 3."""
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def check_health(url, tr):
    with build_opener(NoRedirect).open(url, timeout=5) as response:
        body = response.read(65)
        if response.status != 200 or len(body) > 64 or body.strip() != b"freeforge-ok":
            raise ValueError(tr("Resposta inesperada. Confira a rota e o serviço na VPS.", "Unexpected response. Check the route and VPS service."))
    print("OK — HTTP 200, freeforge-ok")


def endpoint(route, tr):
    base = input(tr("URL HTTPS pública › ", "Public HTTPS URL › ")).strip().rstrip("/")
    parts = urlsplit(base)
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None
            or parts.query or parts.fragment or parts.path not in ("", route)):
        raise ValueError(tr("Informe a URL HTTPS do serviço ou o endpoint completo.", "Enter the HTTPS service URL or full endpoint."))
    return base if parts.path else base + route


def main():
    language = input("Language: 1. English (default) / 2. Português (Brasil) › ").strip()
    while language not in ("", "1", "2"):
        language = input("1 / 2 › ").strip()

    def tr(pt, en):
        return pt if language == "2" else en

    config = Path(__file__).resolve().with_name("wrangler.jsonc")
    while True:
        print(tr("\n1. Testar serviço local (na VPS)\n2. Testar túnel e configurar Worker (no computador)"
              "\n3. Testar Worker publicado\n0. Sair",
                 "\n1. Test local service (on VPS)\n2. Test tunnel and configure Worker (on computer)\n3. Test deployed Worker\n0. Exit"))
        choice = input("› ").strip()
        try:
            if choice == "0":
                return
            if choice == "1":
                check_health("http://127.0.0.1:8000/health", tr)
            elif choice == "2":
                url = endpoint("/health", tr)
                check_health(url, tr)
                settings = json.loads(config.read_text(encoding="utf-8"))
                settings.setdefault("vars", {})["ORACLE_HEALTH_URL"] = url
                temp = config.with_suffix(".tmp")
                temp.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
                temp.replace(config)
                print(tr("Worker configurado. Na pasta do projeto, rode npx wrangler@4.177.0 deploy.", "Worker configured. Run npx wrangler@4.177.0 deploy in the project folder."))
            elif choice == "3":
                check_health(endpoint("/oracle-health", tr), tr)
            else:
                print(tr("Escolha 0, 1, 2 ou 3.", "Choose 0, 1, 2 or 3."))
        except (OSError, ValueError) as error:
            print(tr("Falha:", "Error:"), error)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
