#!/usr/bin/env python3
"""
ETL: seed the Music Venture CRM from Justin's reach-out workbook.

Reads  : data/source/Justin_Reachout_2026.02.03.xlsx
Writes : data/contacts.csv   (the editable source of truth for the dashboard)

Scope (per project decision): the "Music + capital layer" view ->
  * every entry on the workbook's "Music" tab, plus
  * the people from the master "Contacts" tab most relevant to funding/
    building the venture: anyone flagged as a potential investor, and
    anyone in Music / M&E / Media.

Re-running this script RE-SEEDS contacts.csv from the original spreadsheet
(it overwrites). For day-to-day use, edit data/contacts.csv directly and run
build.py. Curated judgment (stages, roles, the email/Granola signals) lives in
the OVERRIDES / SUPPLEMENTAL blocks below so a re-seed preserves it.
"""
import csv, os, re, zipfile, datetime
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC  = os.path.join(ROOT, "data", "source", "Justin_Reachout_2026.02.03.xlsx")
OUT  = os.path.join(ROOT, "data", "contacts.csv")
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
EPOCH = datetime.date(1899, 12, 30)  # Excel serial-date origin

# ---------------------------------------------------------------- xlsx parsing
def load_sheets(path):
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")):
            shared.append("".join(t.text or "" for t in si.iter(M + "t")))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    rid = {r.get("Id"): r.get("Target") for r in rels}
    out = {}
    for s in wb.find(M + "sheets"):
        name = s.get("name")
        tgt = rid[s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")]
        out[name] = read_sheet(z, "xl/" + tgt.lstrip("/"), shared)
    return out

def col_idx(col):
    n = 0
    for ch in col:
        n = n * 26 + (ord(ch) - 64)
    return n - 1

def read_sheet(z, fn, shared):
    root = ET.fromstring(z.read(fn)); rows = []
    for row in root.iter(M + "row"):
        cells, mx = {}, 0
        for c in row:
            ci = col_idx(re.match(r"([A-Z]+)", c.get("r")).group(1)); mx = max(mx, ci)
            t, v, isn = c.get("t"), c.find(M + "v"), c.find(M + "is")
            val = ""
            if t == "s" and v is not None:           val = shared[int(v.text)]
            elif isn is not None:                     val = "".join(x.text or "" for x in isn.iter(M + "t"))
            elif v is not None:                       val = v.text
            cells[ci] = val
        rows.append([cells.get(i, "") for i in range(mx + 1)])
    return rows

# ---------------------------------------------------------------- value helpers
def g(row, i):
    return (row[i].strip() if i < len(row) and row[i] is not None else "")

def serial_to_iso(n):
    try:
        return (EPOCH + datetime.timedelta(days=int(float(n)))).isoformat()
    except Exception:
        return ""

DATE_RX = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{2,4})")
def parse_dates(cell):
    """Return (latest_iso, list_of_iso) from a cell that may hold serial ints,
    M/D/Y text (possibly several, newline-separated), or '8/20/25 (Email)'."""
    if not cell:
        return "", []
    found = []
    for part in re.split(r"[\n;]+", str(cell)):
        part = part.strip()
        if not part:
            continue
        m = DATE_RX.search(part)
        if m:
            mo, da, yr = (int(x) for x in m.groups())
            yr += 2000 if yr < 100 else 0
            try:
                found.append(datetime.date(yr, mo, da).isoformat())
            except ValueError:
                pass
        elif re.fullmatch(r"\d{5}(\.\d+)?", part):  # bare Excel serial
            iso = serial_to_iso(part)
            if iso:
                found.append(iso)
    found = sorted(set(found))
    return (found[-1] if found else ""), found

def channel(cell):
    m = re.search(r"\(([^)]*(?:email|text|call|linkedin|phone|zoom|teams|vm)[^)]*)\)", str(cell), re.I)
    return m.group(1).strip() if m else ""

def clean(s):
    return re.sub(r"\s+", " ", str(s or "").replace("\n", " ")).strip()

def first_email(cell):
    m = re.search(r"[\w.+-]+@[\w.-]+\.\w+", str(cell or ""))
    return m.group(0) if m else ""

