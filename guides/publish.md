# Publish a static site

Run `python3 freeforge.py` from the source directory.

Choose **1** to create a site. Edit `sites/<name>/index.html` or use **3** to open it in your editor. Choose **4** to preview it in your browser.

| To publish with | Use |
| --- | --- |
| Cloudflare Pages Direct Upload | **11** to create a reviewed, isolated export; upload only the exported folder. |
| Cloudflare Pages from GitHub | **6** to push the site files, then **7** to connect the repository and check the deployment. Option **6** requires Git, GitHub CLI and `gh auth login`. |
| GitHub Pages | **6** to push, then **5** for the GitHub Pages instructions. |

Option **11** excludes known private paths and symlinks and shows the exact files to copy into a new `exports/` folder. It checks common secret patterns, but is not a comprehensive secret scanner and does not apply every custom Git ignore rule. Review the exported files and never upload the original working directory.

Option **6** checks working files, staged changes and reachable local HEAD history (including commit messages) for known private paths and common credential patterns before GitHub access. Exactly one matching GitHub push destination is required; tags and submodule recursion are disabled. It refuses publication on findings without deleting data. It cannot guarantee that all possible secrets are detected, and unusual formats or differently encoded secrets require manual review. Preflight does not change existing Git history.

Option **6** previews the files changed in the site folder and respects its Git ignore rules. Use **9** to save a deployment URL locally and compare the published HTML and directly linked local assets. This includes every local image in an `img` or `source` element’s `srcset` and the `poster` image of a video. External URLs and inline data URLs are skipped. The verifier reports checked, skipped and failed assets; it does not fetch sensitive or out-of-site asset paths. Enter the final HTTPS deployment URL (including trailing slash where required): the checker rejects redirects and non-public DNS addresses and connects directly to validated public addresses, so proxy-only networks may require manual verification.

## Workers Builds fails while the site is online

Workers Builds checks a Git revision. The public site and `/oracle-health` are served by the last successful Worker deployment, which can also come from a manual Wrangler deploy.

The [Circuit2DSP deployment](https://github.com/mdmarinato/freeforge/pull/20) is one example. A manual deployment served both Studio URLs even though a separate build check failed. Verify the active deployment before changing the tunnel.

1. Open the failing **Workers Builds: freeforge** check on GitHub. In Cloudflare, open the build log and identify the first error and the command that produced it.
2. Compare **Settings → Build** with the repository. The root directory must contain `wrangler.jsonc`, and the Worker name is `freeforge`. The Worker serves the committed `docs/` directory.
3. Run `npx wrangler@4.177.0 deploy --dry-run` from the repository root to check local bundling. Use `python3 scripts/check_live.py` to verify the deployed Worker and tunnel separately.

[Cloudflare build troubleshooting](https://developers.cloudflare.com/workers/ci-cd/builds/troubleshoot/)
