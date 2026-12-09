# freeforge

Create an HTML site with Python and publish it on Cloudflare Pages. Add an Oracle VPS through Cloudflare Workers and Tunnel when you need a backend.

## Quick start

Download and extract the source, then run `python3 freeforge.py` from its folder. On Windows, use `py freeforge.py`. Press Enter for English or choose **2** for Brazilian Portuguese. [Latest release](https://github.com/mdmarinato/freeforge/releases/latest) · [Current source](https://github.com/mdmarinato/freeforge/archive/refs/heads/main.zip)

- **Publish an HTML site.** Choose **1** to create a site and **4** to preview it. [Publishing options](guides/publish.md)
- **Connect an Oracle VPS.** Choose **8** or **+** to set up the Worker and tunnel workflow. [VPS setup](guides/stack.md) · [Troubleshooting](guides/stack.md#diagnose-an-intermittent-vps-outage) · [Maintenance access](guides/maintenance-access.md) · [Live VPS check](https://freeforge.mdmarinato.workers.dev/oracle-health)

## Verify and contribute

With Node.js 22+ and Python 3, run the local tests and regenerate the public guide:

```sh
npm test
python3 -m unittest discover -s test -p "test_*.py"
npm run pages
```

The tests cover rendering, CLI project generation and Worker route behavior. Run `python3 scripts/check_live.py` with curl installed to check the deployed tunnel and Worker. Each should return HTTP 200 and `freeforge-ok`. The live check also works after a planned VM reboot. [Proof of concept and troubleshooting](guides/stack.md#verify-the-deployment)

Edit the public guide text in `site.json`, the HTML in `src/render.mjs` and the styles in `src/style.css`. Run `npm run preview` to build the guide and serve it locally, then open http://127.0.0.1:3000. Commit the regenerated `docs/` alongside the source changes.

[Public guide](https://freeforge.mdmarinato.workers.dev/) · [Roadmap](guides/roadmap.md)

## License and attribution

freeforge and its starter templates use the MIT License. You may modify, publish and sell projects based on them. Keep the MIT notice with copies or substantial portions of the template. Generated projects include a copy of the notice. Your own content and third-party assets retain their respective terms. [MIT License](LICENSE)

freeforge is maintained by [mdmarinato](https://github.com/mdmarinato). The publishing guides cover services operated by GitHub, Cloudflare, Oracle and DigitalPlat. Each provider sets its own terms and free-tier limits.
