#!/usr/bin/env python3
"""
Build the Music Venture CRM dashboard.

Reads  : data/contacts.csv, data/business_plan.csv
Writes : index.html  (a single, self-contained file - open it in any browser,
         no server or internet connection required)

Usage  : python3 build.py
Workflow: edit the CSVs in data/  ->  run this  ->  refresh index.html
"""
import csv, json, os, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))

def read_csv(name):
    path = os.path.join(ROOT, "data", name)
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))

# Live signals pulled from Gmail / Granola / Calendar on the build date.
SIGNALS = [
    {"date": "2026-05-26", "kind": "Email", "who": "Tom Sarig - Anti-Fragile Equity Partners",
     "text": "“Did you end up launching your own acquisition fund? Anti-Fragile launched late last year — we acquire music IP.”",
     "action": "Reply — explore co-acquisition / partnership."},
    {"date": "2026-05-22", "kind": "Meeting", "who": "Alan Goodstadt - Nettwerk (via Harry Crosby)",
     "text": "Intro call in motion (Granola: ‘Alan / Justin’). Boutique catalog acquirer / label.",
     "action": "Lock the call; request first-look on deals."},
    {"date": "2026-05-13", "kind": "Email", "who": "Harry Crosby - Trilantic",
     "text": "You thanked him for the call and asked for an intro to Nettwerk + others.",
     "action": "Keep warm — potential board member."},
    {"date": "2026-06-21", "kind": "Upcoming", "who": "Will Wang lunch (Houston)",
     "text": "On the calendar. Wharton 'start-your-own-thing' sounding board.",
     "action": "Use to pressure-test the fund plan."},
]

def main():
    contacts = read_csv("contacts.csv")
    plan = read_csv("business_plan.csv")
    meta = {
        "generated": datetime.datetime.now().strftime("%b %d, %Y %I:%M %p"),
        "owner": "Justin Levine",
        "source": "Justin_Reachout_2026.02.03.xlsx (Music + capital layer) + Gmail / Granola / Calendar signals",
        "n_contacts": len(contacts),
    }
    payload = json.dumps({"contacts": contacts, "plan": plan, "signals": SIGNALS, "meta": meta},
                         ensure_ascii=False)
    html = TEMPLATE.replace("/*__DATA__*/null", payload)
    out_dir = os.path.join(ROOT, "public")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"built {os.path.relpath(out, ROOT)}  ({len(contacts)} contacts, {len(plan)} milestones)")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Music Venture CRM</title>
