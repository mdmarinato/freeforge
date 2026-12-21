# Contributing to freeforge

[Developer setup](../guides/build.md) · [CI checks](workflows/check.yml) · [Security reports](SECURITY.md) · [License](../LICENSE)

For documentation changes, stage new files and run `python3 scripts/check_docs.py` and `git diff --cached --check` from the repository root.

Describe the behavior, reproduction steps and testing in the pull request. Keep the CLI prompts in English and Brazilian Portuguese. Use synthetic project names and remove credentials, account details and private paths from examples.

Follow [Build and test](../guides/build.md). Include a regression test for behavior changes. Keep generated workspaces out of Git. Edit the public guide at its source and include the regenerated files under `docs/`. The homepage and guide are deployed separately.

## Start a development branch

Use a clean checkout. Keep any work in progress on its own branch. Replace `feature/my-change` with a short name for the change.

```sh
git status --short
git fetch origin main
git switch --no-track -c feature/my-change origin/main
```

Follow the developer setup linked above. Use the repository's `.editorconfig` and keep formatting changes limited to the files you edit. Before opening a pull request, run the relevant tests and check the staged changes with `git diff --cached --check`.

## Publish a release

1. Update `package.json`, the README links, [installation instructions](../guides/install.md), [changelog](../CHANGELOG.md) and `downloads/vX.Y.Z/README.md`. Use absolute links to the tagged source, MIT license, template terms and current security policy. Refresh the README screenshot from the rebuilt guide when its layout changes.
2. Run the checks and merge the reviewed change. Confirm that both the main build and the live checks pass. Tag the tested main commit with the matching `vX.Y.Z` and push that tag.
3. The [release workflow](workflows/release.yml) repeats the checks, builds both packages from the tag, verifies their contents and publishes the files with SHA-256 hashes.
4. Download the published assets into an empty directory with `gh release download vX.Y.Z`. Run `sha256sum -c SHA256SUMS.txt` and save the verified checksum file next to the release notes in a follow-up pull request. Keep published tags and assets immutable.

Keep the first release and the latest stable release public. After verifying a new release, move the previous stable release to drafts. Preserve the tags, assets and changelog. Replace links to archived downloads with links to the corresponding source tags.
