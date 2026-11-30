#!/usr/bin/env python3
"""Freeze a monthly 'best Codex plugins' roundup snapshot from catalog data.

Usage: python3 scripts/make_roundup.py 2026-12 <baseline-git-rev> [as_of YYYY-MM-DD]
Writes data/roundups/<month>.json. The page (scripts/build_roundup.py) renders only from that file,
so the numbers on the page never drift after publishing. Every number comes from data/plugins.json
(GitHub stars / last push from our daily refresh) and the baseline snapshot of data/plugins.json in git.
"""
import json, os, subprocess, sys, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
month, base_rev = sys.argv[1], sys.argv[2]
as_of = dt.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else dt.date.today()
P = json.load(open(os.path.join(ROOT, "data", "plugins.json")))
B = json.loads(subprocess.check_output(["git", "-C", ROOT, "show", f"{base_rev}:data/plugins.json"]))
base_date = subprocess.check_output(["git", "-C", ROOT, "show", "-s", "--format=%ad", "--date=short", base_rev]).decode().strip()
bd = dt.date.fromisoformat(base_date)

def fresh(p, ref):
    try: return (ref - dt.date.fromisoformat((p.get("pushed_at") or "")[:10])).days <= 60
    except Exception: return False
def ok(p, ref): return p.get("install") and not p.get("archived") and fresh(p, ref)
def slim(p, extra=None):
    d = {k: p.get(k) for k in ("slug", "name", "description", "category", "stars", "pushed_at", "license", "install", "link")}
    d["description"] = (d["description"] or "")[:160]
    if extra: d.update(extra)
    return d

cats = sorted({p["category"] for p in P} - {"Other"})
def top3(rows, ref):
    out = {}
    for c in cats:
        ps = sorted([p for p in rows if p["category"] == c and ok(p, ref)], key=lambda p: -(p.get("stars") or 0))[:3]
        if ps: out[c] = ps
    return out
now_top, base_top = top3(P, as_of), top3(B, bd)
bslugs = {c: [p["slug"] for p in v] for c, v in base_top.items()}
A = {p["slug"]: p for p in B}
top = {c: [slim(p, {"was_top3": p["slug"] in bslugs.get(c, []), "in_baseline": p["slug"] in A}) for p in v] for c, v in now_top.items()}
NOW = {p["slug"]: p for p in P}
def why(s):
    p = NOW.get(s)
    if not p: return "no longer listed"
    if p.get("archived"): return "archived"
    if not p.get("install"): return "no install command"
    if not fresh(p, as_of): return "no commit in 60 days"
    if p["category"] != A[s]["category"]: return "moved category"
    return "outranked"
dropped = {c: [{"name": A[s]["name"], "slug": s if s in NOW else None, "why": why(s)} for s in v if s not in [p["slug"] for p in now_top.get(c, [])]] for c, v in bslugs.items()}

growth = []
for p in P:
    a = A.get(p["slug"])
    if a and a.get("stars") is not None and p.get("stars") is not None and not p.get("archived"):
        growth.append(slim(p, {"stars_before": a["stars"], "gain": p["stars"] - a["stars"]}))
growth.sort(key=lambda x: -x["gain"])
new = sorted([p for p in P if p["slug"] not in A and ok(p, as_of)], key=lambda p: -(p.get("stars") or 0))[:10]

snap = {"month": month, "as_of": as_of.isoformat(), "baseline_rev": base_rev, "baseline_date": base_date,
        "catalog_now": len(P), "catalog_baseline": len(B),
        "added_since_baseline": sum(1 for p in P if p["slug"] not in A),
        "filter": "install command in README, not archived, commit in the last 60 days; ranked by GitHub stars; 'Other' skipped",
        "top3": top, "dropped_from_top3": {c: v for c, v in dropped.items() if v},
        "growth": growth[:10], "new": [slim(p, {"first_seen": p.get("first_seen")}) for p in new]}
out = os.path.join(ROOT, "data", "roundups", f"{month}.json")
json.dump(snap, open(out, "w"), indent=1, ensure_ascii=False)
print("wrote", out, "top3 cats", len(top), "growth", len(snap["growth"]), "new", len(snap["new"]))
