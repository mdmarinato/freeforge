# Publish a static site

Run `python3 freeforge.py` from the source directory.

Choose **1** to create a site. Edit `sites/<name>/index.html` or use **3** to open it in your editor. Choose **4** to preview it in your browser.

| To publish with | Use |
| --- | --- |
| Cloudflare Pages Direct Upload | **5** for instructions, then upload the site folder. |
| Cloudflare Pages from GitHub | **6** to push the site files, then **7** to connect the repository and check the deployment. Option **6** requires Git, GitHub CLI and `gh auth login`. |
| GitHub Pages | **6** to push, then **5** for the GitHub Pages instructions. |

Option **6** previews the files changed in the site folder and respects its Git ignore rules. Use **9** to save a deployment URL locally and compare the published HTML and directly linked local assets.