# ---------------------------------------------------------------- taxonomy
SEG_MUSIC = {
    "Major Catalog Acquirer": "Catalog Acquirer", "Mid Tier Catalog Acquirer": "Catalog Acquirer",
    "Boutique Catalog Acquirer": "Catalog Acquirer", "Music PE Fund": "Music PE / Credit",
    "PE Fund": "Music PE / Credit", "Performing Rights Organization (PRO)": "PRO",
    "Publisher / Major Label": "Publisher / Label", "Publisher": "Publisher / Label",
    "Operator (Boutique)": "Operator", "Operator (Middle Market)": "Operator",
    "Operator (Independent)": "Operator", "Independent": "Operator",
    "Music Streaming": "Streaming / Tech", "Artist Management | Tech": "Streaming / Tech",
    "Investment Bank": "Advisor / Bank", "Law Firm": "Legal",
    "Concert Promoter": "Live / Other", "Connector": "Connector",
}
def seg_from_industry(ind):
    ind = (ind or "").lower()
    if "music" in ind:                                   return "Publisher / Label"
    if "m&e" in ind or "media" in ind:                   return "M&E / Media"
    if any(k in ind for k in ("private equity", "venture", "vc")): return "Investor (PE/VC)"
    if any(k in ind for k in ("financial", "banking", "search fund")): return "Investor (Capital)"
    if "real estate" in ind:                             return "Investor (RE / Family)"
    return "Investor (Capital)"

# stage rank for sorting / dedupe (higher = further along)
STAGE_RANK = {"Target": 0, "Contacted": 1, "Met": 2, "Engaged": 3, "Committed": 4}

def music_stage_role(typ, email, latest, met_flag, notes):
    """Heuristic (firm-only rows => Target; people => infer from notes/dates).
    'met via/at/when' in notes is provenance, not a meeting, so the meeting
    signal comes from the Meeting/Call column or explicit 'had a call/lunch'."""
    n = notes.lower()
    advisory = any(k in n for k in ("advisory board", "board member", "potential business partner"))
    helpy = any(k in n for k in ("introduce", "intro ", "send you deals", "help you build",
                                 "help you analyze", "could send", "connect you", "re-introduce",
                                 "seeking an introduction", "could be helpful"))
    met = met_flag or any(k in n for k in ("had call", "had a call", "had lunch", "had dinner",
                                           "had drinks", "had breakfast"))
    reached = bool(email) or any(k in n for k in ("reached out", "sent email", "sent an email",
                                                  "emailed", "followed up", "sent linkedin",
                                                  "sent him", "sent her", "reach out", "reconnect",
                                                  "re-connect", "requested meeting"))
    if advisory or helpy or "call scheduled" in n:
        stage = "Engaged"
    elif met:
        stage = "Met"
    elif latest or reached:
        stage = "Contacted"
    else:
        stage = "Target"

    seg = SEG_MUSIC.get(typ, "")
    if advisory:                       role = "Advisor / Board"
    elif seg == "Connector":           role = "Connector"
    elif seg in ("Advisor / Bank",):   role = "Advisor / Bank"
    elif seg == "Legal":               role = "Service Provider"
    elif seg == "PRO":                 role = "Advisor / Board"
    elif "send you deals" in n or "broker" in n or seg == "Publisher / Label":
        role = "Deal Source"
    elif seg in ("Catalog Acquirer", "Music PE / Credit", "Operator", "Streaming / Tech"):
        role = "Target / Market Intel"
    else:                              role = "Industry"
    return stage, role

