# Omega Beauty: staging setup and go-live checklist

The live site stays on Wix until the very last step. Nothing in sections 1–3 touches www.omegabeautycincy.com.

## How it fits together

| | Repo | Address | Who sees it |
|---|---|---|---|
| **Staging** (work happens here) | `iforgottrashday/omegabeauty-staging` | staging.omegabeautycincy.com | Anyone with the link. Hidden from Google (noindex, robots blocked, no Meta/TikTok pixels) |
| **Live** | `iforgottrashday/omegabeauty-site` | www.omegabeautycincy.com | Everyone |

Change things on staging, check them at staging.omegabeautycincy.com, then run `python3 _build/promote.py --yes` to copy that exact version to live.

## 1. Create the two repos (GitHub)
1. Create **public** repo `omegabeauty-staging` (GitHub Pages is free on public repos) and push this folder to `main`.
2. Create **public** repo `omegabeauty-site`, empty. `promote.py` fills it.
3. In each repo: **Settings → Pages → Deploy from a branch → `main` / root → Save**.
4. Staging repo: **Custom domain** `staging.omegabeautycincy.com`. Live repo: leave custom domain empty for now (step 4).
5. Recommended: GitHub **Settings (your account) → Pages → Add a domain → omegabeautycincy.com** and add the TXT record it gives you in Cloudflare. This stops anyone else from claiming your domain on GitHub.

## 2. Point staging at GitHub (Cloudflare, one new record)
DNS for omegabeautycincy.com is managed in **Cloudflare** (the domain is registered at GoDaddy, but its nameservers point to Cloudflare, so GoDaddy's DNS page does nothing).

Add one record. It does not touch the live site, email or booking:

| Type | Name | Target | Proxy |
|---|---|---|---|
| CNAME | staging | iforgottrashday.github.io | **DNS only** (grey cloud) |

Then in the staging repo's Pages settings, tick **Enforce HTTPS** once it's offered (can take up to an hour).

## 3. Review staging
Open staging.omegabeautycincy.com on a phone and a computer. Check prices, durations, booking buttons, hours and photos on every page. Fix anything in `_build/content/` or `_build/build.py`, rebuild, push, re-check.

## 4. Go live (done 2026-11-29)

> What actually happened: with the records on DNS only, HTTPS failed until GitHub issued a certificate. Fix used: set the four `@` A records and `www` to **Proxied** and SSL/TLS mode to **Full**. Keep it that way.
Do this on a quiet day/time, not a busy booking morning.

**Before:** take a screenshot of the full Cloudflare DNS list for omegabeautycincy.com, so anything can be put back.

1. Promote: `python3 _build/promote.py` (dry run), then `python3 _build/promote.py --yes`.
2. Live repo → **Settings → Pages → Custom domain** `www.omegabeautycincy.com` → Save.
3. In **Cloudflare → DNS**, change only these two records:

| Type | Name | Was (Wix) | Change to | Proxy |
|---|---|---|---|---|
| A | omegabeautycincy.com (@) | 185.230.63.107 | 185.199.108.153 | DNS only |
| CNAME | www | pointing.wixdns.net | iforgottrashday.github.io | DNS only |

   Then add three more A records for `@`: 185.199.109.153, 185.199.110.153, 185.199.111.153 (all DNS only). Delete any other A/AAAA records on `@` that point to Wix.

4. **Do not touch** any other record. In particular keep:
   - **MX** `aspmx.l.google.com` and the `alt1–alt4` records (your Google Workspace email, clients@omegabeautycincy.com)
   - **CNAME `booking`** → `customhosts1amrs11.zenoti.com` (your online booking)
   - **TXT** records: the `v=spf1 …` line (email sending via Google, Emma and HubSpot), every `google-site-verification=…`, `e2ma-verification`, `MS=…`
   - anything with `_domainkey` (email signing)
5. Wait for GitHub Pages to show the domain check passing, then tick **Enforce HTTPS**.
6. Check: https://www.omegabeautycincy.com and https://omegabeautycincy.com in a private window, a booking link, the gift card link, and send a test email to clients@omegabeautycincy.com.
7. Google Search Console → Sitemaps → submit `https://www.omegabeautycincy.com/sitemap.xml`. Page addresses are the same as on Wix (/facials, /japaneseheadspa, /post/…), so rankings carry over.
8. Keep the Wix plan running for a week or two, then cancel it. **Don't** let Wix "transfer" or "disconnect" the domain in a way that edits DNS; your DNS lives in Cloudflare, so cancelling Wix is safe once traffic is on GitHub.

**To undo:** in Cloudflare, set the `@` A record back to 185.230.63.107 (remove the GitHub ones) and `www` back to `pointing.wixdns.net`. Wix is serving again within minutes.

## What's different from Wix
- **Booking, gift cards, client logins:** unchanged, they were always Zenoti.
- **Meta Pixel (685513925176704) and TikTok Pixel:** on the live site (not staging). Page views plus custom `BookNowClick`, `GiftCardClick` and `CallClick` events.
- **Wix Analytics:** goes away. Add a Google Analytics 4 ID to `GA4` in `_build/build.py` if you want visit stats, or turn on Cloudflare Web Analytics (free, no code needed).
- **Wix live chat bubble:** replaced by Zenoti's SmartBot web chat (see CLAUDE.md), plus the sticky Call / Book bar on phones.
- **/terms-conditions, /privacy-policy, /shipping-policy:** these were unfilled Wix templates; they now forward to /policies.
