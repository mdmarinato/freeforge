# freeforge

Create an HTML site with Python and publish it on Cloudflare Pages. Add an Oracle VPS through Cloudflare Workers and Tunnel when you need a backend.

## Quick start

Download and extract the source, then run `python3 freeforge.py` from its folder. On Windows, use `py freeforge.py`. Press Enter for English or choose **2** for Brazilian Portuguese. [Latest release](https://github.com/mdmarinato/freeforge/releases/latest) · [Current source](https://github.com/mdmarinato/freeforge/archive/refs/heads/main.zip)

Choose **1** to create a site. Edit `sites/<name>/index.html` or use **3** to open it in your editor. Choose **4** to preview it in your browser.

| To publish with | Use |
| --- | --- |
| Cloudflare Pages Direct Upload | **5** for instructions, then upload the site folder. |
| Cloudflare Pages from GitHub | **6** to push the site files, then **7** to connect the repository and check the deployment. Option **6** requires Git, GitHub CLI and `gh auth login`. |
| GitHub Pages | **6** to push, then **5** for the GitHub Pages instructions. |

Option **6** previews the files changed in the site folder and respects its Git ignore rules. Use **9** to save a deployment URL locally and compare the published HTML and directly linked local assets.

Choose **8** or **+** to start a new project with a Worker and VPS health service, or connect one to an existing site. The demo uses a named Cloudflare Tunnel with a DigitalPlat `.dpdns.org` hostname. [Oracle VPS tutorial](guides/stack.md) · [Live VPS check](https://freeforge.mdmarinato.workers.dev/oracle-health)

## Verify and contribute

With Node.js 22+ and Python 3, run the local tests and regenerate the public guide:

```sh
npm test
python3 -m unittest discover -s test -p "test_*.py"
npm run pages
```

The tests cover rendering, CLI project generation and Worker route behavior. Run `python3 scripts/check_live.py` with curl installed to check the deployed tunnel and Worker. Each should return HTTP 200 and `freeforge-ok`. The live check also works after a planned VM reboot. [Proof of concept and troubleshooting](guides/stack.md#verify-the-deployment)

Edit the public guide text in `site.json`, the HTML in `src/render.mjs` and the styles in `src/style.css`. Use `npm run preview` and open http://127.0.0.1:3000. Commit the regenerated `docs/` alongside the source changes.

[Public guide](https://freeforge.mdmarinato.workers.dev/) · [Roadmap](guides/roadmap.md)

## Attribution and use

freeforge is maintained by [mdmarinato](https://github.com/mdmarinato). The publishing guides cover services operated by GitHub, Cloudflare, Oracle and DigitalPlat. Each provider sets its own terms and free-tier limits.
