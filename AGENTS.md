# Agent workflow — Freeforge

Read this file and the README before changing the repository. Freeforge is a free toolkit for building, testing, and deploying websites. Its free toolkit and available free-hosting options must be distinguished from optional paid infrastructure such as VPS, domains, and third-party services.

## Non-negotiable rules
- Never imply that a VPS, domain, or external provider is free unless its current terms establish that.
- Preserve existing deployment paths and avoid exposing server addresses, credentials, tokens, SSH keys, or environment secrets.
- Never run destructive production commands, migrations, or deployments without explicit authorization and a clear rollback plan.
- Public documentation, commits, and PRs must be in English.

## Git and review
- Inspect current branch, working tree, main, open PRs, and recent commits before editing. Never discard user work.
- Use focused branches and descriptive commits; avoid unrelated churn.
- Inspect the full diff and run documented validation/build checks before PR or merge.
- Never bypass failing checks or force-push shared branches.
- Keep production configuration and secrets out of Git. Use documented environment-variable examples with placeholders.

## Documentation and releases
- Keep setup, hosting, deployment, and pricing boundaries explicit.
- Update changelog and version metadata consistently for an explicitly prepared release.
- Do not publish or delete releases or deploy to production without explicit authorization.
- Report exact checks, deployment target, results, and any external costs or assumptions.
