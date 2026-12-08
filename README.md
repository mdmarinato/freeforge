# FreeForge

Create a small HTML site on your computer and publish it at a public address. To try the toolkit in Portuguese, select **2. Português (Brasil)** when the terminal menu opens.

## Create your first site

Download or clone this repository, open a terminal in its folder and run:

```sh
python3 freeforge.py
```

On Windows, use `py freeforge.py`. The menu runs with Python 3 and its standard library.

1. Choose **1** to create a site. Enter a folder name such as `garden-notes`.
2. Open `sites/garden-notes/index.html` in your editor and change the heading. Menu option **3** opens the configured editor.
3. Choose **4** and select your site to see the result in your browser.

## Publish your site

| Goal | Steps |
| --- | --- |
| Publish the folder directly | Choose **5** for the Cloudflare Pages guide. Select Direct Upload in Pages and upload your site's folder. |
| Publish updates from GitHub | Install Git and the GitHub CLI, configure your Git name and email, then run `gh auth login` and `gh auth setup-git`. Choose **6**, review the public repository destination and confirm. Choose **7** to connect that repository to Pages and check the published HTML. |
| Publish a copy of the FreeForge guide | Open the [published guide](https://freeforge.mdmarinato.workers.dev/) and follow its fork and deployment steps. GitHub Pages also supports serving the checked-in site from `main /docs`. |

## Maintain the guide

Edit the guide text in `site.json`, the layout in `src/render.mjs` and the styles in `src/style.css`. From the repository root, use Node.js 22 or newer:

```sh
npm test
npm run pages
npm run preview
```

Open the local preview at http://127.0.0.1:3000. Commit the regenerated `docs/` files alongside their sources. The static preview serves HTML and CSS. The Cloudflare Worker handles the Oracle check.

## Check the Oracle demo

Open the [live health check](https://freeforge.mdmarinato.workers.dev/oracle-health). A successful request returns HTTP 200 and `freeforge-ok`.

For your own Worker, set `ORACLE_HEALTH_URL` in `wrangler.jsonc` to your tunnel's HTTPS address ending in `/health`. A new Quick Tunnel can have a different address. If the Worker returns 502, check the VM's local `/health` first, then the tunnel URL, then the Worker's `/oracle-health`. Each should return `freeforge-ok`.

See the [delivery plan](guides/roadmap.md) for planned features.
