# Build and test

[Home](../README.md) · [Documentation](README.md)

[CLI](../freeforge.py) · [Templates](../templates/) · [Guide content](../site.json) · [Renderer](../src/render.mjs) · [Worker](../src/worker.mjs) · [Tests](../test/)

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

## Packaged CLI and recovery checks on main

CI extracts the ZIP in a path containing spaces and an accent on Linux, macOS and Windows. The package test creates both languages, checks the generated page and the Portuguese starter README, serves the site over loopback and verifies an update at the same URL. A duplicate creation must leave the edited page intact.

The CI matrix includes an additional trial of GitHub's standard `macos-26-intel` runner after repeated `macos-15-intel` jobs were cancelled before runner assignment. Both Intel jobs log and assert their actual OS version and native x86_64 architecture before executing the identical package tests. The two check names are distinct: a pass on macOS 26 is new evidence, not evidence of running macOS 15. The required macOS 15, Windows and Linux checks remain unchanged; moving the required Intel context to another OS version would be a separate, deliberate decision. The standard hosted runner is free for public repositories; no paid runner is used. See the [GitHub-hosted runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).

Run `python3 -m unittest discover -s test` and `npm test` locally. The Worker suite simulates an unavailable backend and verifies recovery on the same URLs for the health check and both Studio routes. The guide remains available throughout the simulation. These checks do not reboot a live VM. For an actual maintenance window follow the [stack guide](stack.md#diagnose-an-intermittent-vps-outage) and record recovery times separately.