# ------- curated overrides (keyed by lowercase "first last"); merged last -----
# Encodes judgment + the live signals pulled from Gmail/Granola on 2026-05-28.
OVERRIDES = {
    "brooke eplee":   dict(stage="Engaged", role="Advisor / Board", priority="High",
        next_step="Confirm advisory-board role; have her analyze a sample catalog."),
    "ali hedaya":     dict(stage="Engaged", role="Advisor / Board", priority="High",
        next_step="Confirm advisory-board role (intro'd via James Pappas)."),
    "ali hedayat":    dict(stage="Engaged", role="Advisor / Board", priority="High"),
    "harry crosby":   dict(stage="Engaged", role="Advisor / Board", priority="High",
        next_step="Thank you sent 5/13; he intro'd you to Nettwerk. Potential board member — keep warm.",
        notes_add="(5/13/26 email) Justin thanked him for the call and asked for intro to Nettwerk + others."),
    "isaac palmer":   dict(stage="Engaged", role="Advisor / Bank", priority="High",
        next_step="Qualia can introduce you to people to help build the platform."),
    "arnaud levy":    dict(stage="Engaged", role="Advisor / Bank", priority="High",
        next_step="Qualia can introduce you to people to help build the platform."),
    "tom sarig":      dict(stage="Engaged", role="Deal Source / Operator", priority="High",
        next_step="REPLY: he emailed 5/26 asking if you launched a fund — explore co-acquire / partnership.",
        notes_add="(5/26/26 email) 'Did you launch your acquisition fund? Anti-Fragile launched late last yr — we acquire music IP.'"),
    "kenny han":      dict(stage="Met", role="Deal Source / Operator", priority="High"),
    "matt jaffee":    dict(stage="Met", role="Advisor / Market Intel", priority="High"),
    "randy shefer":   dict(stage="Engaged", role="Deal Source", priority="High",
        next_step="Met in LA; said he could send you deals — request first looks."),
    "colin rogister": dict(stage="Engaged", role="Connector", priority="Medium",
        next_step="Has a Concord contact to introduce; also Beat Ventures."),
    "steve sessa":    dict(stage="Met", role="Service Provider", priority="Medium"),
    "ed shapiro":     dict(stage="Met", role="Service Provider", priority="Medium"),
    "carlos cruz":    dict(stage="Contacted", role="Target / Market Intel", priority="Medium",
        next_step="Larry Wasserman can introduce you (Harbourview capital markets)."),
    "elisa mailman":  dict(role="Service Provider / Capital", priority="Medium",
        next_step="Intros: Kenmar (placement), real-estate auditor, SS&C; advice: line up a CFO before raising."),
}

# people / firms to ADD that aren't (cleanly) in the workbook -- from MCP signals
SUPPLEMENTAL = [
    dict(first="Alan", last="Goodstadt", company="Nettwerk", title="", segment="Catalog Acquirer",
         role="Deal Source / Operator", stage="Contacted", investor="", wharton="", city="",
         network="Via Harry Crosby", email="agoodstadt@nettwerk.com", phone="",
         last_touch="2026-05-15", channel="Email", priority="High",
         next_step="Scheduling intro call (you proposed times wk of 5/18). Intro'd via Harry Crosby.",
         notes="Boutique catalog acquirer/label. Active conversation in progress (Gmail + Granola 'Alan / Justin' 5/22/26).",
         source="Gmail / Granola signal"),
]

# ---------------------------------------------------------------- build records
def music_records(rows):
    recs = []
    for r in rows[4:]:
        last, first, company, typ, title = (g(r, i) for i in (1, 2, 3, 4, 5))
        wharton, email_raw, mc, notes_raw = g(r, 6), g(r, 7), g(r, 8), g(r, 9)
        if not (last or first or company):
            continue
        notes = clean(notes_raw)
        mtg_latest, _ = parse_dates(mc)         # dates in the Meeting/Call column
        note_latest, _ = parse_dates(notes_raw)  # dates embedded in Comments
        latest = max([d for d in (mtg_latest, note_latest) if d], default="")
        email = first_email(email_raw)
        m = re.search(r"([\w.+-]+@[\w.-]+)\s*\(Preferred\)", email_raw)
        if m:
            email = m.group(1)
        stage, role = music_stage_role(typ, email, latest, bool(mtg_latest), notes)
        recs.append(dict(
            first=first, last=last, company=company, title=title,
            segment=SEG_MUSIC.get(typ, typ or "Other"), role=role, stage=stage,
            investor="", wharton=wharton, city="", network="", email=email, phone="",
            last_touch=latest, channel=channel(mc), priority="",
            next_step="", notes=notes, type_raw=typ, source="Music tab"))
    return recs

