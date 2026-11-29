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

## DNS for subata.com

The domain is registered at GoDaddy, and its DNS is hosted by Media Temple (nameservers
ns1/ns2.mediatemple.net), so the records are edited in the Media Temple (now GoDaddy) DNS editor
for subata.com. Right now `@` and `www` point at 72.167.57.155, an old “Coming Soon” page.

1. **Verify the domain with GitHub first** (stops anyone else claiming it): github.com › Settings ›
   Pages › Add a domain › `subata.com`. GitHub shows a TXT record named
   `_github-pages-challenge-yrrabkram` with a code. Add it, then click Verify.
2. **Replace the `@` A record** (72.167.57.155) with these four A records:
   `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`.
3. Optional, for IPv6: add four AAAA records for `@`:
   `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`.
4. **Point `www` at GitHub**: delete the existing `www` record and add CNAME `www` → `yrrabkram.github.io`.
   GitHub then redirects www.subata.com to subata.com.
5. **Email**: don’t touch the mail records while doing the website steps. Email is set up separately (see below).
6. Wait for DNS (minutes to a few hours), then check that `dig +short subata.com` shows the 185.199.x.153 addresses.
   In the repo’s Settings › Pages, wait for the certificate and tick **Enforce HTTPS**.

## Email: barry@subata.com → Gmail (ImprovMX, free)

Forwarding only: mail to barry@subata.com lands in subatalabs@gmail.com. Replying *as* barry@ needs a paid
sending service later.

1. Sign up at improvmx.com (free plan), add the domain `subata.com`, and create the alias `barry` →
   `subatalabs@gmail.com`. ImprovMX shows the exact records it wants. They should match these:
2. In the Media Temple DNS editor for subata.com:
   - **Delete** the old MX record `10 mail.subata.com` (it points at an old Media Temple mail server).
   - **Add** MX `@` → `mx1.improvmx.com`, priority 10, and MX `@` → `mx2.improvmx.com`, priority 20.
   - **Replace** the SPF TXT record `v=spf1 mx include:cmail1.com ~all` with `v=spf1 include:spf.improvmx.com ~all`.
     (A domain may have only one SPF record. `cmail1.com` is Campaign Monitor. Keep `include:cmail1.com` in the new
     record only if subata.com still sends newsletters through it.)
   - The `mail` A record can stay. Nothing will use it.
3. Click Check in ImprovMX until it says the records are right, then send a test email to barry@subata.com.
4. Then switch the site’s Contact link (`mailto:` in `index.html`) to barry@subata.com.

## Likealog URLs

subata.com/likealog/ is Likealog’s home from now on. The old site at
https://yrrabkram.github.io/likealog-site/ stays exactly as it is for now, because App Store Connect
(Marketing, Support and Privacy URLs) points at it and is locked during review. After 1.0 is approved:
update those URLs to https://subata.com/likealog/, …/likealog/support/ and …/likealog/privacy/,
then turn the old pages into redirects to the new ones.
