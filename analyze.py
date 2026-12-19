#!/usr/bin/env python3
"""poidh 1619 — Analyse: AI-Agent-Aktivitaet auf poidh 2026. Liest data/*.json, schreibt out/data.json + summary.txt."""
import collections
import datetime
import json
import os
import re
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

CH = (8453, 42161, 1)
CHAIN = {8453: "base", 42161: "arbitrum", 1: "ethereum"}
START = 1767225600  # 2026-01-01T00:00:00Z
NOW = 1797699000    # 2026-12-19T16:50:00Z (cut)

claims = []
for c in CH:
    claims += json.load(open(os.path.join(D, f"claims_{c}.json")))
bounties = []
for c in CH:
    bounties += json.load(open(os.path.join(D, f"bounties_{c}.json")))
tx = []
for c in CH:
    tx += json.load(open(os.path.join(D, f"transactions_{c}.json")))

# ---- join claim creation time from transactions
claim_time = {}
claim_tx = {}
bounty_time = {}
for t in tx:
    a = t.get("action")
    if a == "claim created" and t.get("claimId") is not None:
        claim_time[(t["chainId"], t["claimId"])] = t["timestamp"]
        claim_tx[(t["chainId"], t["claimId"])] = t.get("tx")
    elif a == "bounty created":
        bounty_time[(t["chainId"], t["bountyId"])] = t["timestamp"]

bmeta = {(b["chainId"], b["id"]): b for b in bounties}

# ---- tiers
RE_T1 = re.compile(r"""(?ix)
\b(ai[\s-]?agents?|autonomous|agentic|agent[\s-]?run|agent[\s-]?built|agent[\s-]?written|agent[\s-]?submitted|my\s+agent|the\s+agent|this\s+agent|
llms?|claude|chatgpt|gpt[-\s]?\d|gpt[-\s]?[45]|openai|anthropic|gemini|deepseek|qwen|grok|mistral|llama|kimi|moonshot|codex|cursor|copilot|manus|devin|windsurf|cline|aider|opencode)\b
""")
RE_T2 = re.compile(r"""(?ix)
\b(bot|bots|automated|automation|script|scripted|pipeline|tool[\s-]?only|generated\s+by|written\s+by\s+(an?\s+)?(ai|agent|bot|model)|submitted\s+by\s+(an?\s+)?(ai|agent|bot)|ai[\s-]?assisted|ai[\s-]?generated|machine[\s-]?readable)
\b""")

# explicit "agent credits" = T1 hits that name a model/provider or say agent/LLM explicitly
def text_of(c):
    return ((c.get("title") or "") + " \n " + (c.get("description") or ""))


def hour(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)


def month(ts):
    return hour(ts).strftime("%Y-%m")


# ---- enrich 2026 claims
rows = []
for c in claims:
    key = (c["chainId"], c["id"])
    ts = claim_time.get(key)
    if ts is None or ts < START or ts > NOW:
        continue
    b = bmeta.get((c["chainId"], c["bountyId"]), {})
    bt = bounty_time.get((c["chainId"], c["bountyId"]))
    t = text_of(c)
    t1 = bool(RE_T1.search(t))
    t2 = (not t1) and bool(RE_T2.search(t))
    rows.append({
        "chain": CHAIN.get(c["chainId"], str(c["chainId"])),
        "id": c["id"], "ts": ts, "month": month(ts),
        "owner": (c.get("issuer") or "").lower(),
        "accepted": bool(c.get("isAccepted")),
        "bounty": c["bountyId"],
        "t1": t1, "t2": t2,
        "bounty_ts": bt if bt else None,
        "lat": (ts - bt) if bt and ts >= bt else None,
    })


# ---- behavioural classes (language-free): who claims at machine tempo?
import csv
byw0 = collections.defaultdict(list)
for r in rows:
    byw0[r["owner"]].append(r)
for w in byw0:
    byw0[w].sort(key=lambda x: x["ts"])

def wclass(rs):
    gaps = [rs[i + 1]["ts"] - rs[i]["ts"] for i in range(len(rs) - 1)]
    med = statistics.median(gaps) / 60 if gaps else None
    maxday = max(collections.Counter(hour(r["ts"]).date() for r in rs).values())
    if len(rs) >= 4 and med is not None and med <= 5:
        return "tempo"
    if maxday >= 10:
        return "burst"
    if len(rs) >= 25:
        return "prolific"
    return "steady"

wcls = {w: wclass(rs) for w, rs in byw0.items()}
for r in rows:
    r["cls"] = wcls[r["owner"]]

print("claims 2026 in window:", len(rows))

