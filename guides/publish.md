# Publish a static site

Run `python3 freeforge.py` from the source directory.

Choose **1** to create a site. Edit `sites/<name>/index.html` or use **3** to open it in your editor. Choose **4** to preview it in your browser.

| To publish with | Use |
| --- | --- |
| Cloudflare Pages Direct Upload | **5** for instructions, then upload the site folder. |
| Cloudflare Pages from GitHub | **6** to push the site files, then **7** to connect the repository and check the deployment. Option **6** requires Git, GitHub CLI and `gh auth login`. |
| GitHub Pages | **6** to push, then **5** for the GitHub Pages instructions. |

Option **6** previews the files changed in the site folder and respects its Git ignore rules. Use **9** to save a deployment URL locally and compare the published HTML and directly linked local assets. This includes every local image in an `img` or `source` element’s `srcset` and the `poster` image of a video. External URLs and inline data URLs are skipped.

## Workers Builds fails while the site is online

Workers Builds checks a Git revision. The public site and `/oracle-health` are served by the last successful Worker deployment, which can also come from a manual Wrangler deploy.

The [Circuit2DSP deployment](https://github.com/mdmarinato/freeforge/pull/20) is one example. A manual deployment served both Studio URLs even though a separate build check failed. Verify the active deployment before changing the tunnel.

1. Open the failing **Workers Builds: freeforge** check on GitHub. In Cloudflare, open the build log and identify the first error and the command that produced it.
2. Compare **Settings → Build** with the repository. The root directory must contain `wrangler.jsonc`, and the Worker name is `freeforge`. The Worker serves the committed `docs/` directory.
3. Run `npx wrangler@4 deploy --dry-run` from the repository root to check local bundling. Use `python3 scripts/check_live.py` to verify the deployed Worker and tunnel separately.

[Cloudflare build troubleshooting](https://developers.cloudflare.com/workers/ci-cd/builds/troubleshoot/)