def capital_records(rows):
    recs = []
    for r in rows[2:]:
        last, first, company, industry, city = (g(r, i) for i in (1, 2, 3, 4, 5))
        network, investor, conn = g(r, 6), g(r, 7), g(r, 8)
        email, phone, reach = first_email(g(r, 9)), g(r, 10), g(r, 11)
        meetings, comments, nxt = g(r, 14), g(r, 15), g(r, 16)
        if not (last or first):
            continue
        inv = investor.strip().lower()
        ind = industry.lower()
        is_investor = inv in ("yes", "maybe")
        is_music_adj = any(k in ind for k in ("music", "m&e", "media"))
        if not (is_investor or is_music_adj):
            continue  # only the capital + music-adjacent layer
        latest_r, _ = parse_dates(reach)
        latest_m, _ = parse_dates(meetings)
        latest = max([d for d in (latest_r, latest_m) if d], default="")
        notes = " | ".join(x for x in (clean(conn), clean(comments)) if x)
        if is_investor:
            role = "Capital / Investor"
        elif "m&e" in ind or "media" in ind:
            role = "Industry / M&E"
        else:
            role = "Industry"
        if latest and ("(" in str(meetings)):  stage = "Met"
        elif latest:                            stage = "Contacted"
        else:                                   stage = "Target"
        recs.append(dict(
            first=first, last=last, company=company, title="", segment=seg_from_industry(industry),
            role=role, stage=stage, investor=investor.strip(), wharton="", city=city, network=network,
            email=email, phone=phone, last_touch=latest, channel=channel(reach),
            priority="", next_step=clean(nxt), notes=notes, type_raw=industry, source="Capital layer"))
    return recs

# spelling variants of the same person -> canonical key
ALIASES = {"ali hedayat": "ali hedaya"}

def key(rec):
    k = (rec["first"].strip().lower() + " " + rec["last"].strip().lower()).strip()
    return ALIASES.get(k, k)

def merge(primary, other):
    """Music record wins on segment/role/stage; pull contact + investor + network from capital row."""
    for f in ("email", "phone", "city", "network", "investor", "title"):
        if not primary.get(f) and other.get(f):
            primary[f] = other[f]
    if STAGE_RANK.get(other["stage"], 0) > STAGE_RANK.get(primary["stage"], 0):
        primary["stage"] = other["stage"]
    if other.get("next_step") and not primary.get("next_step"):
        primary["next_step"] = other["next_step"]
    extra = other.get("notes", "")
    if extra and extra not in primary.get("notes", ""):
        primary["notes"] = (primary.get("notes", "") + "  |  " + extra).strip(" |")
    primary["source"] = "Music tab + Capital layer"
    return primary

def derive_priority(rec):
    if rec.get("priority"):
        return rec["priority"]
    if rec["role"].startswith("Advisor") or rec["stage"] in ("Committed", "Engaged"):
        return "High"
    if rec["investor"].lower() == "yes" or rec["stage"] == "Met":
        return "High"
    if rec["investor"].lower() == "maybe" or rec["stage"] == "Contacted":
        return "Medium"
    return "Low"

def main():
    sheets = load_sheets(SRC)
    recs = music_records(sheets["Music"])
    by = {}
    for r in recs:
        by[key(r)] = r
    for r in capital_records(sheets["Contacts"]):
        k = key(r)
        if k in by:
            merge(by[k], r)
        else:
            by[k] = r
    for s in SUPPLEMENTAL:
        by[key(s)] = {**s}

    # apply curated overrides + notes_add
    for k, ov in OVERRIDES.items():
        if k in by:
            rec = by[k]
            add = ov.pop("notes_add", None)
            rec.update(ov)
            if add and add not in rec.get("notes", ""):
                rec["notes"] = (rec.get("notes", "") + "  |  " + add).strip(" |")

    fields = ["id", "first", "last", "company", "title", "segment", "role", "stage",
              "priority", "investor", "wharton", "city", "network", "email", "phone",
              "last_touch", "channel", "next_step", "notes", "source"]
    out_rows = []
    for k, r in by.items():
        r["priority"] = derive_priority(r)
        r["id"] = re.sub(r"[^a-z0-9]+", "-", key(r)).strip("-") or re.sub(r"[^a-z0-9]+", "-", r["company"].lower())
        out_rows.append({f: r.get(f, "") for f in fields})

    # order: priority, then stage progress desc, then name
    prank = {"High": 0, "Medium": 1, "Low": 2}
    out_rows.sort(key=lambda r: (prank.get(r["priority"], 3),
                                 -STAGE_RANK.get(r["stage"], 0),
                                 r["last"].lower(), r["first"].lower()))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(out_rows)

    # quick console summary
    from collections import Counter
    print(f"wrote {len(out_rows)} contacts -> {os.path.relpath(OUT, ROOT)}")
    for label, fld in (("segment", "segment"), ("role", "role"), ("stage", "stage"), ("priority", "priority")):
        c = Counter(r[fld] for r in out_rows)
        print(f"  {label:9}: " + ", ".join(f"{k} {v}" for k, v in c.most_common()))

if __name__ == "__main__":
    main()
