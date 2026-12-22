# freeforge 1.0.7

Choose English or Brazilian Portuguese before creating a site. The starter page, its language tag and the generated instructions now follow that choice.

[ZIP](https://github.com/mdmarinato/freeforge/releases/download/v1.0.7/freeforge-1.0.7.zip) · [tar.gz](https://github.com/mdmarinato/freeforge/releases/download/v1.0.7/freeforge-1.0.7.tar.gz) · [SHA-256](https://github.com/mdmarinato/freeforge/releases/download/v1.0.7/SHA256SUMS.txt) · [Install and verify](https://github.com/mdmarinato/freeforge/blob/v1.0.7/guides/install.md)

## First site

1. Verify the archive, extract it and open a terminal in the extracted folder.
2. Run `python3 freeforge.py` or `py freeforge.py` on Windows. Choose **1** after selecting a language.
3. Edit `sites/<name>/index.html`. Choose **4** to preview, then **5** for [publishing instructions](https://github.com/mdmarinato/freeforge/blob/v1.0.7/guides/publish.md).

## Hosting

The bundled Worker sets `Cache-Control: no-store` on Circuit2DSP upload responses and gateway errors. Existing deployments stay unchanged until you deploy the updated Worker. Back up custom templates and compare your configuration before updating.

[Public guide](https://freeforge.mdmarinato.workers.dev/) · [Build and test](https://github.com/mdmarinato/freeforge/blob/v1.0.7/guides/build.md) · [Live checks](https://github.com/mdmarinato/freeforge/blob/v1.0.7/guides/build.md#public-checks) · [Changelog](https://github.com/mdmarinato/freeforge/blob/v1.0.7/CHANGELOG.md)

## Credits and reuse

freeforge and its starter templates by [mdmarinato](https://github.com/mdmarinato). Keep the MIT notice with copies or substantial portions of the templates. Third-party assets retain their own terms.

[Tagged source](https://github.com/mdmarinato/freeforge/tree/v1.0.7) · [MIT license](https://github.com/mdmarinato/freeforge/blob/v1.0.7/LICENSE) · [Template terms](https://github.com/mdmarinato/freeforge/blob/v1.0.7/guides/stack.md#template-license) · [Security reports](https://github.com/mdmarinato/freeforge/blob/main/.github/SECURITY.md)