# ---- monthly table
months = sorted({r["month"] for r in rows})
monthly = []
for m in months:
    rs = [r for r in rows if r["month"] == m]
    a1 = [r for r in rs if r["t1"]]
    a2 = [r for r in rs if r["t2"]]
    acc = [r for r in rs if r["accepted"]]
    monthly.append({
        "month": m, "claims": len(rs),
        "t1": len(a1), "t2": len(a2),
        "t1_share": round(100 * len(a1) / len(rs), 1) if rs else 0,
        "t1_plus_t2_share": round(100 * (len(a1) + len(a2)) / len(rs), 1) if rs else 0,
        "wallets": len({r["owner"] for r in rs}),
        "accepted": len(acc),
        "accepted_rate": round(100 * len(acc) / len(rs), 1) if rs else 0,
        "accepted_rate_t1": round(100 * len([r for r in a1 if r["accepted"]]) / len(a1), 1) if a1 else None,
        "accepted_rate_other": round(100 * len([r for r in rs if r["accepted"] and not r["t1"]]) / (len(rs) - len(a1)), 1) if len(rs) > len(a1) else None,
        "base_share": round(100 * len([r for r in rs if r["chain"] == "base"]) / len(rs), 1),
    })

# ---- wallets
byw = collections.defaultdict(list)
for r in rows:
    byw[r["owner"]].append(r)
wallet_stats = []
for w, rs in byw.items():
    rs.sort(key=lambda x: x["ts"])
    gaps = [rs[i + 1]["ts"] - rs[i]["ts"] for i in range(len(rs) - 1)]
    days = len({hour(r["ts"]).date() for r in rs})
    lats = sorted(x["lat"] for x in rs if x["lat"] is not None)
    wallet_stats.append({
        "w": w, "claims": len(rs), "days": days,
        "t1": sum(1 for r in rs if r["t1"]),
        "accepted": sum(1 for r in rs if r["accepted"]),
        "median_gap_min": round(statistics.median(gaps) / 60, 1) if gaps else None,
        "min_gap_min": round(min(gaps) / 60, 1) if gaps else None,
        "median_lat_min": round(statistics.median(lats) / 60, 1) if lats else None,
        "bounties": len({r["bounty"] for r in rs}),
        "max_per_day": max(collections.Counter(hour(r["ts"]).date() for r in rs).values()),
    })
wallet_stats.sort(key=lambda x: -x["claims"])

# ---- latency distribution by class
def lat_bucket(l):
    if l is None:
        return None
    m = l / 60
    if m < 1: return "0-1m"
    if m < 5: return "1-5m"
    if m < 30: return "5-30m"
    if m < 120: return "30m-2h"
    if m < 1440: return "2-24h"
    return ">24h"

order = ["0-1m", "1-5m", "5-30m", "30m-2h", "2-24h", ">24h"]
lat = {}
for name, sel in (("t1", lambda r: r["t1"]), ("other", lambda r: not r["t1"] and not r["t2"]), ("t2", lambda r: r["t2"])):
    cnt = collections.Counter(lat_bucket(r["lat"]) for r in rows if sel(r))
    tot = sum(cnt.values())
    lat[name] = {"n": tot, "buckets": [round(100 * cnt[b] / tot, 1) if tot else 0 for b in order]}

# ---- fast repeat wallets: share of claims made < 60 min after that wallet's previous claim
fast_t1 = fast_other = 0
cnt_t1 = cnt_other = 0
for w, rs in byw.items():
    rs.sort(key=lambda x: x["ts"])
    for i in range(1, len(rs)):
        gap = rs[i]["ts"] - rs[i - 1]["ts"]
        if rs[i]["t1"]:
            cnt_t1 += 1
            if gap < 3600: fast_t1 += 1
        elif not rs[i]["t2"]:
            cnt_other += 1
            if gap < 3600: fast_other += 1

# ---- December daily
dec = []
day = datetime.date(2026, 12, 1)
while day <= datetime.date(2026, 12, 19):
    rs = [r for r in rows if hour(r["ts"]).date() == day]
    dec.append({"day": day.isoformat()[5:], "claims": len(rs), "t1": sum(1 for r in rs if r["t1"])})
    day += datetime.timedelta(days=1)

# ---- wallets active across months (churn)
wm = collections.defaultdict(set)
for r in rows:
    wm[r["owner"]].add(r["month"])
first_month = {}
last_month = {}
for w, ms in wm.items():
    first_month[w] = min(ms)
    last_month[w] = max(ms)

# ---- top wallets table
top = [x for x in wallet_stats[:20]]
# mark agent-flagged wallets: median gap < 10 min or >= 3 claims with t1
for x in top:
    x["agentish"] = bool((x["median_gap_min"] is not None and x["median_gap_min"] <= 10) or x["t1"] >= 3)

