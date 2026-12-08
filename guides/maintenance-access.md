# Give a coding agent maintenance access

Use this guide to let an agent operate an existing Oracle VPS and Cloudflare deployment. Specify the instance, Worker, tunnel, permitted change and how to verify it. Keep an administrator session available while testing access.

## Share a browser session for one maintenance task

1. Open the browser or Desktop viewer provided by the agent environment. An ordinary browser tab on your own device stays on that device unless your client explicitly offers a way to share it.
2. In the shared viewer, use **Take over** if offered. Sign in to Oracle Cloud and Cloudflare yourself, including MFA. Open the instance, the Worker and the tunnel you want to maintain.
3. Select **Return control**. Ask the agent to verify the resource names, current status and active deployment before making changes. Sign out of the shared browser when the task is complete.

If browser control is unavailable, use the CLI or API paths below. Screenshots can help identify resources and settings.

## Give the agent access to the VPS

1. Ask the agent to generate a dedicated SSH key pair in its execution environment and give you the **public key**. Keep the private key in that environment.
2. In your authenticated Oracle Cloud Shell or existing SSH session, install the public key in the deployment user's `~/.ssh/authorized_keys`. Use a dedicated deployment account with the permissions required by the service. Keep your existing administrator key available.
3. Confirm the instance IP and username. If connecting over public SSH, scope the Oracle ingress rule for TCP 22 to the agent's egress IP or use an approved bastion. If the agent connects through your shared Oracle Cloud Shell, test SSH from that shell.
4. Ask the agent to verify the server host key against a trusted instance session, then confirm `hostname` and `id`. A timeout or connection refusal occurs before key authentication. Check the route, security rules and SSH listener for that symptom.

To revoke access, remove the dedicated public key and any temporary SSH ingress rule. If an existing private key has been shared, first install and test a replacement, then remove the old public key from every account where it was granted.

## Give the agent access to Cloudflare

For repeatable maintenance, create a time-limited API token under **My Profile → API Tokens → Create Token**. Scope it to the required account and zone. Grant Worker script edit for deployments, tunnel edit for connector routing, and DNS edit only if the change requires DNS. Store the token in the execution environment's secret store for Wrangler or the Cloudflare API. Keep account passwords, MFA codes, connector tokens and API tokens out of the chat and repository.

Start by reading the current Worker deployment and tunnel status. Record the previous deployment version, apply only the requested changes, and test the affected public endpoints. Revoke the token or remove it from the environment when it is no longer needed. [Cloudflare API tokens](https://developers.cloudflare.com/fundamentals/api/get-started/create-token/)

## Verify and hand back

Run `python3 scripts/check_live.py` from this repository to check the public health endpoints. Ask the agent to report the deployed revision, changed resources, verification results and rollback point. For an incident investigation, collect service status and logs before rebooting the VPS.
