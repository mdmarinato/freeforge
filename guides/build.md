# Build and test

[Home](../README.md) · [Documentation](README.md)

Use a Git checkout with Node.js 22 or newer, npm and Python 3. Run these commands at the repository root.

```sh
npm test
python3 -m unittest discover -s test -p "test_*.py"
python3 scripts/check_docs.py
npm run pages
git diff --exit-code -- docs
```

The tests cover the bilingual CLI, generated sites and stacks, rendering and Worker routing. Edit the public guide in `site.json`, `src/render.mjs` and `src/style.css`. Run `npm run preview` to build and serve it at <http://127.0.0.1:3000>. Stop with Ctrl+C. Run `npm run pages` and stage the generated `docs/` files with intentional guide changes before checking for unstaged differences.

## Public checks

Run `python3 scripts/check_live.py` with curl installed. It checks the public guide, the tunnel and the Worker. [GitHub Actions](https://github.com/mdmarinato/freeforge/actions/workflows/live.yml) schedules the same checks every 15 minutes and retries a failed run once. A passing badge reports the last check. Runs can be delayed and short outages can go undetected.

The guide is static. If the guide works but both backend checks fail, follow [VPS troubleshooting](stack.md#diagnose-an-intermittent-vps-outage). If only the Worker fails, check its binding and [deployment history](publish.md#workers-builds-fails-while-the-site-is-online). The [personal homepage](../homepage/README.md) uses a separate deployment.
