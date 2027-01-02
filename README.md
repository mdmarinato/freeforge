# freeforge

Create, preview and publish a static site or lightweight web app. Freeforge is free to use. Hosting, domains and optional VPS resources may cost extra.

**[Open the guide](https://freeforge.mdmarinato.workers.dev/)** · **[Download 1.0.9](https://github.com/mdmarinato/freeforge/releases/download/v1.0.9/freeforge-1.0.9.zip)** · [Release notes](https://github.com/mdmarinato/freeforge/releases/tag/v1.0.9) · [Install and verify](guides/install.md) · [SHA-256](https://github.com/mdmarinato/freeforge/releases/download/v1.0.9/SHA256SUMS.txt)

[![Build and tests](https://github.com/mdmarinato/freeforge/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/mdmarinato/freeforge/actions/workflows/check.yml)
[![Latest release](https://img.shields.io/github/v/release/mdmarinato/freeforge?label=version)](https://github.com/mdmarinato/freeforge/releases/latest)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[![Freeforge guide with site creation, publication and optional VPS](guides/screens/freeforge.png)](https://freeforge.mdmarinato.workers.dev/)

## Quick start

Extract the ZIP and run `python3 freeforge.py` or `py freeforge.py` on Windows. Choose your language, select **1** to create a site and **4** to preview it in your browser.

## Guides

| Task | Documentation |
| --- | --- |
| Publish a static site | [Cloudflare Pages or GitHub Pages](guides/publish.md) |
| Add an optional backend | [Oracle capacity](guides/stack.md#oracle-always-free-capacity) · [Choose a tunnel](guides/stack.md#choose-a-tunnel) · [Deploy](guides/stack.md#deploy-and-verify-from-your-computer) |
| Check a deployment | [Health checks](guides/stack.md#verify-the-deployment) · [Maintenance access](guides/maintenance-access.md) |
| Troubleshoot | [VPS outages](guides/stack.md#diagnose-an-intermittent-vps-outage) · [Failed Workers builds](guides/publish.md#workers-builds-fails-while-the-site-is-online) |

Keep credentials, private configuration and user data outside the public site.

## Development

[All documentation](guides/README.md) · [Build and test](guides/build.md) · [Changelog](CHANGELOG.md) · [Roadmap](guides/roadmap.md) · [Contributing](.github/CONTRIBUTING.md)

## Support and security

[Report a bug](https://github.com/mdmarinato/freeforge/issues/new?template=bug_report.md) · [Security and privacy](.github/SECURITY.md)

## Credits and license

By [mdmarinato](https://github.com/mdmarinato). Licensed under [MIT](LICENSE). See [template reuse and attribution](guides/stack.md#template-license).
