# Sources, methodology & MCP signals

## Inputs

1. **Workbook** — `data/source/Justin_Reachout_2026.02.03.xlsx`. Tabs used:
   - **Music** (43 rows) — the dedicated music-venture contacts; the spine of this CRM.
   - **Contacts** (174 rows) — master network; the *capital layer* was pulled from
     here (anyone flagged Potential Investor = Yes/Maybe, or in Music / M&E / Media).
   - Other tabs (Preferred Relationships, Headhunters, Consulting, LA Trip, RE AI
     Platform) were reviewed for context but are out of scope for the music CRM.
2. **Live signals** — read-only pulls on **2026-05-28** from the connected MCP tools
   (no data was written to any external system; no paid enrichment was run).

## How contacts were classified

`etl/extract.py` parses the workbook and derives, per contact: a market
**segment**, a venture **role**, a relationship **stage**, and a **priority**.

- Excel serial dates (e.g. `45905`) and text dates (`8/20/25 (Email)`) are both
  parsed; the most recent across the Meeting/Call column *and* the Comments becomes
  `last_touch`.
- **Stage** heuristic: advisory/board or active-intro language → *Engaged*; a real
  meeting → *Met*; any outreach/date/email → *Contacted*; firm-only or untouched
  leads → *Target*. ("Met via X" is treated as provenance, not a meeting.)
- Curated judgment lives in the `OVERRIDES` / `SUPPLEMENTAL` blocks of
  `etl/extract.py` so a re-seed preserves it.

## Signals captured from the MCPs (2026-05-28)

**Gmail** (music-keyword thread search, last 8 months):
- **Tom Sarig — Anti-Fragile Equity Partners** (2026-05-26): *"Did you end up
  launching your own acquisition fund? … we acquire music IP."* → re-engage; explore
  co-acquisition. (Stage bumped to Engaged.)
- **Alan Goodstadt — Nettwerk** (2026-05-13→15): scheduling an intro call; you
  proposed times. → added as a new contact (via Harry Crosby).
- **Harry Crosby — Trilantic** (2026-05-13): you thanked him for the call and asked
  for the Nettwerk intro. → potential board member; keep warm.

**Granola** (meeting notes): last-30-day meetings are mostly the real-estate
business; the one music item is **"Alan / Justin" (2026-05-22)** = the Nettwerk
conversation. The richer music meeting notes (Han, Jaffee, Sarig, Bedi, …, Oct
2025–Jan 2026) are already captured in the workbook's Comments and flow into the
contact `notes`.

**Calendar** (next ~11 weeks): predominantly real estate + Awty board; music-relevant
upcoming item is the **Will Wang lunch (2026-06-21)**.

**Plaud** (voice recordings): 52 recordings scanned, none titled/tagged music.

## Not done (available later)

- **Vibe Prospecting / Explorium** enrichment — verified emails/phones/LinkedIn for
  existing contacts, and sourcing *new* targets (more catalog buyers, music PE/credit
  funds, music-active family offices). This uses paid credits and was deferred per the
  build decision. It always shows cost before any charge.
- **Refreshing signals** — re-running the Gmail/Granola/Calendar pulls to update the
  `SIGNALS` block in `build.py` and contact stages.
