# Deploying the CRM to Cloudflare Pages

The dashboard is a static site in `public/`, gated by a password (HTTP Basic
Auth) enforced by `functions/_middleware.js`. Your data CSVs and the source
workbook live **outside** `public/`, so they are never served on the web.

## Recommended: connect the GitHub repo (auto-deploys on push)

1. Cloudflare dashboard → **Workers & Pages → Create → Pages → Connect to Git**.
2. Choose repo **`jlevine711/music`** and the branch to publish
   (e.g. `claude/peaceful-davinci-ciDQ5`, or `main` once merged).
3. Build settings:
   - **Framework preset:** None
   - **Build command:** *(leave empty)* — `public/index.html` is already committed.
   - **Build output directory:** `public`
   - *(Optional: to have Cloudflare rebuild from the CSVs, set build command to
     `python3 build.py`; the Pages build image includes Python.)*
4. **Save and Deploy.** The first deploy succeeds, but the site returns
   **503 “locked”** until you set the password — that's the fail-closed gate
   working as intended.
5. **Set the password:** project → **Settings → Variables and Secrets** → add a
   **Secret**:
   - `CRM_PASSWORD` = a strong password
   - *(optional)* `CRM_USER` = `justin` (defaults to `justin` if omitted)

   Then **Retry deployment** (or push any commit) so the Function picks it up.
6. Open the `*.pages.dev` URL. The browser prompts for username (`justin`) and
   your password. 🎉

## Alternative: deploy from your machine with Wrangler

```bash
npm install                 # installs wrangler (a devDependency)
npx wrangler login          # one-time browser login
npm run deploy              # wrangler pages deploy public --project-name music-venture-crm
npx wrangler pages secret put CRM_PASSWORD --project-name music-venture-crm
```

Re-run `npm run build && npm run deploy` whenever the data changes.

## Updating data later

Edit `data/contacts.csv` / `data/business_plan.csv` → `python3 build.py`
(regenerates `public/index.html`) → commit & push. Git-connected Pages redeploys
automatically; CLI users run `npm run deploy`.

## Custom domain: `music.jalstrategies.com`

`jalstrategies.com` currently runs on **Squarespace** (apex + `www` point to
Squarespace), and its DNS is **not** on Cloudflare. The simplest, lowest-risk
path is to leave Squarespace exactly as-is and add just the one subdomain — no
nameserver migration, so your main site and email are untouched.

**Order matters:** deploy the Pages project first, so its `*.pages.dev` address
exists to point at.

1. Deploy the project (above). Note its address, e.g.
   **`music-venture-crm.pages.dev`** (shown at the top of the project — copy the
   exact hostname).
2. Pages project → **Custom domains → Set up a domain** → enter
   **`music.jalstrategies.com`** → **Continue**. Because the zone isn't on
   Cloudflare, Pages will show you a **CNAME target** to create (your
   `*.pages.dev` host).
3. Add that record where `jalstrategies.com` DNS is managed — most likely
   **Squarespace** (Settings → Domains → `jalstrategies.com` → **DNS Settings** →
   **Add Record**), or your registrar if DNS lives there:
   - **Type:** `CNAME`
   - **Host / Name:** `music`
   - **Data / Value:** `music-venture-crm.pages.dev`  *(use the exact target Pages showed)*
4. Back in Pages, the domain verifies (minutes, up to ~24h) and Cloudflare
   auto-issues the HTTPS cert. The CRM is then live at
   **https://music.jalstrategies.com**, still behind the password gate.

> Prefer Cloudflare to manage everything? Alternatively, move the whole
> `jalstrategies.com` zone to Cloudflare (add the site, copy the existing
> Squarespace DNS records exactly, then switch nameservers at your registrar).
> That makes the custom domain one click and enables Cloudflare's proxy/CDN — but
> it touches your live site + email, so do it deliberately. The single-CNAME path
> above avoids all of that.

## Security notes

- **Fail-closed:** no `CRM_PASSWORD` → no access (503). Data is never exposed by
  accident.
- **Only `public/` is served.** `data/`, `etl/`, `docs/`, the source `.xlsx`, and
  `build.py` are not part of the deployed site.
- Crawlers can't index it — they receive a `401` before any content.
- Basic Auth is a single shared password over HTTPS. For per-person logins, an
  audit trail, and instant revocation, layer **Cloudflare Access (Zero Trust)** on
  top: Zero Trust → Access → Applications → add a self-hosted app for the Pages
  domain with a policy allowing your email(s).
- Rotate the password by updating the `CRM_PASSWORD` secret and redeploying.
