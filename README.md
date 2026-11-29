# subata.com

The Subata Labs website: a static HTML/CSS portfolio for Likealog, Recenter and Kyrtn.
Hosted free on GitHub Pages (repo `yrrabkram/subata-site`, branch `main`, root folder) at the custom domain in `CNAME`.

- `index.html`, `site.css`: the home page.
- `likealog/`: a copy of the Likealog site (`~/Projects/likealog/site`). Don’t edit it here.
  Change the Likealog site, then run `tools/sync-likealog.sh` and commit here.
- `tools/make_images.py`: rebuilds `img/` (framed Recenter screenshot, icons, Likealog and Kyrtn images).
- `404.html`: served by GitHub Pages for any missing page.

Preview locally: `python3 -m http.server 3150` here, or the `subata-site` entry in the Claude launch config.

## Publish (first time)

```
gh repo create yrrabkram/subata-site --public --source . --push
gh api -X POST repos/yrrabkram/subata-site/pages -f 'source[branch]=main' -f 'source[path]=/'
```

GitHub reads the `CNAME` file and sets the custom domain to subata.com.

## DNS and email for subata.com (Cloudflare, free)

The domain is registered at GoDaddy, but its DNS was hosted on Media Temple (nameservers ns1/ns2.mediatemple.net),
and that account is gone. So the DNS moves to Cloudflare’s free plan, which also forwards email for free.
Nothing at subata.com is worth keeping: `@` and `www` show an old “Coming Soon” page, and the old mail server isn’t used.

### 1. Move DNS to Cloudflare (any time)

1. Make a free account at cloudflare.com. Add a domain › `subata.com` › Free plan.
2. Cloudflare scans the old records. Delete everything it finds (old A, MX, SPF and `www` records).
3. Cloudflare shows two nameservers (like `xxx.ns.cloudflare.com`). At GoDaddy: My Products › subata.com ›
   DNS › Nameservers › Change › “I’ll use my own nameservers”, and enter those two.
4. Wait for Cloudflare’s email saying subata.com is active (usually under an hour, at most a day).

### 2. barry@subata.com → Gmail (Cloudflare Email Routing)

1. Cloudflare › subata.com › Email › Email Routing › Get started.
2. Custom address `barry`, action “Send to an email”, destination `subatalabs@gmail.com`. Cloudflare emails
   that inbox a link to confirm it.
3. Let Cloudflare add its records (three MX `route1/2/3.mx.cloudflare.net` and an SPF TXT).
4. Send a test email to barry@subata.com, then switch the site’s Contact link (`mailto:` in `index.html`).

This forwards only. Replying *as* barry@ needs a sending service later.

### 3. Point the website at GitHub Pages (when it goes live)

1. **Verify the domain with GitHub first** (stops anyone else claiming it): github.com › Settings › Pages ›
   Add a domain › `subata.com`. Add the TXT record it shows (`_github-pages-challenge-yrrabkram`) in Cloudflare, then Verify.
2. In Cloudflare › DNS, add four A records for `@`: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`,
   `185.199.111.153`, and CNAME `www` → `yrrabkram.github.io`. Set every one to **DNS only** (gray cloud, not orange),
   or GitHub can’t make the HTTPS certificate.
3. In the repo’s Settings › Pages, wait for the certificate and tick **Enforce HTTPS**.

## Likealog URLs

subata.com/likealog/ is Likealog’s home from now on. The old site at
https://yrrabkram.github.io/likealog-site/ stays exactly as it is for now, because App Store Connect
(Marketing, Support and Privacy URLs) points at it and is locked during review. After 1.0 is approved:
update those URLs to https://subata.com/likealog/, …/likealog/support/ and …/likealog/privacy/,
then turn the old pages into redirects to the new ones.
