# freeforge 1.0.9

This release hardens local publishing, improves the HTTP preview and asset verification, and makes new optional VPS stacks independent of the bundled production proxy. Existing deployments are not modified.

[ZIP](https://github.com/mdmarinato/freeforge/releases/download/v1.0.9/freeforge-1.0.9.zip) · [tar.gz](https://github.com/mdmarinato/freeforge/releases/download/v1.0.9/freeforge-1.0.9.tar.gz) · [SHA-256](https://github.com/mdmarinato/freeforge/releases/download/v1.0.9/SHA256SUMS.txt) · [Install and verify](https://github.com/mdmarinato/freeforge/blob/v1.0.9/guides/install.md)

## First site

1. Verify the archive, extract it and open a terminal in the extracted folder.
2. Run `python3 freeforge.py` or `py freeforge.py` on Windows. Choose **1** after selecting a language.
3. Edit `sites/<name>/index.html`. Choose **4** to preview, then **5** for [publishing instructions](https://github.com/mdmarinato/freeforge/blob/v1.0.9/guides/publish.md).

## Hosting

- Use **11** to prepare an isolated, reviewed export for Direct Upload. Common private paths and secret patterns are screened; manual review remains required.
- GitHub publishing checks working files, the Git index and reachable history before contacting GitHub. Preview is loopback-only; post-publish asset checking accepts public HTTPS endpoints and reports checked, skipped and failed assets.
- New VPS stacks use an independent health worker and localized instructions. Existing production proxy routes and configuration are unchanged. Back up custom templates and review your configuration before updating.
- Use the dependency diagnostic and pinned Wrangler dry run to check prerequisites without deployment.

[Public guide](https://freeforge.mdmarinato.workers.dev/) · [Build and test](https://github.com/mdmarinato/freeforge/blob/v1.0.9/guides/build.md) · [Live checks](https://github.com/mdmarinato/freeforge/blob/v1.0.9/guides/build.md#public-checks) · [Changelog](https://github.com/mdmarinato/freeforge/blob/v1.0.9/CHANGELOG.md)

## Credits and reuse

freeforge and its starter templates by [mdmarinato](https://github.com/mdmarinato). Keep the MIT notice with copies or substantial portions of the templates. Third-party assets retain their own terms.

[Tagged source](https://github.com/mdmarinato/freeforge/tree/v1.0.9) · [MIT license](https://github.com/mdmarinato/freeforge/blob/v1.0.9/LICENSE) · [Template terms](https://github.com/mdmarinato/freeforge/blob/v1.0.9/guides/stack.md#template-license) · [Security reports](https://github.com/mdmarinato/freeforge/blob/main/.github/SECURITY.md)
