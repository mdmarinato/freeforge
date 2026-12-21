# freeforge

[![Build and tests](https://github.com/mdmarinato/freeforge/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/mdmarinato/freeforge/actions/workflows/check.yml)
[![Latest stable release](https://img.shields.io/github/v/release/mdmarinato/freeforge?label=version)](https://github.com/mdmarinato/freeforge/releases/latest)
[![Project license, MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Public guide and VPS](https://github.com/mdmarinato/freeforge/actions/workflows/live.yml/badge.svg?branch=main)](https://github.com/mdmarinato/freeforge/actions/workflows/live.yml)

Create an HTML site with Python, preview it locally and publish it on Cloudflare Pages or GitHub Pages. Add an Oracle VPS through Cloudflare Workers and Tunnel when you need a backend.

[Quick start](#quick-start) · [Guides](guides/README.md) · [Developer setup](guides/build.md) · [Contribute](.github/CONTRIBUTING.md) · [Security](.github/SECURITY.md)

**[Open the freeforge guide](https://freeforge.mdmarinato.workers.dev/)** · **[Download freeforge 1.0.6](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/freeforge-1.0.6.zip)**

[Install and verify](guides/install.md) · [SHA-256](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/SHA256SUMS.txt)

## Quick start

1. Extract the download. Open a terminal in the extracted folder and run `python3 freeforge.py` or `py freeforge.py` on Windows.
2. Press Enter for English or choose **2** for Brazilian Portuguese. Choose **1** to create a site.
3. Edit `sites/<name>/index.html`, choose **4** to preview it and **5** for publishing instructions.

[![freeforge guide with steps for creating a site, publishing it and adding an optional Oracle VPS](guides/screens/freeforge.png)](https://freeforge.mdmarinato.workers.dev/)

## Guides

| Task | Guide |
| --- | --- |
| Publish a site | [Cloudflare Pages and GitHub Pages](guides/publish.md) |
| Add a backend | [Oracle, Tunnel and Workers](guides/stack.md) · [Maintenance access](guides/maintenance-access.md) |
| Check a deployment | [Verification](guides/stack.md#verify-the-deployment) · [Troubleshooting](guides/stack.md#diagnose-an-intermittent-vps-outage) |

Review the publishing directory before deployment. Keep credentials and private files outside the public site.

## Development

[Start a development branch](.github/CONTRIBUTING.md#start-a-development-branch) from the latest `main`. Keep generated sites and credentials outside the repository.

Run `npm test` for the guide and Worker. Run `python3 -m unittest discover -s test` for the CLI. Edit [site.json](site.json) and [src/](src/), then rebuild the guide with `npm run pages`.

[Build and test](guides/build.md) · [Changelog](CHANGELOG.md) · [Roadmap](guides/roadmap.md)

[Current release 1.0.6](https://github.com/mdmarinato/freeforge/releases/tag/v1.0.6) · [Downloads and earlier versions](downloads/README.md)

## Support and security

[Report a bug](https://github.com/mdmarinato/freeforge/issues/new?template=bug_report.md) · [Contribute](.github/CONTRIBUTING.md) · [Security and privacy](.github/SECURITY.md)

## Attribution and use

freeforge and its starter templates are maintained by [mdmarinato](https://github.com/mdmarinato) under the [MIT license](LICENSE). [Template reuse and attribution](guides/stack.md#template-license)
