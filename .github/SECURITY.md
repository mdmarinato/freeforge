# Security and privacy

[Verify the package](../guides/install.md#verify-the-download) before running the CLI. Report issues against the latest [stable release](https://github.com/mdmarinato/freeforge/releases/latest). Include the version, operating system, affected feature and impact. Reproduce with a disposable site and placeholder values.

## Report a security concern

Use **Security → Report a vulnerability** if available. Otherwise open a [contact request](https://github.com/mdmarinato/freeforge/issues/new) asking the maintainer for a private channel. Keep vulnerability details and reproductions private until a fix is available.

## Protect your project

- Keep Cloudflare tokens, tunnel credentials, SSH keys, cookies and recovery codes out of issues, repositories and deployment folders. Revoke exposed credentials at the provider.
- Inspect the proposed file list before publishing. Anything in a public site directory may be served to visitors.
- Back up local sites and deployment settings before upgrades. Grant temporary access only to the resources required for the task. See [maintenance access](../guides/maintenance-access.md).
