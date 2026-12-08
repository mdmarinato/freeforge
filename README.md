# freeforge

freeforge helps one person publish a free static site that teaches the next person how to make their own. The proof of concept succeeds when a second person can follow the public guide, publish an independent copy, and update it at the same address.

## Run it locally

Run `python3 freeforge.py` (Windows: `py freeforge.py`). The numbered menu creates, lists, edits, and opens HTML sites under `sites/` in the current directory. Set `EDITOR` to choose your editor. English is the project language. Brazilian Portuguese is an optional language for terminal interactions. Generated files use English.

The guide itself lives in `site.json`. With Node.js 22 or newer, run `npm test` and `npm run pages` to rebuild `dist/` and the checked-in `docs/` copy. Use `npm run preview` to serve `dist/` locally. The deployed site needs only HTML and CSS.

## Delivery plan

| Step | Deliverable | Completion check |
| --- | --- | --- |
| 1. Local HTML | A Python standard-library CLI creates a site and opens it for editing and preview. | Edit the heading and reopen the page. Available today. |
| 2. GitHub | From the CLI, create a repository for a selected site and push its files. Use GitHub Actions for automated checks. | A fresh clone contains the same site and passes its checks. |
| 3. Cloudflare Pages | Connect the repository to Pages and publish on its free pages.dev subdomain. | A push updates the public page at the same URL. A second person repeats the guide in their own account. |
| 4. Oracle Cloud | For dynamic projects, provision one Always Free VM manually, then configure SSH and Docker. Check current regional capacity, quotas and idle-instance policies before provisioning. | The CLI reports VM status. Static sites stay available independently. |
| 5. Dynamic deployment | Deploy Python or Rust services to the VM. Add restart, status, backup and restore operations. Use Cloudflare DNS and HTTPS for a domain the owner controls. | Reach the service over HTTPS and restore a working backup. |

Today the CLI guides manual Cloudflare uploads. The checked-in guide also supports GitHub Pages from main/docs. For account setup, give the user a direct provider link, explain the action and request only the public identifier needed to continue. Keep credentials in the provider's authorization flow.

Start with plain HTML. Add Astro or Vite templates when a project needs a build step. Choose Rust for backends where measured CPU or memory use warrants it. Budget database storage, traffic and compute separately. After the replication test succeeds, consider an opt-in directory with each site's public URL and source repository.

### Push a local site to GitHub

Install Git and the [GitHub CLI](https://cli.github.com/), set your Git commit name and email, and run `gh auth login` followed by `gh auth setup-git`. Choose option 6 and select your site. Review its public destination before confirming. freeforge commits the generated HTML and README, creates a public repository named after the site folder on first use, and pushes to main. Later runs update the same repository. Use a new folder name if a different repository already owns that name. GitHub Actions checks the freeforge toolkit on pushes and pull requests.

### Connect Cloudflare Pages

After option 6, use option 7 to connect the selected repository through the Cloudflare dashboard. Create a Git-integrated Pages project with production branch `main`. For a generated site, use the repository root as output with no build command. For the toolkit repository itself, use `npm run build` and output `dist`. Paste the production HTTPS pages.dev URL into the panel to compare its HTML with the selected site's local index.html. After an edit, push again with option 6 and repeat the check when deployment finishes. The GitHub authorization takes place in Cloudflare.
