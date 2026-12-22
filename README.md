# Freeforge

A free toolkit for building, testing and publishing static websites and lightweight web applications — with free hosting options and optional VPS deployment.

**[Open the guide](https://freeforge.mdmarinato.workers.dev/)** · **[Download 1.0.7](https://github.com/mdmarinato/freeforge/releases/download/v1.0.7/freeforge-1.0.7.zip)** · [Release notes](https://github.com/mdmarinato/freeforge/releases/tag/v1.0.7) · [Install and verify](guides/install.md) · [SHA-256](https://github.com/mdmarinato/freeforge/releases/download/v1.0.7/SHA256SUMS.txt)

[![Build and tests](https://github.com/mdmarinato/freeforge/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/mdmarinato/freeforge/actions/workflows/check.yml)
[![Latest release](https://img.shields.io/github/v/release/mdmarinato/freeforge?label=version)](https://github.com/mdmarinato/freeforge/releases/latest)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

Create a website locally, preview it, validate the output and deploy it to free static hosting or your own VPS. Freeforge itself has no license or subscription fee. Hosting providers, domains, VPS resources and optional third-party services may still have their own costs.

[![Freeforge guide with site creation, publication and optional VPS](guides/screens/freeforge.png)](https://freeforge.mdmarinato.workers.dev/)

## Quick start

Extract the ZIP and run `python3 freeforge.py` or `py freeforge.py` on Windows. Choose your language, then select **1** to create a site.

## Guides

| Task | Documentation |
| --- | --- |
| Create, preview and publish a site | [Publishing options](guides/publish.md) |
| Deploy using free hosting services | [Cloudflare Pages and GitHub Pages](guides/publish.md) |
| Add an optional backend or VPS | [Oracle, Tunnel and Workers](guides/stack.md) |
| Verify and maintain a deployment | [Health checks and troubleshooting](guides/stack.md) · [Maintenance access](guides/maintenance-access.md) |

Keep credentials, private configuration and user data outside the public site.

## Development

[All documentation](guides/README.md) · [Build and test](guides/build.md) · [Changelog](CHANGELOG.md) · [Roadmap](guides/roadmap.md) · [Contributing](.github/CONTRIBUTING.md)

## Support and security

[Report a bug](https://github.com/mdmarinato/freeforge/issues/new?template=bug_report.md) · [Security and privacy](.github/SECURITY.md)

## Credits and license

By [mdmarinato](https://github.com/mdmarinato). Licensed under [MIT](LICENSE). See [template reuse and attribution](guides/stack.md#template-license).
