"""Verify the public guide and health endpoints of the freeforge demo."""

import json
import subprocess
import sys
from pathlib import Path


def main():
    config = Path(__file__).resolve().parents[1] / "wrangler.jsonc"
    settings = json.loads(config.read_text(encoding="utf-8"))
    endpoints = {
        "Guide": "https://freeforge.mdmarinato.workers.dev/",
        "Tunnel": settings["vars"]["ORACLE_HEALTH_URL"],
        "Worker": "https://freeforge.mdmarinato.workers.dev/oracle-health",
    }
    failures = set()
    for label, url in endpoints.items():
        try:
            result = subprocess.run(
                ["curl", "--silent", "--show-error", "--max-time", "10", "--max-filesize", "1048576",
                 "--write-out", "\n%{http_code}", url],
                capture_output=True, check=True,
            )
            body, _, status = result.stdout.rpartition(b"\n")
            if label == "Guide":
                marker = b"<title>Publish your site with freeforge</title>"
                valid = marker in body
            else:
                marker = b"freeforge-ok"
                valid = body.strip() == marker
            if status != b"200" or not valid:
                raise ValueError(f"HTTP {status.decode()}. Expected HTTP 200 and {marker.decode()}.")
            print(f"{label}: HTTP 200, {marker.decode()} ({url})")
        except subprocess.CalledProcessError as error:
            print(f"{label}: {error.stderr.decode(errors='replace').strip()} ({url})", file=sys.stderr)
            failures.add(label)
        except (OSError, ValueError) as error:
            print(f"{label}: {error} ({url})", file=sys.stderr)
            failures.add(label)
    if "Guide" in failures:
        print("Check the static assets and Worker deployment.", file=sys.stderr)
    if "Tunnel" in failures:
        print("Check the VM health service, DNS and tunnel connector.", file=sys.stderr)
    elif "Worker" in failures:
        print("The tunnel replied. Check the Worker route and ORACLE_HEALTH_URL.", file=sys.stderr)
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
