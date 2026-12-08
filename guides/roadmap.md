# Roadmap

Ask a new user to generate a site, publish it and update it at the same URL. Add a CLI smoke test to CI for the static and VPS templates.

## Optional domain for the Oracle VPS

Pilot [DigitalPlat FreeDomain](https://github.com/DigitalPlatDev/FreeDomain) as a domain option for the named Cloudflare Tunnel. Check the exact suffix, registration and renewal terms, and whether Cloudflare accepts the assigned name as an active DNS zone on the Free plan. DigitalPlat supports custom nameserver delegation.

Verify that a hostname such as `health.<assigned-domain>` reaches the Oracle service through the named tunnel and still returns `freeforge-ok` after a VM reboot. Document the tested suffix and setup after validation. The main static publishing flow uses the provider's default hostname.