# ---- totals
tot = len(rows)
t1n = sum(1 for r in rows if r["t1"])
t2n = sum(1 for r in rows if r["t2"])
acc_all = sum(1 for r in rows if r["accepted"])
acc_t1 = sum(1 for r in rows if r["accepted"] and r["t1"])
summary = {
    "window": {"start": "2026-01-01", "end": "2026-12-19T16:50Z", "chains": ["base", "arbitrum", "ethereum"]},
    "totals": {"claims": tot, "wallets": len(wallet_stats), "bounties": len({(r["chain"], r["bounty"]) for r in rows}),
               "t1": t1n, "t2": t2n, "t1_share": round(100 * t1n / tot, 1),
               "accepted": acc_all, "accepted_t1": acc_t1,
               "accept_rate_t1": round(100 * acc_t1 / t1n, 1) if t1n else None,
               "accept_rate_other": round(100 * (acc_all - acc_t1) / (tot - t1n), 1) if tot > t1n else None},
    "monthly": monthly,
    "dec_daily": dec,
    "latency": {"order": order, **lat},
    "fast_repeat": {"t1_share_under_60min": round(100 * fast_t1 / cnt_t1, 1) if cnt_t1 else None,
                    "other_share_under_60min": round(100 * fast_other / cnt_other, 1) if cnt_other else None,
                    "t1_n": cnt_t1, "other_n": cnt_other},
    "top_wallets": top,
    "churn": {"wallets_2026": len(wm), "only_one_month": sum(1 for w in wm if len(wm[w]) == 1),
              "active_in_dec": sum(1 for r in rows if r["month"] == "2026-12" for w in [r["owner"]])},
}
# wallets that appear in December and how many of them were already active before Dec
dec_wallets = {r["owner"] for r in rows if r["month"] == "2026-12"}
prior_wallets = {r["owner"] for r in rows if r["month"] < "2026-12"}
summary["churn"]["dec_wallets"] = len(dec_wallets)
summary["churn"]["dec_wallets_seen_before"] = len(dec_wallets & prior_wallets)
summary["churn"]["dec_wallets_new"] = len(dec_wallets - prior_wallets)

# ---- behaviour classes summary
cls_names = ["tempo", "burst", "prolific", "steady"]
beh_names = ["tempo", "burst", "prolific"]
summary["classes"] = {}
for k in cls_names:
    rs = [r for r in rows if r["cls"] == k]
    summary["classes"][k] = {"wallets": len({r["owner"] for r in rs}), "claims": len(rs),
                             "share": round(100 * len(rs) / len(rows), 1),
                             "accepted_rate": round(100 * sum(1 for r in rs if r["accepted"]) / len(rs), 1) if rs else 0,
                             "t1_share": round(100 * sum(1 for r in rs if r["t1"]) / len(rs), 1) if rs else 0}
summary["monthly_behaviour"] = []
for m in months:
    rs = [r for r in rows if r["month"] == m]
    beh = [r for r in rs if r["cls"] in beh_names]
    summary["monthly_behaviour"].append({"month": m, "claims": len(rs), "behaviour": len(beh),
        "behaviour_share": round(100 * len(beh) / len(rs), 1) if rs else 0})
for x in summary["top_wallets"]:
    x["cls"] = wcls.get(x["w"], "steady")
summary["behaviour_always"] = {
    "min_share": min(b["behaviour_share"] for b in summary["monthly_behaviour"]),
    "max_share": max(b["behaviour_share"] for b in summary["monthly_behaviour"])}

# ---- CSVs (audit trail)
with open(os.path.join(OUT, "claims_2026.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["chain", "claim_id", "bounty_id", "claimer", "timestamp_utc", "month", "accepted", "word_t1", "word_t2", "wallet_class", "latency_min"])
    for r in sorted(rows, key=lambda x: x["ts"]):
        w.writerow([r["chain"], r["id"], r["bounty"], r["owner"], hour(r["ts"]).strftime("%Y-%m-%dT%H:%M:%SZ"), r["month"],
                    int(r["accepted"]), int(r["t1"]), int(r["t2"]), r["cls"],
                    "" if r["lat"] is None else round(r["lat"] / 60, 1)])
with open(os.path.join(OUT, "wallets_2026.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["wallet", "class", "claims", "days", "t1_claims", "accepted", "median_gap_min", "max_per_day", "median_latency_min", "distinct_bounties"])
    for x in wallet_stats:
        w.writerow([x["w"], wcls.get(x["w"], "steady"), x["claims"], x["days"], x["t1"], x["accepted"], x["median_gap_min"], x["max_per_day"], x["median_lat_min"], x["bounties"]])

json.dump(summary, open(os.path.join(OUT, "data.json"), "w"), indent=1)

print(json.dumps(summary["totals"], indent=1))
for m in monthly:
    print(m["month"], "claims", m["claims"], "T1", m["t1"], f"({m['t1_share']}%)", "T1+T2", f"{m['t1_plus_t2_share']}%",
          "wallets", m["wallets"], "acc%", m["accepted_rate"], "accT1", m["accepted_rate_t1"], "accOther", m["accepted_rate_other"])
print("latency", json.dumps(lat))
print("fast_repeat", summary["fast_repeat"])
print("churn", summary["churn"])
print("top wallets:")
for x in top[:12]:
    print(" ", x["w"][:12], x["claims"], "t1", x["t1"], "acc", x["accepted"], "gap", x["median_gap_min"], "lat", x["median_lat_min"], "max/day", x["max_per_day"], "agentish", x["agentish"])
