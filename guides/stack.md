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

## Start and test the service on the VM

```sh
cd ~/freeforge/backend
python3 -m http.server 8000 --bind 127.0.0.1
```

Open a second SSH session. Run `python3 ~/freeforge/setup_stack.py`, select your language and choose **1**. Expect HTTP 200 and freeforge-ok. Choose **0** to return to the shell.

## Start the tunnel on the VM

Install cloudflared for your architecture (amd64 for x86_64 or arm64 for aarch64). Run the command below and copy the printed HTTPS address. Keep both processes running during the demo. Quick Tunnel URLs can change after a restart. For persistent use, configure a named tunnel with a stable hostname and manage both services on the VM. [Downloads](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/) · [Quick Tunnels](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/)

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

## Optional domain pilot

If you lack a domain, try a name such as `freeforge-demo.dpdns.org` through [DigitalPlat FreeDomain](https://dash.domain.digitalplat.org/). This is a candidate for the named tunnel setup. Confirm the name's availability, any registration or renewal charges, and the Cloudflare Free plan's eligibility for the exact name before registering. [DigitalPlat registration guide](https://github.com/DigitalPlatDev/FreeDomain/blob/main/documents/tutorial/platform/1.2-domain-registration.md)

1. In Cloudflare, add the full name as a zone and copy the two Cloudflare nameservers.
2. In DigitalPlat, register the name using those nameservers. Wait for the Cloudflare zone to become **Active**.
3. Follow the named tunnel instructions below. Create a public hostname such as `health.freeforge-demo.dpdns.org` and point the Worker at its HTTPS `/health` endpoint.
4. Confirm `freeforge-ok` through the Worker, then repeat the test at the same Worker URL after a VM reboot.

## Keep the demo running after a reboot

This path uses a named tunnel and a hostname in a domain you manage in Cloudflare. Stop the foreground demo processes before binding the same port. On Oracle Linux, install the health file and systemd unit from the backend folder you copied to the VM.

```sh
cd ~/freeforge/backend
sudo install -Dm644 health /opt/freeforge-health/health
sudo install -Dm644 freeforge-health.service /etc/systemd/system/freeforge-health.service
sudo systemctl daemon-reload
sudo systemctl enable --now freeforge-health
curl -fsS http://127.0.0.1:8000/health
```

In Cloudflare, create a remotely managed tunnel and choose Linux for the connector. On the VM, run the service-install command shown in the dashboard. Keep the connector token private. Add a published application route for your hostname with service type HTTP and URL `127.0.0.1:8000`. Use the resulting HTTPS hostname in setup_stack.py option **2**, redeploy the Worker and verify with option **3**. [Cloudflare tunnel setup](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/get-started/create-remote-tunnel/)

On the VM, confirm both services are enabled and active. Reboot the demo VM at a convenient time, reconnect, then repeat the checks below. Finally, verify the public tunnel and run option **3** again from your computer.

```sh
systemctl is-enabled freeforge-health cloudflared
systemctl is-active freeforge-health cloudflared
curl -fsS http://127.0.0.1:8000/health
```
