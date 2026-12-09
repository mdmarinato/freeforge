# mdmarinato homepage

Edit `public/index.html` and `public/style.css` to replace the page. From this directory, run `python3 -m http.server 3000 --directory public` to preview it.

Publish from this directory with `npx wrangler@4 deploy` using the Cloudflare account that manages `mdmarinato.dpdns.org`. Wrangler binds the root hostname to the `mdmarinato-home` Worker. The separate freeforge Worker serves its existing guide, health endpoint and Circuit2DSP routes.

After the certificate is ready, check [the homepage](https://mdmarinato.dpdns.org/) and follow the link to [the GitHub repositories](https://github.com/mdmarinato?tab=repositories).
