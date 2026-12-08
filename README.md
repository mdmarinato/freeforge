# freeforge

Create an HTML site with Python and publish it on Cloudflare Pages. Add an Oracle VPS through Cloudflare Workers and Tunnel when you need a backend.

## Quick start

Download or clone the repository and run `python3 freeforge.py` from its folder. On Windows, use `py freeforge.py`. Press Enter for English or choose **2** for Brazilian Portuguese in the terminal.

Choose **1** to create a site. Edit `sites/<name>/index.html` or use **3** to open it in your editor. Choose **4** to preview it in your browser.

| To publish with | Use |
| --- | --- |
| Cloudflare Pages Direct Upload | **5** for instructions, then upload the site folder. |
| Cloudflare Pages from GitHub | **6** to push the project, then **7** to connect it to Pages and check the live HTML. Option **6** requires Git, GitHub CLI and `gh auth login`. |
| GitHub Pages | **6** to push, then **5** for the GitHub Pages instructions. |

Use **9** to save and recheck a Cloudflare Pages or GitHub Pages URL. This setting stays on your computer.

Choose **8** or **+** to start a new project with a Worker and VPS health service, or connect one to an existing site. The demo uses a named Cloudflare Tunnel with a DigitalPlat `.dpdns.org` hostname. [Oracle VPS tutorial](guides/stack.md) · [Live VPS check](https://freeforge.mdmarinato.workers.dev/oracle-health)

## Maintain the public guide

The public guide is generated from `site.json`, `src/render.mjs` and `src/style.css`. With Node.js 22 or later, run `npm test` and `npm run pages`. Use `npm run preview` to serve the static build at http://127.0.0.1:3000. Commit the generated `docs/` files with the source changes.

[Public guide](https://freeforge.mdmarinato.workers.dev/) · [Roadmap](guides/roadmap.md)
