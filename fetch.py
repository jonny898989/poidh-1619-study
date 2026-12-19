#!/usr/bin/env python3
"""Holt Claims, Bounties und Transaktionen von 3 Chains aus dem poidh-Indexer (2026)."""
import json, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "https://indexer.poidh.xyz/api/v1"
CH = [8453, 42161, 1]
OUT = os.path.join(os.path.dirname(__file__), "data")

def get(path):
    for i in range(4):
        try:
            req = urllib.request.Request(BASE + path, headers={"User-Agent": "eni-poidh-1619/1.0"})
            return json.load(urllib.request.urlopen(req, timeout=40))
        except Exception as e:
            if i == 3: raise
            time.sleep(1.5 * (i + 1))

def pull(kind, chain, limit=100):
    pages = []
    off = 0
    while True:
        rows = get(f"/{kind}?chainId={chain}&limit={limit}&offset={off}")
        if not rows: break
        pages.append(rows)
        if len(rows) < limit: break
        off += limit
        if off > 200000: break
    out = [r for p in pages for r in p]
    print(kind, chain, len(out), flush=True)
    return out

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as ex:
        jobs = {(k, c): ex.submit(pull, k, c) for k in ("claims", "bounties", "transactions") for c in CH}
    for (k, c), f in jobs.items():
        json.dump(f.result(), open(os.path.join(OUT, f"{k}_{c}.json"), "w"))
    print("done")
