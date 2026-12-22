# freeforge 1.0.6

Create a static site locally with Python. Choose English or Brazilian Portuguese and preview the result before publishing.

**Archived release notes.** The original 1.0.6 packaged assets are no longer available. The source tag and the historical checksums remain; those checksums do not verify automatically generated source snapshots. For current packaged downloads, see [stable 1.0.7](https://github.com/mdmarinato/freeforge/releases/tag/v1.0.7).

[Tagged source](https://github.com/mdmarinato/freeforge/tree/v1.0.6) · [Historical SHA-256](SHA256SUMS.txt) · [Install and verify](https://github.com/mdmarinato/freeforge/blob/v1.0.6/guides/install.md)

## First site

1. Verify the archive, extract it and open a terminal in the extracted folder.
2. Run `python3 freeforge.py` or `py freeforge.py` on Windows. Choose **1** after selecting a language.
3. Edit `sites/<name>/index.html`. Choose **4** to preview, then **5** for [publishing instructions](https://github.com/mdmarinato/freeforge/blob/v1.0.6/guides/publish.md).

## Hosting

The Worker supports the Circuit2DSP domain and preserves potentiometer settings during analysis and export. The local CLI requires no deployment changes. Linux checks covered rendering, project creation, Worker routes and package integrity.

[Public guide](https://freeforge.mdmarinato.workers.dev/) · [Build and test](https://github.com/mdmarinato/freeforge/blob/v1.0.6/guides/build.md) · [Live checks](https://github.com/mdmarinato/freeforge/blob/v1.0.6/guides/build.md#public-checks) · [Changelog](https://github.com/mdmarinato/freeforge/blob/v1.0.6/CHANGELOG.md)

## Credits and reuse

freeforge and its starter templates by [mdmarinato](https://github.com/mdmarinato). Keep the MIT notice with copies or substantial portions of the templates. Third-party assets retain their own terms.

[Tagged source](https://github.com/mdmarinato/freeforge/tree/v1.0.6) · [MIT license](https://github.com/mdmarinato/freeforge/blob/v1.0.6/LICENSE) · [Template terms](https://github.com/mdmarinato/freeforge/blob/v1.0.6/guides/stack.md#template-license) · [Security reports](https://github.com/mdmarinato/freeforge/blob/main/.github/SECURITY.md)
