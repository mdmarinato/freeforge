# Optional Oracle VPS setup

Cloudflare serves your static files from public/. For GET /oracle-health, the Worker requests /health through an outbound HTTPS tunnel to your Oracle VM. GitHub can store your source. The static site runs independently of the VM.

## Generate the project on your computer

Download and extract the repository. Run `python3 freeforge.py` (Windows: `py freeforge.py`). Press Enter for English, choose **8** or **+**, then pick a new project or an existing site and name the Worker. Open the generated folder under stacks/. Edit public/index.html to customize the site. [Download source](https://github.com/mdmarinato/freeforge/archive/refs/heads/main.zip) · [Python](https://www.python.org/downloads/)

## Oracle Always Free capacity

| Resource | Oracle Always Free allowance |
| --- | --- |
| AMD `VM.Standard.E2.1.Micro` | Up to two instances. Each has 1 GB of RAM and a baseline of 1/8 OCPU, with the ability to use additional CPU resources. The freeforge demo uses one of these instances. |
| Arm `VM.Standard.A1.Flex` | 1,500 OCPU-hours and 9,000 GB-hours of memory per month. Oracle lists this as the equivalent of 2 OCPUs and 12 GB of RAM total for Always Free tenancies. |
| Storage | 200 GB total across boot and block volumes in the home region. Each VM's boot volume counts toward the total. |

Oracle provisions Always Free compute in your home region, subject to host capacity. Check the **Always Free eligible** label and the storage allocation before creating the instance. [Oracle Always Free resources](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)

Oracle may reclaim idle instances based on seven days of CPU and network utilization (and memory utilization for A1). The systemd setup below starts the demo and tunnel when the VM boots. Always Free availability remains subject to Oracle's capacity and idle-instance policy. [Idle instance policy](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)

## Prepare the VM

Use your existing Oracle Linux VM or create an Always Free eligible instance in your home region. Check compute eligibility, boot volume limits and availability. Allow SSH from your IP. Replace KEY with your private key path and IP with the VM address. Run these commands on your computer from the generated project directory. [Oracle instances](https://cloud.oracle.com/compute/instances) · [Free Tier limits](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier.htm)

```sh
ssh -i KEY opc@IP "mkdir -p ~/freeforge"
scp -i KEY -r backend setup_stack.py opc@IP:~/freeforge/
ssh -i KEY opc@IP
```

## Choose a tunnel

Install cloudflared for your VM architecture. Use amd64 for x86_64 or arm64 for aarch64. [Cloudflare downloads](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/)

### Named tunnel with a stable hostname

Use a domain managed in Cloudflare. The freeforge demo uses `mdmarinato.dpdns.org` from DigitalPlat FreeDomain. A `.dpdns.org` name is an option for a demo. Check availability, registration and renewal terms for your own name. Review the expiry date in the dashboard before relying on the address long term. [DigitalPlat dashboard](https://dash.domain.digitalplat.org/) · [Registration guide](https://github.com/DigitalPlatDev/FreeDomain/blob/main/documents/tutorial/platform/1.2-domain-registration.md)

1. Add the full domain name as a Cloudflare DNS zone on the Free plan.
2. Set the two assigned Cloudflare nameservers in DigitalPlat under **DNS → Nameservers**. Wait for the Cloudflare zone to become **Active**.

In the SSH session on the VM, install and enable the health service. Stop any foreground test server already bound to port 8000 first.

```sh
cd ~/freeforge/backend
sudo install -Dm644 health /opt/freeforge-health/health
sudo install -Dm644 freeforge-health.service /etc/systemd/system/freeforge-health.service
sudo systemctl daemon-reload
sudo systemctl enable --now freeforge-health
curl -fsS --retry 5 --retry-connrefused http://127.0.0.1:8000/health
```

3. In Cloudflare, create a remotely managed tunnel. On the VM, run the service-install command from the dashboard. Use the installed system binary, such as `/usr/local/bin/cloudflared`, when needed. Keep the token private.
4. When the connector is healthy, add a published application route with subdomain `health`, path regex `^/health$`, and service URL `http://127.0.0.1:8000`. The connector and Python service share the VM's loopback interface. Clients use HTTPS to reach the public hostname.
5. Open `https://health.<your-domain>/health` and expect `freeforge-ok`. The demo's tested address is [health.mdmarinato.dpdns.org/health](https://health.mdmarinato.dpdns.org/health). [Cloudflare tunnel setup](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/get-started/create-remote-tunnel/)

### Quick Tunnel for a temporary demo

Start the health server in one SSH session and the tunnel in another. Keep both processes running. Use the printed HTTPS address in the deployment step below. The address can change when the tunnel restarts. [Quick Tunnels](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/)

```sh
cd ~/freeforge/backend
python3 -m http.server 8000 --bind 127.0.0.1
```

```sh
cloudflared tunnel --url http://127.0.0.1:8000
```

## Deploy and verify from your computer

From the generated folder, run `python3 setup_stack.py`. Choose **2** and paste the tunnel URL. A successful test saves ORACLE_HEALTH_URL in wrangler.jsonc. Choose **0**. With Node.js 22 or later and a Workers Free account, run the following commands and authorize the login in your browser. [Node.js](https://nodejs.org/en/download) · [Workers dashboard](https://dash.cloudflare.com/?to=/:account/workers-and-pages) · [Plan limits](https://developers.cloudflare.com/workers/platform/limits/)

```sh
npx wrangler login
npx wrangler deploy
```

Open the published workers.dev URL and click **Check VPS**, or choose **3** in setup_stack.py and enter the Worker URL. Expect freeforge-ok. For a 502, repeat check **1** on the VM and **2** on your computer. If the tunnel URL changed, deploy again before repeating check **3**.

## Verify the named tunnel after a reboot

Check both services before and after a planned VM reboot. Repeat the public `/health` and Worker `/oracle-health` checks at their existing addresses.

```sh
systemctl is-enabled freeforge-health cloudflared
systemctl is-active freeforge-health cloudflared
curl -fsS http://127.0.0.1:8000/health
```
