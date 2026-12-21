# Security and privacy

## Report a security concern

**[Report a vulnerability privately](https://github.com/mdmarinato/freeforge/security/advisories/new)** through GitHub. Include the version, deployment target and affected CLI or Worker operation. Describe the impact and the shortest safe reproduction. Remove secrets, personal paths and identifying data.

If you cannot access the form, [request a private channel](https://github.com/mdmarinato/freeforge/issues/new?title=Private%20contact%20request) with the title alone. Public issues must contain no vulnerability details, logs or attachments.

## Protect your project

[Verify the package](../guides/install.md#verify-the-download) before running the CLI.

- Keep Cloudflare tokens, tunnel credentials, SSH keys, cookies and recovery codes out of issues, repositories and deployment folders. Revoke exposed credentials at the provider.
- Remove account IDs, hostnames and terminal history from screenshots before sharing them. Use a sample site for public reports.
- Inspect the proposed file list before publishing. Anything in a public site directory may be served to visitors.
- Back up local sites and deployment settings before upgrades. Grant temporary access only to the resources required for the task. See [maintenance access](../guides/maintenance-access.md).

[Latest release](https://github.com/mdmarinato/freeforge/releases/latest) · [Report an ordinary bug](https://github.com/mdmarinato/freeforge/issues/new?template=bug_report.md) · [Contributing](CONTRIBUTING.md)