<style>
  :root{
    --bg:#f4f5f8; --card:#ffffff; --ink:#1c2230; --muted:#697089; --line:#e6e8ef;
    --accent:#6d28d9; --accent2:#9333ea; --good:#0a8f5b; --warn:#c2410c; --hi:#b91c1c;
    --shadow:0 1px 2px rgba(16,24,40,.06),0 6px 18px rgba(16,24,40,.06);
  }
  *{box-sizing:border-box}
  body{margin:0;font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
       color:var(--ink);background:var(--bg)}
  a{color:var(--accent);text-decoration:none}
  header{background:linear-gradient(120deg,#221033,#3b1066 55%,#6d28d9);color:#fff;padding:20px 26px}
  header .title{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
  header h1{margin:0;font-size:21px;font-weight:700;letter-spacing:.2px}
  header .sub{color:#d9cdfb;font-size:12.5px}
  header .meta{margin-top:4px;color:#c9bbf2;font-size:11.5px}
  nav{display:flex;gap:4px;margin-top:16px;flex-wrap:wrap}
  nav button{background:rgba(255,255,255,.10);color:#efe9ff;border:0;padding:8px 15px;border-radius:8px;
       font-size:13px;font-weight:600;cursor:pointer}
  nav button:hover{background:rgba(255,255,255,.20)}
  nav button.active{background:#fff;color:#3b1066}
  main{max-width:1280px;margin:0 auto;padding:22px}
  .view{display:none} .view.active{display:block}
  /* cards / kpis */
  .kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:18px}
  .kpi{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;box-shadow:var(--shadow)}
  .kpi .n{font-size:26px;font-weight:700;line-height:1.1}
  .kpi .l{color:var(--muted);font-size:12px;margin-top:3px}
  .kpi .s{color:var(--accent);font-size:11px;margin-top:6px;font-weight:600}
  .grid2{display:grid;grid-template-columns:1.3fr 1fr;gap:16px;align-items:start}
  @media(max-width:900px){.grid2{grid-template-columns:1fr}}
  .panel{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;box-shadow:var(--shadow);margin-bottom:16px}
  .panel h2{margin:0 0 12px;font-size:14px;text-transform:uppercase;letter-spacing:.6px;color:var(--muted)}
  /* bars */
  .bar{display:grid;grid-template-columns:160px 1fr 38px;gap:10px;align-items:center;margin:7px 0;font-size:12.5px}
  .bar .track{background:#eef0f6;border-radius:6px;height:14px;overflow:hidden}
  .bar .fill{height:100%;background:linear-gradient(90deg,var(--accent),var(--accent2));border-radius:6px}
  .bar .v{text-align:right;color:var(--muted);font-variant-numeric:tabular-nums}
  /* funnel */
  .funnel{display:flex;gap:8px;flex-wrap:wrap}
  .funnel .step{flex:1;min-width:90px;background:#f7f5ff;border:1px solid #ece5fb;border-radius:10px;padding:10px;text-align:center}
  .funnel .step .n{font-size:22px;font-weight:700;color:var(--accent)}
  .funnel .step .l{font-size:11px;color:var(--muted)}
  /* signals + actions */
  .sig{border-left:3px solid var(--accent);padding:8px 0 8px 12px;margin:10px 0}
  .sig .top{display:flex;justify-content:space-between;gap:8px;font-size:12px}
  .sig .who{font-weight:700}
  .sig .kind{font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:.4px;color:var(--accent)}
  .sig .txt{color:#3a4154;font-size:12.5px;margin:3px 0}
  .sig .act{font-size:12px;color:var(--warn);font-weight:600}
  ul.actions{list-style:none;padding:0;margin:0}
  ul.actions li{padding:9px 0;border-bottom:1px solid var(--line);font-size:13px}
  ul.actions li:last-child{border:0}
  ul.actions .nm{font-weight:700}
  ul.actions .ns{color:#3a4154}
  /* filters / table */
  .filters{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:12px}
  .filters input,.filters select{border:1px solid var(--line);background:#fff;border-radius:8px;padding:8px 10px;font-size:13px;color:var(--ink)}
  .filters input[type=search]{min-width:220px;flex:1}
  .count{color:var(--muted);font-size:12.5px;margin-left:auto}
  table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;box-shadow:var(--shadow)}
  th,td{text-align:left;padding:9px 11px;border-bottom:1px solid var(--line);font-size:12.7px;vertical-align:top}
  th{background:#fafbfe;position:sticky;top:0;cursor:pointer;user-select:none;white-space:nowrap;color:var(--muted);font-size:11.5px;text-transform:uppercase;letter-spacing:.4px}
  th:hover{color:var(--ink)}
  tbody tr{cursor:pointer}
  tbody tr:hover{background:#faf7ff}
  td .co{color:var(--muted);font-size:11.5px}
  .chip{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:600;white-space:nowrap}
  .dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:5px;vertical-align:middle}
  /* pipeline */
  .board{display:grid;grid-template-columns:repeat(5,1fr);gap:12px}
  @media(max-width:1050px){.board{grid-template-columns:repeat(2,1fr)}}
  .col{background:#f1f1f7;border-radius:12px;padding:10px;min-height:120px}
  .col h3{margin:2px 4px 10px;font-size:12px;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);display:flex;justify-content:space-between}
  .pcard{background:#fff;border:1px solid var(--line);border-radius:10px;padding:9px 10px;margin-bottom:9px;box-shadow:var(--shadow);cursor:pointer}
  .pcard:hover{border-color:var(--accent)}
  .pcard .nm{font-weight:700;font-size:12.7px}
  .pcard .co{color:var(--muted);font-size:11.3px}
  .pcard .ns{color:#3a4154;font-size:11.3px;margin-top:5px;border-top:1px dashed var(--line);padding-top:5px}
  /* plan */
  .phase{margin-bottom:16px}
  .phase .ph{display:flex;align-items:center;gap:10px;margin-bottom:8px}
  .phase .ph .name{font-weight:700;font-size:15px}
  .phase .prog{flex:1;height:8px;background:#eef0f6;border-radius:6px;overflow:hidden;max-width:240px}
  .phase .prog .f{height:100%;background:linear-gradient(90deg,var(--good),#34d399)}
  .mile{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--line);border-radius:10px;padding:11px 13px;margin-bottom:9px;box-shadow:var(--shadow)}
  .mile.s-done{border-left-color:var(--good)} .mile.s-inprogress{border-left-color:var(--accent)}
  .mile.s-next{border-left-color:var(--warn)} .mile.s-notstarted{border-left-color:#cfd4e0}
  .mile .mt{display:flex;justify-content:space-between;gap:10px;align-items:flex-start}
  .mile .m{font-weight:600;font-size:13.3px}
  .mile .note{color:#454c61;font-size:12.3px;margin-top:5px}
  .mile .links{margin-top:7px;display:flex;gap:5px;flex-wrap:wrap}
  .tag{display:inline-block;background:#f0ecfb;color:#5b21b6;border-radius:6px;padding:1px 7px;font-size:11px;font-weight:600}
  .tag.tgt{background:#eef1f6;color:#475067}
  /* drawer */
  .scrim{position:fixed;inset:0;background:rgba(15,20,35,.45);display:none}
  .scrim.open{display:block}
  .drawer{position:fixed;top:0;right:0;height:100%;width:430px;max-width:92vw;background:#fff;box-shadow:-8px 0 30px rgba(0,0,0,.18);
          transform:translateX(100%);transition:transform .2s ease;overflow:auto;z-index:5}
  .drawer.open{transform:none}
  .drawer .dh{background:linear-gradient(120deg,#3b1066,#6d28d9);color:#fff;padding:18px 20px}
  .drawer .dh .nm{font-size:18px;font-weight:700}
  .drawer .dh .co{color:#d9cdfb;font-size:13px}
  .drawer .db{padding:18px 20px}
  .drawer .row{display:grid;grid-template-columns:108px 1fr;gap:8px;padding:7px 0;border-bottom:1px solid var(--line);font-size:13px}
  .drawer .row .k{color:var(--muted);font-size:12px}
  .drawer .notes{margin-top:12px;background:#faf8ff;border:1px solid #ece5fb;border-radius:10px;padding:12px;font-size:12.7px;color:#3a4154;white-space:pre-wrap}
  .drawer .x{float:right;cursor:pointer;color:#e9ddff;font-size:20px;font-weight:700;line-height:1}
  .ns-box{background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;padding:10px 12px;margin-top:12px;font-size:12.7px;color:#7c2d12}
  .ns-box b{color:#9a3412}
  footer{max-width:1280px;margin:8px auto 40px;padding:0 22px;color:var(--muted);font-size:11.5px}
</style>
</head>
<body>
<header>
  <div class="title"><h1>&#127925; Music Venture CRM</h1><span class="sub" id="subtitle"></span></div>
  <div class="meta" id="metaline"></div>
  <nav>
    <button data-v="overview" class="active">Overview</button>
    <button data-v="contacts">Contacts</button>
    <button data-v="pipeline">Pipeline</button>
    <button data-v="plan">Business Plan</button>
  </nav>
</header>

<main>
  <section id="overview" class="view active"></section>
  <section id="contacts" class="view">
    <div class="filters">
      <input type="search" id="q" placeholder="Search name, company, notes, next step…">
      <select id="f-group"><option value="">All groups</option></select>
      <select id="f-segment"><option value="">All segments</option></select>
      <select id="f-stage"><option value="">All stages</option></select>
      <select id="f-role"><option value="">All roles</option></select>
      <select id="f-priority"><option value="">All priorities</option></select>
      <label style="font-size:12.5px;color:var(--muted)"><input type="checkbox" id="f-inv"> Investors only</label>
      <span class="count" id="count"></span>
    </div>
    <div style="overflow:auto;max-height:72vh"><table id="tbl"><thead></thead><tbody></tbody></table></div>
  </section>
  <section id="pipeline" class="view">
    <div class="filters">
      <select id="p-group"><option value="">All groups</option></select>
      <select id="p-segment"><option value="">All segments</option></select>
      <span class="count" id="pcount"></span>
    </div>
    <div class="board" id="board"></div>
  </section>
  <section id="plan" class="view"></section>
</main>
<footer id="foot"></footer>

<div class="scrim" id="scrim"></div>
<aside class="drawer" id="drawer"></aside>

<script>
const DATA = /*__DATA__*/null;
const C = DATA.contacts, PLAN = DATA.plan, META = DATA.meta, SIGNALS = DATA.signals;
const STAGES = ["Target","Contacted","Met","Engaged","Committed"];
const SEG_COLORS = {
  "Catalog Acquirer":"#6d28d9","Music PE / Credit":"#7c3aed","Publisher / Label":"#9333ea",
  "PRO":"#a21caf","Operator":"#0891b2","Streaming / Tech":"#0284c7","Advisor / Bank":"#0d9488",
  "Legal":"#475569","Connector":"#ca8a04","Live / Other":"#db2777","Other":"#64748b",
  "Investor (PE/VC)":"#b45309","Investor (Capital)":"#b45309","Investor (RE / Family)":"#a16207",
  "M&E / Media":"#be123c"
};
const PRIO_COLORS = {High:"#b91c1c",Medium:"#c2410c",Low:"#64748b"};
const STAGE_COLORS = {Target:"#94a3b8",Contacted:"#0284c7",Met:"#0891b2",Engaged:"#6d28d9",Committed:"#0a8f5b"};

const groupOf = s => (s||"").startsWith("Investor") ? "Capital / Investors" : "Music & Industry";
const fullName = c => ((c.first||"")+" "+(c.last||"")).trim() || c.company || "(unnamed)";
const esc = s => (s==null?"":String(s)).replace(/[&<>"]/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[m]));
const uniq = a => [...new Set(a.filter(Boolean))].sort();
const fmtDate = d => { if(!d) return ""; const t=Date.parse(d); if(isNaN(t)) return d;
  return new Date(t).toLocaleDateString("en-US",{year:"numeric",month:"short",day:"numeric"}); };
C.forEach(c=>c._group=groupOf(c.segment));

function chip(text,color){ return `<span class="chip" style="background:${color}22;color:${color}">${esc(text)}</span>`; }
function pdot(p){ return `<span class="dot" style="background:${PRIO_COLORS[p]||'#999'}"></span>`; }

/* ---------- nav ---------- */
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>{
  document.querySelectorAll("nav button").forEach(x=>x.classList.remove("active"));
  document.querySelectorAll(".view").forEach(x=>x.classList.remove("active"));
  b.classList.add("active"); document.getElementById(b.dataset.v).classList.add("active");
});
document.getElementById("subtitle").textContent = META.owner + " · music royalty / catalog acquisition";
document.getElementById("metaline").textContent =
  `${META.n_contacts} contacts · generated ${META.generated}`;
document.getElementById("foot").innerHTML =
  "Source: " + esc(META.source) + ".  Edit <code>data/*.csv</code> then run <code>python3 build.py</code> to refresh.";

/* ---------- overview ---------- */
function countBy(arr,f){const m={};arr.forEach(x=>{const k=f(x);if(k)m[k]=(m[k]||0)+1});return m;}
function renderOverview(){
  const investors = C.filter(c=>/^(yes|maybe)$/i.test(c.investor||""));
  const advisors = C.filter(c=>/advisor|board/i.test(c.role));
  const dealsrc = C.filter(c=>/deal source/i.test(c.role));
  const active = C.filter(c=>c.stage==="Engaged"||c.stage==="Met");
  const targets = C.filter(c=>c.stage==="Target");
  const kpi=(n,l,s)=>`<div class="kpi"><div class="n">${n}</div><div class="l">${l}</div>${s?`<div class="s">${s}</div>`:""}</div>`;
  const kpis = `<div class="kpis">
    ${kpi(C.length,"Total contacts","Music + capital layer")}
    ${kpi(active.length,"Active conversations","Engaged or met")}
    ${kpi(advisors.length,"Advisor / board candidates","")}
    ${kpi(dealsrc.length,"Deal sources","")}
    ${kpi(investors.length,"Flagged investors","Yes / Maybe")}
    ${kpi(targets.length,"Untouched targets","To initiate")}
  </div>`;

  // segment bars
  const seg = countBy(C,c=>c.segment); const segMax = Math.max(...Object.values(seg));
  const segBars = Object.entries(seg).sort((a,b)=>b[1]-a[1]).map(([k,v])=>{
    const col = SEG_COLORS[k]||"#888";
    return `<div class="bar"><div>${chip(k,col)}</div><div class="track"><div class="fill" style="width:${100*v/segMax}%;background:${col}"></div></div><div class="v">${v}</div></div>`;
  }).join("");

  // funnel
  const stageCounts = countBy(C,c=>c.stage);
  const funnel = STAGES.map(s=>`<div class="step"><div class="n" style="color:${STAGE_COLORS[s]}">${stageCounts[s]||0}</div><div class="l">${s}</div></div>`).join("");

  // plan progress
  const W={ "done":1,"in progress":.5,"next":.25,"not started":0 };
  const planPct = Math.round(100*PLAN.reduce((a,m)=>a+(W[(m.status||"").toLowerCase()]??0),0)/PLAN.length);

  // signals
  const sig = SIGNALS.map(s=>`<div class="sig"><div class="top"><span class="who">${esc(s.who)}</span><span class="kind">${esc(s.kind)} · ${fmtDate(s.date)}</span></div><div class="txt">${esc(s.text)}</div><div class="act">▸ ${esc(s.action)}</div></div>`).join("");

  // priority next actions: high priority w/ a next step, active first
  const acts = C.filter(c=>c.next_step && (c.priority==="High"))
    .sort((a,b)=>(STAGES.indexOf(b.stage)-STAGES.indexOf(a.stage)))
    .slice(0,8)
    .map(c=>`<li onclick="openContact('${c.id}')"><span class="nm">${esc(fullName(c))}</span> <span class="co">— ${esc(c.company)}</span><div class="ns">${esc(c.next_step)}</div></li>`).join("");

  document.getElementById("overview").innerHTML = kpis + `
    <div class="grid2">
      <div>
        <div class="panel"><h2>Pipeline funnel</h2><div class="funnel">${funnel}</div></div>
        <div class="panel"><h2>Contacts by segment</h2>${segBars}</div>
        <div class="panel"><h2>Business plan progress — ${planPct}% weighted</h2>
          <div class="bar"><div>Overall</div><div class="track"><div class="fill" style="width:${planPct}%;background:linear-gradient(90deg,var(--good),#34d399)"></div></div><div class="v">${planPct}%</div></div>
          <div style="margin-top:6px"><a href="#" onclick="document.querySelector('nav [data-v=plan]').click();return false">View full plan →</a></div>
        </div>
      </div>
      <div>
        <div class="panel"><h2>&#128225; Recent signals</h2>${sig}</div>
        <div class="panel"><h2>Priority next actions</h2><ul class="actions">${acts||"<li>None flagged.</li>"}</ul></div>
      </div>
    </div>`;
}

/* ---------- contacts table ---------- */
let sortKey="priority", sortDir=1;
const PRANK={High:0,Medium:1,Low:2};
function fillSelect(id,vals){const s=document.getElementById(id);vals.forEach(v=>{const o=document.createElement("option");o.value=v;o.textContent=v;s.appendChild(o);});}
fillSelect("f-group",uniq(C.map(c=>c._group))); fillSelect("p-group",uniq(C.map(c=>c._group)));
fillSelect("f-segment",uniq(C.map(c=>c.segment))); fillSelect("p-segment",uniq(C.map(c=>c.segment)));
fillSelect("f-stage",STAGES.filter(s=>C.some(c=>c.stage===s)));
fillSelect("f-role",uniq(C.map(c=>c.role))); fillSelect("f-priority",["High","Medium","Low"]);

const COLS=[["name","Name"],["company","Company"],["segment","Segment"],["role","Role"],
            ["stage","Stage"],["priority","Priority"],["investor","Investor"],["last_touch","Last touch"],["next_step","Next step"]];
function cval(c,k){ if(k==="name")return fullName(c); if(k==="priority")return PRANK[c.priority]??9;
  if(k==="stage")return STAGES.indexOf(c.stage); if(k==="last_touch")return c.last_touch||""; return (c[k]||"").toLowerCase(); }
function filtered(){
  const q=(document.getElementById("q").value||"").toLowerCase();
  const fg=document.getElementById("f-group").value,fs=document.getElementById("f-segment").value,
        fst=document.getElementById("f-stage").value,fr=document.getElementById("f-role").value,
        fp=document.getElementById("f-priority").value,fi=document.getElementById("f-inv").checked;
  return C.filter(c=>{
    if(fg&&c._group!==fg)return false; if(fs&&c.segment!==fs)return false;
    if(fst&&c.stage!==fst)return false; if(fr&&c.role!==fr)return false;
    if(fp&&c.priority!==fp)return false; if(fi&&!/^(yes|maybe)$/i.test(c.investor||""))return false;
    if(q){const blob=[fullName(c),c.company,c.title,c.segment,c.role,c.network,c.notes,c.next_step,c.city].join(" ").toLowerCase();
      if(!blob.includes(q))return false;}
    return true;
  });
}
function renderTable(){
  const rows=filtered().sort((a,b)=>{const x=cval(a,sortKey),y=cval(b,sortKey);return (x<y?-1:x>y?1:0)*sortDir;});
  document.querySelector("#tbl thead").innerHTML="<tr>"+COLS.map(([k,l])=>
    `<th data-k="${k}">${l}${sortKey===k?(sortDir>0?" ▲":" ▼"):""}</th>`).join("")+"</tr>";
  document.querySelector("#tbl tbody").innerHTML=rows.map(c=>`<tr onclick="openContact('${c.id}')">
    <td><b>${esc(fullName(c))}</b>${c.wharton?` <span class="co">· ${esc(c.wharton)}</span>`:""}</td>
    <td>${esc(c.company)}${c.title?`<div class="co">${esc(c.title)}</div>`:""}</td>
    <td>${chip(c.segment,SEG_COLORS[c.segment]||"#888")}</td>
    <td>${esc(c.role)}</td>
    <td>${chip(c.stage,STAGE_COLORS[c.stage]||"#888")}</td>
    <td>${pdot(c.priority)}${esc(c.priority)}</td>
    <td>${esc(c.investor)}</td>
    <td>${esc(fmtDate(c.last_touch))}</td>
    <td>${esc(c.next_step)}</td></tr>`).join("");
  document.getElementById("count").textContent=`${rows.length} of ${C.length}`;
  document.querySelectorAll("#tbl th").forEach(th=>th.onclick=()=>{
    const k=th.dataset.k; if(sortKey===k)sortDir*=-1; else{sortKey=k;sortDir=1;} renderTable();});
}
["q","f-group","f-segment","f-stage","f-role","f-priority"].forEach(id=>document.getElementById(id).oninput=renderTable);
document.getElementById("f-inv").onchange=renderTable;

/* ---------- pipeline ---------- */
function renderBoard(){
  const pg=document.getElementById("p-group").value, ps=document.getElementById("p-segment").value;
  const set=C.filter(c=>(!pg||c._group===pg)&&(!ps||c.segment===ps));
  document.getElementById("pcount").textContent=`${set.length} of ${C.length}`;
  document.getElementById("board").innerHTML=STAGES.map(s=>{
    const items=set.filter(c=>c.stage===s).sort((a,b)=>(PRANK[a.priority]??9)-(PRANK[b.priority]??9));
    const cards=items.map(c=>`<div class="pcard" onclick="openContact('${c.id}')">
      <div class="nm">${pdot(c.priority)}${esc(fullName(c))}</div>
      <div class="co">${esc(c.company)} · ${chip(c.segment,SEG_COLORS[c.segment]||"#888")}</div>
      ${c.next_step?`<div class="ns">${esc(c.next_step)}</div>`:""}</div>`).join("")||`<div style="color:#aab;font-size:12px;padding:6px">—</div>`;
    return `<div class="col"><h3><span>${s}</span><span>${items.length}</span></h3>${cards}</div>`;
  }).join("");
}
document.getElementById("p-group").onchange=renderBoard;
document.getElementById("p-segment").onchange=renderBoard;

/* ---------- plan ---------- */
function renderPlan(){
  const W={"done":1,"in progress":.5,"next":.25,"not started":0};
  const phases=[...new Set(PLAN.map(m=>m.phase))];
  document.getElementById("plan").innerHTML=phases.map(p=>{
    const ms=PLAN.filter(m=>m.phase===p); const nm=ms[0].phase_name;
    const pct=Math.round(100*ms.reduce((a,m)=>a+(W[(m.status||"").toLowerCase()]??0),0)/ms.length);
    const tiles=ms.map(m=>{
      const cls="s-"+(m.status||"").toLowerCase().replace(/[^a-z]/g,"");
      const links=(m.linked||"").split(";").map(s=>s.trim()).filter(Boolean)
        .map(n=>`<span class="tag">${esc(n)}</span>`).join("");
      return `<div class="mile ${cls}"><div class="mt"><div class="m">${esc(m.milestone)}</div>
        ${chip(m.status,STATUS_COLOR(m.status))}</div>
        ${m.target?`<div class="note"><b>Target:</b> ${esc(m.target)}</div>`:""}
        ${m.notes?`<div class="note">${esc(m.notes)}</div>`:""}
        ${links?`<div class="links">${links}</div>`:""}</div>`;
    }).join("");
    return `<div class="phase panel"><div class="ph"><span class="name">Phase ${esc(p)} · ${esc(nm)}</span>
      <div class="prog"><div class="f" style="width:${pct}%"></div></div><span style="color:var(--muted);font-size:12px">${pct}%</span></div>${tiles}</div>`;
  }).join("");
}
function STATUS_COLOR(s){s=(s||"").toLowerCase();return s==="done"?"#0a8f5b":s==="in progress"?"#6d28d9":s==="next"?"#c2410c":"#64748b";}

/* ---------- contact drawer ---------- */
function openContact(id){
  const c=C.find(x=>x.id===id); if(!c)return;
  const row=(k,v)=>v?`<div class="row"><div class="k">${k}</div><div>${v}</div></div>`:"";
  document.getElementById("drawer").innerHTML=`
    <div class="dh"><span class="x" onclick="closeDrawer()">×</span>
      <div class="nm">${esc(fullName(c))}</div>
      <div class="co">${esc(c.title?c.title+" · ":"")}${esc(c.company)}</div></div>
    <div class="db">
      ${row("Segment",chip(c.segment,SEG_COLORS[c.segment]||"#888"))}
      ${row("Role",esc(c.role))}
      ${row("Stage",chip(c.stage,STAGE_COLORS[c.stage]||"#888"))}
      ${row("Priority",pdot(c.priority)+esc(c.priority))}
      ${row("Investor",esc(c.investor))}
      ${row("Wharton",esc(c.wharton))}
      ${row("Network",esc(c.network))}
      ${row("Location",esc(c.city))}
      ${row("Email",c.email?`<a href="mailto:${esc(c.email)}">${esc(c.email)}</a>`:"")}
      ${row("Phone",esc(c.phone))}
      ${row("Last touch",esc(fmtDate(c.last_touch))+(c.channel?` (${esc(c.channel)})`:""))}
      ${row("Source",esc(c.source))}
      ${c.next_step?`<div class="ns-box"><b>Next step:</b> ${esc(c.next_step)}</div>`:""}
      ${c.notes?`<div class="notes">${esc(c.notes)}</div>`:""}
    </div>`;
  document.getElementById("drawer").classList.add("open");
  document.getElementById("scrim").classList.add("open");
}
function closeDrawer(){document.getElementById("drawer").classList.remove("open");document.getElementById("scrim").classList.remove("open");}
document.getElementById("scrim").onclick=closeDrawer;
document.addEventListener("keydown",e=>{if(e.key==="Escape")closeDrawer();});

renderOverview(); renderTable(); renderBoard(); renderPlan();
</script>
</body>
</html>"""

if __name__ == "__main__":
    main()
