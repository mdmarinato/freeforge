# freeforge

[![Build and tests](https://github.com/mdmarinato/freeforge/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/mdmarinato/freeforge/actions/workflows/check.yml)
[![Public guide and VPS](https://github.com/mdmarinato/freeforge/actions/workflows/live.yml/badge.svg?branch=main)](https://github.com/mdmarinato/freeforge/actions/workflows/live.yml)

Create an HTML site with Python, preview it locally and publish it on Cloudflare Pages or GitHub Pages. Add an Oracle VPS through Cloudflare Workers and Tunnel when you need a backend.

**[Open the freeforge guide](https://freeforge.mdmarinato.workers.dev/)** · **[Download freeforge 1.0.6](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/freeforge-1.0.6.zip)**

[Install and verify](guides/install.md) · [Publishing options](guides/publish.md) · [Build and test](guides/build.md) · [Release notes](https://github.com/mdmarinato/freeforge/releases/tag/v1.0.6)

## Quick start

1. Extract the download. Open a terminal in the extracted folder and run `python3 freeforge.py` or `py freeforge.py` on Windows.
2. Press Enter for English or choose **2** for Português do Brasil. Choose **1** to create a site.
3. Edit `sites/<name>/index.html`, choose **4** to preview it and **5** for publishing instructions.

[Publish from GitHub](guides/publish.md) · [Connect an Oracle VPS](guides/stack.md) · [Check a deployment](guides/stack.md#verify-the-deployment)

## Verify and contribute

[Changelog](CHANGELOG.md) · [Roadmap](guides/roadmap.md) · [Contributing](.github/CONTRIBUTING.md)

[Live VPS check](https://freeforge.mdmarinato.workers.dev/oracle-health) · [Troubleshooting](guides/stack.md#diagnose-an-intermittent-vps-outage) · [Maintenance access](guides/maintenance-access.md)

## Support

[Report a bug](https://github.com/mdmarinato/freeforge/issues/new) · [Security and privacy](.github/SECURITY.md) · [Documentation](guides/README.md)

## Attribution and use

freeforge and its starter templates are maintained by [mdmarinato](https://github.com/mdmarinato) under the [MIT license](LICENSE). Keep the notice when redistributing copies or substantial portions. Your content, third-party assets and hosting services retain their own terms.
