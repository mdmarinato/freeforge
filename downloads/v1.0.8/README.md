# freeforge 1.0.8

The post-publish checker now verifies local responsive image candidates and video posters. Both Circuit2DSP Studio routes forward the selected part recognition mode through the bundled Worker. Existing deployments require a separate update.

[ZIP](https://github.com/mdmarinato/freeforge/releases/download/v1.0.8/freeforge-1.0.8.zip) · [tar.gz](https://github.com/mdmarinato/freeforge/releases/download/v1.0.8/freeforge-1.0.8.tar.gz) · [SHA-256](https://github.com/mdmarinato/freeforge/releases/download/v1.0.8/SHA256SUMS.txt) · [Install and verify](https://github.com/mdmarinato/freeforge/blob/v1.0.8/guides/install.md)

## First site

1. Verify the archive, extract it and open a terminal in the extracted folder.
2. Run `python3 freeforge.py` or `py freeforge.py` on Windows. Choose **1** after selecting a language.
3. Edit `sites/<name>/index.html`. Choose **4** to preview, then **5** for [publishing instructions](https://github.com/mdmarinato/freeforge/blob/v1.0.8/guides/publish.md).

## Hosting

The bundled Worker sets `Cache-Control: no-store` on Circuit2DSP upload responses and gateway errors. Existing deployments stay unchanged until you deploy the updated Worker. Back up custom templates and compare your configuration before updating.

[Public guide](https://freeforge.mdmarinato.workers.dev/) · [Build and test](https://github.com/mdmarinato/freeforge/blob/v1.0.8/guides/build.md) · [Live checks](https://github.com/mdmarinato/freeforge/blob/v1.0.8/guides/build.md#public-checks) · [Changelog](https://github.com/mdmarinato/freeforge/blob/v1.0.8/CHANGELOG.md)

## Credits and reuse

freeforge and its starter templates by [mdmarinato](https://github.com/mdmarinato). Keep the MIT notice with copies or substantial portions of the templates. Third-party assets retain their own terms.

[Tagged source](https://github.com/mdmarinato/freeforge/tree/v1.0.8) · [MIT license](https://github.com/mdmarinato/freeforge/blob/v1.0.8/LICENSE) · [Template terms](https://github.com/mdmarinato/freeforge/blob/v1.0.8/guides/stack.md#template-license) · [Security reports](https://github.com/mdmarinato/freeforge/blob/main/.github/SECURITY.md)
