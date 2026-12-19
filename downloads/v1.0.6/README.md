# freeforge 1.0.6

**[Download freeforge 1.0.6](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/freeforge-1.0.6.zip)** · [SHA-256 checksums](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/SHA256SUMS.txt) · [Install and verify](https://github.com/mdmarinato/freeforge/blob/main/guides/install.md) · [Publish a site](https://github.com/mdmarinato/freeforge/blob/main/guides/publish.md) · [Build and test](https://github.com/mdmarinato/freeforge/blob/main/guides/build.md)

## Quick start

1. Check the SHA-256 digest before extracting the package. Open a terminal in the extracted folder and run `python3 freeforge.py` or `py freeforge.py` on Windows. Choose English or Brazilian Portuguese.
2. For local guide development, run `npm run preview` to rebuild the developer guide before serving it locally.
3. Check the [public guide](https://freeforge.mdmarinato.workers.dev/), Worker and Oracle tunnel with `python3 scripts/check_live.py`. The hosted monitor runs on a 15-minute schedule.

## Hosting and verification

The hosted Worker supports the Circuit2DSP domain and preserves potentiometer settings during analysis and export. Existing deployments need no changes to use the local CLI.

Release checks covered rendering, project creation, Worker routes and package integrity on Linux.

[Tar archive](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/freeforge-1.0.6.tar.gz) · [Changelog](https://github.com/mdmarinato/freeforge/blob/main/CHANGELOG.md)
