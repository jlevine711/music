# 🎵 Music Venture CRM

A lightweight, self-contained CRM and business-plan tracker for Justin Levine's
music **royalty / catalog–acquisition** venture. Built from the "Music" tab and
capital-layer contacts in the reach-out workbook, plus live signals pulled from
Gmail / Granola / Calendar.

## Quick start

Open **`index.html`** in any browser. That's it — no server, no internet, no
install. It contains four views:

| View | What it shows |
|------|----------------|
| **Overview** | KPIs, pipeline funnel, contacts-by-segment, business-plan progress, recent signals, and your priority next actions. |
| **Contacts** | Searchable / sortable / filterable table of all contacts. Click any row for a full detail panel. |
| **Pipeline** | Kanban board by stage (Target → Contacted → Met → Engaged → Committed), filterable by group/segment. |
| **Business Plan** | The 6-phase plan with per-milestone status, targets, linked contacts, and progress bars. |

## How it's wired

```
index.html              ← the dashboard (generated; open this)
build.py                ← reads the CSVs, regenerates index.html
data/
  contacts.csv          ← EDITABLE source of truth for contacts
  business_plan.csv     ← EDITABLE source of truth for the plan
  source/…xlsx          ← original workbook (preserved for re-seeding)
etl/extract.py          ← (re)seeds contacts.csv from the workbook
docs/
  business-plan.md      ← narrative thesis & strategy (the "why")
  sources.md            ← provenance, methodology, and the MCP signals captured
```

## Updating it

**Day-to-day (recommended):** edit `data/contacts.csv` or
`data/business_plan.csv` in Excel / Google Sheets / a text editor, then:

```bash
python3 build.py        # regenerates index.html
```

Refresh the browser.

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
