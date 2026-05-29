# 🎵 Music Venture CRM

A lightweight, self-contained CRM and business-plan tracker for Justin Levine's
music **royalty / catalog–acquisition** venture. Built from the "Music" tab and
capital-layer contacts in the reach-out workbook, plus live signals pulled from
Gmail / Granola / Calendar.

## Quick start (local)

Open **`public/index.html`** in any browser. No server, no internet, no install.
Four views:

| View | What it shows |
|------|----------------|
| **Overview** | KPIs, pipeline funnel, contacts-by-segment, business-plan progress, recent signals, and your priority next actions. |
| **Contacts** | Searchable / sortable / filterable table of all contacts. Click any row for a full detail panel. |
| **Pipeline** | Kanban board by stage (Target → Contacted → Met → Engaged → Committed), filterable by group/segment. |
| **Business Plan** | The 6-phase plan with per-milestone status, targets, linked contacts, and progress bars. |

## Host it on the web

The site is deployable to **Cloudflare Pages**, gated behind a password so the
personal data stays private. See **[`DEPLOY.md`](DEPLOY.md)** — the short version:
connect the repo to Cloudflare Pages with build output dir `public`, then set a
`CRM_PASSWORD` secret. The gate **fails closed** (no password ⇒ no access).

## How it's wired

```
public/index.html         ← the dashboard (generated; open or deploy this)
functions/_middleware.js  ← password gate (HTTP Basic Auth) for the hosted site
build.py                  ← reads the CSVs, regenerates public/index.html
data/
  contacts.csv            ← EDITABLE source of truth for contacts
  business_plan.csv       ← EDITABLE source of truth for the plan
  source/…xlsx            ← original workbook (preserved for re-seeding; NOT web-served)
etl/extract.py            ← (re)seeds contacts.csv from the workbook
docs/
  business-plan.md        ← narrative thesis & strategy (the "why")
  sources.md              ← provenance, methodology, and the MCP signals captured
wrangler.toml, package.json, DEPLOY.md  ← Cloudflare deployment
```

Only `public/` is ever served on the web; `data/`, `etl/`, `docs/`, and the
source workbook are not part of the deployed site.

## Updating it

**Day-to-day (recommended):** edit `data/contacts.csv` or
`data/business_plan.csv`, then:

```bash
python3 build.py        # regenerates public/index.html
```

Refresh the browser (or push to trigger a Cloudflare redeploy).

**Re-seed contacts from the original spreadsheet** (overwrites `contacts.csv`,
re-applying the built-in classification + curated overrides):

```bash
python3 etl/extract.py && python3 build.py
```

> Curated judgment — advisor flags, the Sarig/Nettwerk/Crosby signals, etc. — is
> encoded in `etl/extract.py` (the `OVERRIDES` and `SUPPLEMENTAL` blocks), so a
> re-seed keeps it. Manual edits made directly in `contacts.csv` are overwritten
> by a re-seed, so add lasting changes to the override block (or just stop
> re-seeding and treat the CSV as the master).

## Contact data dictionary

`segment` · market bucket (Catalog Acquirer, Music PE / Credit, Publisher /
Label, PRO, Operator, Streaming / Tech, Advisor / Bank, Legal, Connector, plus
the capital buckets Investor (PE/VC), Investor (Capital), Investor (RE / Family),
M&E / Media).
`role` · function in the venture (Advisor / Board, Capital / Investor, Deal
Source, Service Provider, Target / Market Intel, Connector, Industry).
`stage` · relationship progress: **Target → Contacted → Met → Engaged →
Committed**.
`priority` · High / Medium / Low (derived; editable).
`investor` · Yes / Maybe / No flag carried over from the workbook.
`next_step` · the single next action. `notes` · history & context.

## Scope

Per the build decision, this tracks the **Music + capital layer**: every
music-industry contact, plus the people from the 174-name master list most
relevant to funding/building the venture (flagged investors and M&E / media).
External paid data enrichment (Vibe Prospecting / Explorium) was **not** run —
it can be added later to verify emails/phones and source new target firms.
