# Optional VPS setup

This generic stack serves `public/` and checks your optional VPS at `/oracle-health`.
No account or paid service is required to preview the site locally. VPS, domain and hosting
availability depend on the provider's current free-plan conditions. Do not enable paid resources
without reviewing pricing.

1. Follow the [complete VPS and tunnel guide](https://github.com/mdmarinato/freeforge/blob/main/guides/stack.md).
2. Run `python3 setup_stack.py` and choose 2 to test and configure your own HTTPS tunnel.
3. Check the [maintenance guide](https://github.com/mdmarinato/freeforge/blob/main/guides/maintenance-access.md).
4. Run `npx wrangler@4.177.0 deploy --dry-run` before following the guide's deployment steps.
5. Verify the deployed Worker using menu option 3. Keep all tokens outside the project.

[MIT license](../LICENSE)
