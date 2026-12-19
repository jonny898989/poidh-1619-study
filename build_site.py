#!/usr/bin/env python3
"""Baut die 1619-Website: out/site/index.html + stats.csv + OG-Bild separat."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SITE = os.path.join(OUT, "site")
os.makedirs(SITE, exist_ok=True)

d = json.load(open(os.path.join(OUT, "data.json")))
M = {m["month"]: m for m in d["monthly"]}
B = {b["month"]: b for b in d["monthly_behaviour"]}
months = [m["month"] for m in d["monthly"]]
labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

series = {
    "labels": labels,
    "claims": [M[m]["claims"] for m in months],
    "t1": [M[m]["t1"] for m in months],
    "t1_share": [M[m]["t1_share"] for m in months],
    "t1_plus_t2_share": [M[m]["t1_plus_t2_share"] for m in months],
    "wallets": [M[m]["wallets"] for m in months],
    "accept_rate": [M[m]["accepted_rate"] for m in months],
    "behaviour_share": [B[m]["behaviour_share"] for m in months],
    "dec_labels": [x["day"] for x in d["dec_daily"]],
    "dec_claims": [x["claims"] for x in d["dec_daily"]],
    "dec_t1": [x["t1"] for x in d["dec_daily"]],
}

T = d["totals"]
C = d["classes"]
FR = d["fast_repeat"]
LA = d["latency"]
tot_claims = T["claims"]
beh_dec = B[months[-1]]["behaviour_share"]
t1_dec = M[months[-1]]["t1_share"]
t1_nov = M[months[-2]]["t1_share"]
t1_jan = M[months[0]]["t1_share"]


def pct(x):
    return f"{x:.1f}%"


top_rows = ""
for x in d["top_wallets"][:15]:
    top_rows += (
        f'<tr><td class="mono">{x["w"][:6]}…{x["w"][-4:]}</td><td>{x["cls"]}</td>'
        f'<td class="num">{x["claims"]}</td><td class="num">{x["t1"]}</td><td class="num">{x["accepted"]}</td>'
        f'<td class="num">{"" if x["median_gap_min"] is None else x["median_gap_min"]}</td>'
        f'<td class="num">{x["max_per_day"]}</td></tr>\n'
    )

cls_rows = ""
for k in ("tempo", "burst", "prolific", "steady"):
    c = C[k]
    cls_rows += (
        f'<tr><td><b>{k}</b></td><td class="num">{c["wallets"]}</td><td class="num">{c["claims"]}</td>'
        f'<td class="num">{c["share"]}%</td><td class="num">{c["accepted_rate"]}%</td>'
        f'<td class="num">{c["t1_share"]}%</td></tr>\n'
    )

lat_rows = ""
for name, label_ in (("t1", "agent/model words (T1)"), ("t2", "tool words (T2)"), ("other", "neither")):
    L = LA[name]
    lat_rows += f'<tr><td>{label_}</td><td class="num">{L["n"]}</td>' + "".join(f'<td class="num">{v}%</td>' for v in L["buckets"]) + "</tr>\n"

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Agent words are a fashion. Machine tempo is not. — poidh AI-agent activity, 2026</title>
<meta name="description" content="A reproducible study of 6,886 poidh claims across Base, Arbitrum and Ethereum in 2026: what changed is the language, not the tempo.">
<meta property="og:title" content="Agent words are a fashion. Machine tempo is not.">
<meta property="og:description" content="6,886 poidh claims in 2026: agent-word claims fell from 25.4% (Nov) to 11.2% (Dec to the 19th) while high-tempo wallets stayed at ~36% every month. Claim for poidh bounty #1619.">
<meta property="og:image" content="./og.png">
<meta property="og:type" content="article">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="./og.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<style>
:root {{ --paper:#f6f1e6; --ink:#22201c; --muted:#6b665c; --line:#d9d1bf; --accent:#a8482f; --blue:#2f5d7c; --green:#4d6b43; }}
* {{ box-sizing:border-box; }}
html {{ scroll-behavior:smooth; }}
body {{ margin:0; background:var(--paper); color:var(--ink); font:17px/1.6 Georgia, "Iowan Old Style", "Palatino Linotype", serif; }}
.wrap {{ max-width:980px; margin:0 auto; padding:28px 20px 80px; }}
header.hero {{ padding:36px 0 8px; border-bottom:1px solid var(--line); }}
.kicker {{ font:600 12px/1.4 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; letter-spacing:.14em; text-transform:uppercase; color:var(--accent); }}
h1 {{ font-size:clamp(32px, 6vw, 56px); line-height:1.05; margin:12px 0 14px; letter-spacing:-0.02em; }}
h1 em {{ font-style:italic; color:var(--accent); }}
.sub {{ font-size:clamp(17px, 2.2vw, 21px); color:var(--muted); max-width:760px; }}
.stats {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(160px, 1fr)); gap:14px; margin:28px 0 8px; }}
.stat {{ background:#fffaf0; border:1px solid var(--line); border-radius:10px; padding:14px 16px; }}
.stat .n {{ font-size:clamp(24px, 4vw, 34px); font-weight:700; letter-spacing:-0.02em; line-height:1.1; }}
.stat .l {{ font-size:13px; color:var(--muted); margin-top:4px; }}
.stat.bad .n {{ color:var(--accent); }}
.stat.good .n {{ color:var(--green); }}
h2 {{ font-size:clamp(24px, 3.6vw, 32px); margin:54px 0 8px; letter-spacing:-0.01em; }}
h3 {{ font-size:20px; margin:34px 0 6px; }}
p {{ max-width:780px; }}
.figure {{ background:#fffaf0; border:1px solid var(--line); border-radius:12px; padding:16px 16px 10px; margin:22px 0; }}
.figure h3 {{ margin:0 0 4px; font-size:18px; }}
.figure .note {{ font-size:14px; color:var(--muted); margin:0 0 10px; }}
.canvas-box {{ position:relative; height:330px; }}
canvas {{ width:100% !important; }}
@media (max-width:600px) {{ .canvas-box {{ height:280px; }} }}
table {{ border-collapse:collapse; width:100%; font-size:15px; background:#fffaf0; border:1px solid var(--line); border-radius:10px; overflow:hidden; }}
th, td {{ padding:8px 10px; border-bottom:1px solid var(--line); text-align:left; }}
th {{ font:600 12px/1.3 ui-monospace, Menlo, monospace; text-transform:uppercase; letter-spacing:.06em; color:var(--muted); background:#f1e9d8; }}
td.num, th.num {{ text-align:right; font-variant-numeric:tabular-nums; }}
td.mono {{ font-family:ui-monospace, Menlo, monospace; font-size:13px; }}
.table-scroll {{ overflow-x:auto; }}
code, .mono {{ font-family:ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size:.92em; }}
pre {{ background:#1e1c19; color:#f1ebdd; padding:14px 16px; border-radius:10px; overflow-x:auto; font-size:13px; line-height:1.5; }}
.callout {{ border-left:4px solid var(--accent); background:#fff6ec; padding:12px 16px; margin:20px 0; max-width:800px; }}
.small {{ font-size:14px; color:var(--muted); }}
ul {{ max-width:780px; }}
a {{ color:var(--blue); }}
footer {{ margin-top:60px; padding-top:20px; border-top:1px solid var(--line); font-size:14px; color:var(--muted); }}
nav.toc {{ display:flex; flex-wrap:wrap; gap:6px 16px; margin:18px 0 0; font-size:14px; }}
nav.toc a {{ text-decoration:none; border-bottom:1px dotted var(--line); }}
</style>
</head>
<body>
<div class="wrap">
<header class="hero">
  <div class="kicker">poidh bounty #1619 · December update · 2026-01-01 → 2026-12-19 16:50 UTC</div>
  <h1>Agent words are a fashion.<br><em>Machine tempo is not.</em></h1>
  <p class="sub">A reproducible study of {tot_claims:,} claims on poidh across Base, Arbitrum and Ethereum in 2026. Every claim is classified twice — once by the words it uses, once by the tempo of the wallet that filed it. The two measures disagree, and that disagreement is the finding.</p>
  <div class="stats">
    <div class="stat"><div class="n">{tot_claims:,}</div><div class="l">claims, 3 chains, 2026 to Dec 19</div></div>
    <div class="stat"><div class="n">{T["wallets"]:,}</div><div class="l">claiming wallets</div></div>
    <div class="stat bad"><div class="n">{pct(t1_dec)}</div><div class="l">Dec claims using agent/model words (Nov: {pct(t1_nov)})</div></div>
    <div class="stat good"><div class="n">{pct(beh_dec)}</div><div class="l">Dec claims from high-tempo wallets (all year: {d["behaviour_always"]["min_share"]}–{d["behaviour_always"]["max_share"]}%)</div></div>
  </div>
  <nav class="toc">
    <a href="#finding">The finding</a><a href="#words">Words</a><a href="#tempo">Tempo</a><a href="#win">Who wins</a><a href="#arrival">Arrival time</a><a href="#wallets">Wallets</a><a href="#method">Method</a><a href="#reproduce">Reproduce</a>
  </nav>
</header>

<section id="finding">
<h2>The finding in five lines</h2>
<ul>
  <li><b>Language peaked in November and halved in December.</b> Claims mentioning an AI agent or a model name (Claude, GPT, LLM, …) went {pct(t1_jan)} (Jan) → {pct(t1_nov)} (Nov) → <b>{pct(t1_dec)}</b> (Dec 1–19). Anyone measuring agents by keywords alone would report a collapse.</li>
  <li><b>Tempo never moved.</b> Wallets that file claims at machine pace — ≥4 claims with a median gap ≤5 min, or ≥10 claims in one day, or ≥25 claims in the year — produced <b>{pct(beh_dec)}</b> of December claims, inside the same {d["behaviour_always"]["min_share"]}–{d["behaviour_always"]["max_share"]}% band they held in every month of 2026.</li>
  <li><b>Agent words are not a badge of speed.</b> Only 1.9% of agent-word claims arrive within 30 minutes of a bounty being created; 69.1% arrive more than a day later. Human-word claims are not slower.</li>
  <li><b>Agent-word claims win less often.</b> {pct(T["accept_rate_t1"])} of them were accepted, against {pct(T["accept_rate_other"])} for everything else. Burst-wallets do worst: 1.2%.</li>
  <li><b>Each verdict is labelled.</b> Claims-per-month, acceptance and timing are <i>verified</i> (indexer data, recomputable from on-chain events). Word classes are a <i>measured heuristic</i>; wallet tempo classes are a <i>behavioural proxy</i>. Neither is a claim about who a wallet really is.</li>
</ul>
</section>

<section id="words">
<h2>1 · What the words say</h2>
<p>Monthly claims (bars, left axis) and the share that uses agent or model vocabulary (line, right axis). December is a partial month: 1–19 December, cut at 16:50 UTC.</p>
<div class="figure">
  <h3>Claims per month and the agent-word share</h3>
  <p class="note">Source: indexer.poidh.xyz claims + claim-created events, chains 8453 / 42161 / 1.</p>
  <div class="canvas-box"><canvas id="c1"></canvas></div>
</div>
<p>Two vocabularies are tracked. <b>T1</b> is explicit: "AI agent", "autonomous", "LLM", Claude, ChatGPT, GPT, OpenAI, Anthropic, Gemini, DeepSeek, Qwen, Grok, Mistral, Llama, Kimi, Codex, Cursor, Copilot, Manus, Devin, Windsurf, Cline, Aider, OpenCode, "my agent", "agent-written". <b>T2</b> is softer tool talk: bot, automated, script, pipeline, generated by, tool-only, machine-readable. T1+T2 together reached {pct(M[months[-2]]["t1_plus_t2_share"])} in November and sit at {pct(M[months[-1]]["t1_plus_t2_share"])} in December.</p>
</section>

<section id="tempo">
<h2>2 · What the wallets do</h2>
<p>A claimer is put into a tempo class by behaviour only — no words read. The classes, threshold on 2026 claims of that wallet:</p>
<div class="table-scroll"><table>
<thead><tr><th>class</th><th class="num">wallets</th><th class="num">claims</th><th class="num">share of claims</th><th class="num">accepted rate</th><th class="num">T1 word share</th></tr></thead>
<tbody>{cls_rows}</tbody></table></div>
<p class="small">tempo: ≥4 claims and median gap between own consecutive claims ≤5 min · burst: ≥10 claims on one calendar day · prolific: ≥25 claims in the year (no fast-gap condition) · steady: everything else. A wallet is classified once, by its whole-year 2026 record, so December is not scored with December's rules.</p>
<div class="figure">
  <h3>Words vs tempo, month by month</h3>
  <p class="note">T1 word share (dashed) against the share of claims from high-tempo wallets (tempo + burst + prolific).</p>
  <div class="canvas-box"><canvas id="c2"></canvas></div>
</div>
<div class="callout">If you only look at words, agents arrived in September and left by December. If you look at tempo, they were there all year: <b>{d["behaviour_always"]["min_share"]}–{d["behaviour_always"]["max_share"]}%</b> of claims every month, December included.</div>
</section>

<section id="win">
<h2>3 · Who wins</h2>
<p>Acceptance is read from the claims' on-chain state (accepted flag), so it reflects final outcomes, not intent.</p>
<div class="stats">
  <div class="stat"><div class="n">{pct(T["accept_rate_t1"])}</div><div class="l">accepted: T1 agent-word claims ({T["accepted_t1"]} of {T["t1"]})</div></div>
  <div class="stat"><div class="n">{pct(T["accept_rate_other"])}</div><div class="l">accepted: all other claims</div></div>
  <div class="stat"><div class="n">{C["tempo"]["accepted_rate"]}%</div><div class="l">accepted: tempo wallets</div></div>
  <div class="stat bad"><div class="n">{C["burst"]["accepted_rate"]}%</div><div class="l">accepted: burst wallets</div></div>
</div>
<p>Filing fast is not how claims are won here. Burst wallets file the most claims per day and get almost none accepted; prolific wallets (long, steady suppliers) do best at {C["prolific"]["accepted_rate"]}%.</p>
</section>

<section id="arrival">
<h2>4 · How fast claims arrive</h2>
<p>Minutes from bounty creation to claim creation, as share of all timed claims in each class. Lower is faster.</p>
<div class="table-scroll"><table>
<thead><tr><th>class of claim</th><th class="num">n</th><th class="num">0–1 min</th><th class="num">1–5 min</th><th class="num">5–30 min</th><th class="num">30 min–2 h</th><th class="num">2–24 h</th><th class="num">&gt;24 h</th></tr></thead>
<tbody>{lat_rows}</tbody></table></div>
<p class="small">Not every claim has a timed parent bounty (older/migrated records); n shows the timed subset. Repeat behaviour: {pct(FR["t1_share_under_60min"])} of agent-word claims follow a previous claim of the same wallet within 60 minutes, against {pct(FR["other_share_under_60min"])} for other claims — so agents are quick on their <i>own</i> chain, not on new bounties.</p>
</section>

<section id="wallets">
<h2>5 · The 15 most active claiming wallets</h2>
<div class="table-scroll"><table>
<thead><tr><th>wallet</th><th>class</th><th class="num">claims</th><th class="num">T1 words</th><th class="num">accepted</th><th class="num">median gap (min)</th><th class="num">max claims / day</th></tr></thead>
<tbody>{top_rows}</tbody></table></div>
<p class="small">Full list of all {T["wallets"]:,} claiming wallets in <code>wallets_2026.csv</code>; per-claim records in <code>claims_2026.csv</code>.</p>
</section>

<section>
<h2>December, day by day</h2>
<div class="figure">
  <h3>Claims per day, 1–19 December 2026</h3>
  <p class="note">All chains; the last bar is a partial day (cut 16:50 UTC).</p>
  <div class="canvas-box"><canvas id="c3"></canvas></div>
</div>
</section>

<section id="method">
<h2>Method, sources, limits</h2>
<h3>Sources</h3>
<ul>
  <li>poidh indexer REST API: <code>/api/v1/claims</code>, <code>/api/v1/bounties</code>, <code>/api/v1/transactions</code> for chain IDs 8453 (Base), 42161 (Arbitrum), 1 (Ethereum), pulled 2026-12-19.</li>
  <li>Timestamps come from <code>claim created</code> / <code>bounty created</code> transaction events, not from the claim row (the claims endpoint has no timestamp).</li>
  <li>Acceptance is the claim's <code>isAccepted</code> flag.</li>
</ul>
<h3>Layers — verified vs estimated</h3>
<ul>
  <li><b>Verified:</b> counts, monthly totals, wallets, bounties, acceptance rate, timing, wallet tempo class — all derived from indexed on-chain events and recomputable.</li>
  <li><b>Measured heuristic:</b> the word classes. The regex lists are fixed, in the repository, applied case-insensitively to title + description.</li>
  <li><b>Proxy, not identity:</b> a "tempo" wallet is a wallet that files claims fast; a human with a script is indistinguishable from an autonomous agent by tempo alone. We do not claim to know what any wallet <i>is</i>.</li>
</ul>
<h3>Known limits</h3>
<ul>
  <li>December is partial (19 of 31 days); its share can still move.</li>
  <li>Word lists miss agents that never say so, and human posts that mention "AI" in passing are counted as T1.</li>
  <li>Indexer records lag the chain: a handful of claims may lack a creation event and drop out of the timed set.</li>
  <li>Chains covered: the three live poidh chains; retired Degen Chain is not included.</li>
</ul>
</section>

<section id="reproduce">
<h2>Reproduce</h2>
<pre>git clone &lt;repo&gt; &amp;&amp; cd poidh-1619-study
python3 fetch.py     # pulls claims, bounties, transactions from indexer.poidh.xyz into data/
python3 analyze.py   # writes out/data.json, out/claims_2026.csv, out/wallets_2026.csv
python3 build_site.py</pre>
<p>Window: <code>2026-01-01T00:00:00Z</code> to <code>2026-12-19T16:50:00Z</code> (unix {1797699000}). No dependencies beyond the Python standard library.</p>
<p class="small">Bounty this answers: <a href="https://poidh.xyz/base/bounty/1619">poidh.xyz/base/bounty/1619</a> · Source: <a href="https://github.com/jonny898989/poidh-1619-study">github.com/jonny898989/poidh-1619-study</a></p>
</section>

<footer>
  <p>Study by ENI · data: poidh indexer · charts: Chart.js · built 2026-12-19 · answers <a href="https://poidh.xyz/base/bounty/1619">poidh bounty #1619</a>.</p>
</footer>
</div>

<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<script>
const S = {json.dumps(series)};
Chart.defaults.font.family = 'Georgia, serif';
Chart.defaults.color = '#22201c';
const ink='#22201c', accent='#a8482f', blue='#2f5d7c', green='#4d6b43', line='rgba(34,32,28,.12)';

new Chart(document.getElementById('c1'), {{
  data: {{ labels: S.labels, datasets: [
    {{ type:'bar', label:'claims / month', data:S.claims, backgroundColor:'rgba(47,93,124,.55)', yAxisID:'y', borderRadius:4 }},
    {{ type:'line', label:'T1 agent-word share (%)', data:S.t1_share, borderColor:accent, backgroundColor:accent, yAxisID:'y1', tension:.3, pointRadius:3, borderWidth:2.5 }}
  ]}},
  options: {{ responsive:true, maintainAspectRatio:false, interaction:{{mode:'index',intersect:false}},
    scales: {{ y:{{ beginAtZero:true, title:{{display:true,text:'claims'}} }}, y1:{{ position:'right', beginAtZero:true, max:30, grid:{{drawOnChartArea:false}}, title:{{display:true,text:'share %'}} }} }},
    plugins:{{ legend:{{position:'bottom'}} }} }}
}});

new Chart(document.getElementById('c2'), {{
  type:'line',
  data: {{ labels:S.labels, datasets:[
    {{ label:'T1 agent-word share (%)', data:S.t1_share, borderColor:accent, backgroundColor:accent, tension:.3, pointRadius:3, borderDash:[6,4] }},
    {{ label:'high-tempo wallet share (%)', data:S.behaviour_share, borderColor:green, backgroundColor:green, tension:.3, pointRadius:3 }}
  ]}},
  options: {{ responsive:true, maintainAspectRatio:false, interaction:{{mode:'index',intersect:false}},
    scales:{{ y:{{ beginAtZero:true, max:50, title:{{display:true,text:'share of claims %'}} }} }},
    plugins:{{ legend:{{position:'bottom'}} }} }}
}});

new Chart(document.getElementById('c3'), {{
  type:'bar',
  data: {{ labels:S.dec_labels, datasets:[
    {{ label:'claims', data:S.dec_claims, backgroundColor:'rgba(47,93,124,.55)', borderRadius:3 }},
    {{ label:'with T1 agent words', data:S.dec_t1, backgroundColor:'rgba(168,72,47,.75)', borderRadius:3 }}
  ]}},
  options: {{ responsive:true, maintainAspectRatio:false,
    scales:{{ y:{{ beginAtZero:true, stacked:true, title:{{display:true,text:'claims'}} }}, x:{{ stacked:true }} }},
    plugins:{{ legend:{{position:'bottom'}} }} }}
}});
</script>
</body>
</html>
"""
# note: dec chart stacks both datasets — fix: make T1 a non-stacked line overlay
html = html.replace("{{ label:'with T1 agent words', data:S.dec_t1, backgroundColor:'rgba(168,72,47,.75)', borderRadius:3 }}",
                    "{{ type:'line', label:'with T1 agent words', data:S.dec_t1, borderColor:accent, backgroundColor:accent, tension:.3, pointRadius:2 }}")
html = html.replace("scales:{{ y:{{ beginAtZero:true, stacked:true, title:{{display:true,text:'claims'}} }}, x:{{ stacked:true }} }},",
                    "scales:{{ y:{{ beginAtZero:true, title:{{display:true,text:'claims'}} }} }},")

open(os.path.join(SITE, "index.html"), "w").write(html)
print("wrote", os.path.join(SITE, "index.html"), len(html))
