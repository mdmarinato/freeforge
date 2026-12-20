# freeforge 1.0.6

Create a static site locally with Python. Choose English or Brazilian Portuguese and preview the result before publishing.

[ZIP](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/freeforge-1.0.6.zip) · [tar.gz](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/freeforge-1.0.6.tar.gz) · [SHA-256](https://github.com/mdmarinato/freeforge/releases/download/v1.0.6/SHA256SUMS.txt) · [Install and verify](https://github.com/mdmarinato/freeforge/blob/main/guides/install.md)

## First site

1. Verify the archive, extract it and open a terminal in the extracted folder.
2. Run `python3 freeforge.py` or `py freeforge.py` on Windows. Choose **1** after selecting a language.
3. Edit `sites/<name>/index.html`. Choose **4** to preview, then **5** for [publishing instructions](https://github.com/mdmarinato/freeforge/blob/main/guides/publish.md).

## Hosting

The Worker supports the Circuit2DSP domain and preserves potentiometer settings during analysis and export. The local CLI requires no deployment changes. Linux checks covered rendering, project creation, Worker routes and package integrity.

[Public guide](https://freeforge.mdmarinato.workers.dev/) · [Build and test](https://github.com/mdmarinato/freeforge/blob/main/guides/build.md) · [Live checks](https://github.com/mdmarinato/freeforge/blob/main/guides/build.md#public-checks) · [Changelog](https://github.com/mdmarinato/freeforge/blob/main/CHANGELOG.md)
