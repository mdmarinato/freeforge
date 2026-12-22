# Install and verify freeforge

[Home](../README.md) · [Documentation](README.md)

## Verify the download

From [release 1.0.7](https://github.com/mdmarinato/freeforge/releases/tag/v1.0.7), save `SHA256SUMS.txt` and either `freeforge-1.0.7.zip` or `freeforge-1.0.7.tar.gz`. The hashes cover the named packages. GitHub generates separate source snapshots.

- Linux with GNU coreutils — run `sha256sum --ignore-missing -c SHA256SUMS.txt` and confirm the downloaded filename reports `OK`.
- macOS — run `shasum -a 256 freeforge-1.0.7.zip`.
- Windows PowerShell — run `Get-FileHash freeforge-1.0.7.zip -Algorithm SHA256`.

Use the filename you downloaded. Compare its hash with the matching line in the checksum file. Stop if it differs. Use the [published manifest](https://github.com/mdmarinato/freeforge/releases/download/v1.0.7/SHA256SUMS.txt) for this version.

## Start locally

Extract the archive into a writable location. Keep the folder intact so Python can find the templates, Worker and license. From the extracted folder run `python3 freeforge.py` on Linux or macOS or `py freeforge.py` on Windows. The menu uses the Python standard library. [Get Python](https://www.python.org/downloads/).

Press Enter for English or **2** for Brazilian Portuguese. Choose **1** to create a site, **4** to preview it or **0** to exit. No hosting account is needed for a local preview.

### Create your first site

1. Run the command above, press Enter for English, choose **1**, and enter `hello` as the folder name. Use a name that does not already exist.
2. The tool prints the path to `sites/hello/index.html` and creates `README.md` and `LICENSE` in the same folder.
3. Choose **4** and select `hello`. The starter page opens with the title **My first website**. No hosting account or upload is needed to preview it.

When the site is ready, follow the [publishing guide](publish.md) for Cloudflare Pages or GitHub Pages.

## Upgrade an existing workspace

Keep a backup of `sites/`, `stacks/` and `.freeforge/`. Extract the new version into a separate directory. To reuse existing projects, start the new script by absolute path from your original working directory. Confirm **2** lists your sites before publishing.

[Publish a site](publish.md) · [Optional VPS](stack.md) · [Developer setup](build.md)
