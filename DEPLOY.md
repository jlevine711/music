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

## Custom domain (optional)

Pages project → **Custom domains → Set up a domain** (e.g.
`crm.jalstrategies.com`) and add the CNAME Cloudflare gives you.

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
