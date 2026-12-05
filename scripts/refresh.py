#!/usr/bin/env python3
"""Re-crawl public sources and update data/plugins.json. Never invents entries:
every record is parsed from a source list. Keeps first_seen dates across runs.

This script does not generate HTML. Indexability rules live in build.py,
build_seo.py, build_compare.py, build_collections.py and worker/index.js
(2026-11-21): do not add /compare/*, /alternatives/*, /best-for/*, /best/*
or MCP converter-pair URL batches back into the daily build. Sitemap lastmod
only moves when a page's content hash changes (2026-12-05): listing pages hash their own
content fields plus README enrichment (scripts/listing_quality.content_hash), so the star,
stars_checked and pushed_at updates this script makes every day do NOT move lastmod.
Hashes and dates are stored in data/lastmod.json by build_seo.py.
"""
import json, re, urllib.request, datetime, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Crawled listings we have decided not to carry. Refresh would otherwise re-add
# them from awesome-codex-plugins on the next run. See data/refresh_skips.json.
def load_skips():
  path=os.path.join(ROOT,"data","refresh_skips.json")
  if not os.path.exists(path):
    return set(), set()
  d=json.load(open(path))
  slugs={s.lower() for s in (d.get("slugs") or [])}
  repos={r.rstrip("/").lower() for r in (d.get("repos") or [])}
  return slugs, repos

SOURCES = [("awesome-codex-plugins",
  "https://raw.githubusercontent.com/hashgraph-online/awesome-codex-plugins/main/README.md",
  "https://github.com/hashgraph-online/awesome-codex-plugins")]
CATS = [  # (category, weighted regexes). Highest score wins; ties go to earlier rows.
 ("Security & Governance",[r"\bsecurity\b",r"secret",r"pentest",r"bounty",r"vulnerab",r"governance",r"\bpolicy\b",r"\bctf",r"burp"]),
 ("Usage & Quotas",[r"quota",r"usage limit",r"rate limit",r"token usage",r"\busage\b",r"resets?\b"]),
 ("Review & Testing",[r"\btests?\b",r"\btdd\b",r"\bqa\b",r"code review",r"reviewer",r"\blint",r"verif",r"acceptance"]),
 ("Memory & Context",[r"memory",r"\bcontext\b",r"sessions?\b",r"knowledge graph",r"briefing",r"recall"]),
 ("Messaging & Remote",[r"telegram",r"discord",r"slack",r"iphone",r"\bphone\b",r"\bsms\b",r"\bcalls?\b",r"webhook"]),
 ("Design & Frontend",[r"\bdesign",r"\bcss\b",r"\bui\b",r"frontend",r"\breact\b",r"\bimage",r"sticker",r"\bgif\b",r"terminal ui"]),
 ("Docs, Content & SEO",[r"\bpdf",r"translat",r"\bwrit",r"\bseo\b",r"transcript",r"youtube",r"obsidian",r"\bnotes?\b"]),
 ("Data & Backend",[r"database",r"postgres",r"sql",r"\bdbt\b",r"analytics",r"backend",r"observability",r"telemetry"]),
 ("Deploy & DevOps",[r"deploy",r"hosting",r"docker",r"kubernetes",r"coolify",r"\bpublish",r"bitbucket",r"\bgit\b",r"devops",r"subdomain"]),
 ("Industry Tools",[r"autocad",r"hvac",r"\bcourt",r"legal",r"car rental",r"\bvin",r"contam",r"modding",r"business analysis",r"candidates",r"calendar"]),
 ("Agent Workflows",[r"orchestrat",r"multi-agent",r"workflow",r"pipeline",r"specialist",r"\bsdlc\b",r"spec-",r"\bplanning\b",r"agents?\b"]),
]
OVERRIDES = {  # manual fixes where keyword rules misfire
 "aegis":"Agent Workflows","boss":"Agent Workflows","codex-seo":"Docs, Content & SEO","codex-rg-guard":"Usage & Quotas",
 "data-product-builder-for-dbt":"Data & Backend","contam-tools":"Industry Tools","bgs-modding-superpowers":"Industry Tools",
 "car-rental-business-skills":"Industry Tools","clera":"Industry Tools","burpsuite-mcp-bridge":"Security & Governance",
 "darkmoon":"Security & Governance","damnpdfs":"Docs, Content & SEO","alcove":"Memory & Context","codex-how-to":"Agent Workflows",
 "chatgpt-agent":"Review & Testing","agent-harness-skills":"Agent Workflows","computer-usage-summary":"Data & Backend","stalkchain":"Data & Backend",
 "aiboarding":"Agent Workflows","aident-loadout":"Agent Workflows","codex-tools-bridge":"Agent Workflows","cometchat":"Messaging & Remote",
}
def cat(t, s=""):
  if s in OVERRIDES: return OVERRIDES[s]
  best,score="Other",0
  for n,pats in CATS:
    sc=sum(len(re.findall(p,t,re.I)) for p in pats)
    if sc>score: best,score=n,sc
  return best
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
INSTALL_RX=re.compile(r"^\s*\$?\s*((?:codex|claude)\s+(?:plugin|plugins|mcp)\s+(?:install|add|marketplace add)\s+\S.*|/plugin\s+(?:install|marketplace add)\s+\S.*|npx\s+(?:-y\s+)?skills\s+add\s+\S.*)$")
def install_cmd(readme, link):
  """Return an install command copied verbatim from a fenced code block in the README, or None. Never synthesized."""
  for blk in re.findall(r"```[^\n]*\n(.*?)```", readme, re.S):
    for line in blk.splitlines():
      m=INSTALL_RX.match(line)
      if m and len(m.group(1))<160 and "<" not in m.group(1): return m.group(1).strip()
  return None
def add_stars(out, old):
  """Real GitHub star counts via GraphQL (needs GITHUB_TOKEN or GH_TOKEN). Keeps old values if unavailable."""
  for s,p in out.items():
    for k in ("stars","stars_checked","archived"):
      if k in old.get(s,{}) and k not in p: p[k]=old[s][k]
    for k in ("pushed_at","license","language","install"):
      if k in old.get(s,{}) and k not in p: p[k]=old[s][k]
  tok=os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
  if not tok:
    try:
      import subprocess; tok=subprocess.run(["gh","auth","token"],capture_output=True,text=True,timeout=10).stdout.strip()
    except Exception: tok=""
  if not tok: print("no GitHub token: star counts not refreshed"); return
  items=[]
  for s,p in out.items():
    m=re.match(r"https://github\.com/([^/]+)/([^/#?]+)",p["link"])
    if m: items.append((s,m.group(1),m.group(2).removesuffix(".git")))
  today=datetime.date.today().isoformat(); n=0
  for i in range(0,len(items),25):
    chunk=items[i:i+25]
    q="query{"+" ".join(f'r{j}:repository(owner:{json.dumps(o)},name:{json.dumps(r)}){{stargazerCount isArchived pushedAt licenseInfo{{spdxId name}} primaryLanguage{{name}} rm:object(expression:\"HEAD:README.md\"){{... on Blob{{text}}}}}}' for j,(_,o,r) in enumerate(chunk))+"}"
    try:
      req=urllib.request.Request("https://api.github.com/graphql",json.dumps({"query":q}).encode(),{"Authorization":"bearer "+tok,"Content-Type":"application/json"})
      d=json.load(urllib.request.urlopen(req,timeout=60)).get("data") or {}
    except Exception as ex: print("star fetch failed:",ex); continue
    for j,(s,_,_) in enumerate(chunk):
      r=d.get(f"r{j}")
      if r:
        p=out[s]; p["stars"]=r["stargazerCount"]; p["archived"]=r["isArchived"]; p["stars_checked"]=today; n+=1
        p.pop("link_missing", None)
        p["pushed_at"]=(r.get("pushedAt") or "")[:10] or None
        li=r.get("licenseInfo") or {}; p["license"]=(li.get("spdxId") if li.get("spdxId") not in (None,"NOASSERTION") else None)
        p["language"]=(r.get("primaryLanguage") or {}).get("name")
        # Keep hand-maintained install text (maker edits). Non-crawled listings
        # keep any existing install. Crawled listings keep a multi-line install
        # block, so a two-step Codex marketplace + add command is not replaced
        # by the first matching README line.
        cmd=install_cmd(((r.get("rm") or {}).get("text") or ""), p["link"])
        crawl={name for name,_,_ in SOURCES}
        keep = bool(p.get("install")) and (
            p.get("source") not in crawl or "\n" in str(p.get("install"))
        )
        if not keep:
          p["install"]=cmd
      elif d and f"r{j}" in d:
        # Query succeeded and GitHub has no such repo (not a transport error).
        p=out[s]; p["link_missing"]=True; p["link_checked"]=today
  print(f"stars refreshed for {n}/{len(items)} repos")
def main():
  path=os.path.join(ROOT,"data","plugins.json")
  old={p["slug"]:p for p in json.load(open(path))} if os.path.exists(path) else {}
  today=datetime.date.today().isoformat(); out={}
  skip_slugs, skip_repos = load_skips()
  for name,url,home in SOURCES:
    md=urllib.request.urlopen(url,timeout=30).read().decode()
    m=re.search(r"## Official Plugins(.*?)## Plugin Development",md,re.S)
    sec="Official list"
    for line in m.group(1).splitlines():
      if line.startswith("## Community"): sec="Community list"
      r=re.match(r"- \[(.+?)\]\((https?://[^)]+)\)\s*[-–—]\s*(.+)",line)
      if not r: continue
      n,link,desc=r.groups()
      mk=re.match(r"https://github\.com/([^/]+)",link)
      s=slug(n)
      if s in skip_slugs or link.rstrip("/").lower() in skip_repos: continue
      if s in out: continue
      out[s]={"slug":s,"name":n,"description":desc.strip(),"maker":mk.group(1) if mk else "",
        "link":link,"category":cat(n+" "+desc, s),"source":name,"source_url":home,"source_section":sec,
        "first_seen":old.get(s,{}).get("first_seen",today),"featured":old.get(s,{}).get("featured",False)}
  for s,p in out.items():  # keep fulfillment fields (featured_sub, featured_since...)
    for k,v in old.get(s,{}).items():
      if k.startswith(("featured_","top_spot","belt","verified","sponsor_","homepage","docs")): p[k]=v
    # Hand-written about text and last link check, so a crawl can't wipe them.
    prev=old.get(s,{})
    if prev.get("about") and not p.get("about"): p["about"]=prev["about"]
    if prev.get("link_missing") and "link_missing" not in p:
      p["link_missing"]=prev["link_missing"]
      if prev.get("link_checked"): p["link_checked"]=prev["link_checked"]
  # Keep every listing that didn't come from a crawled source list. Previously only
  # featured-order + editor-added survived, so a hand-added entry with any other
  # source (e.g. maker-submitted) was silently dropped on the next refresh. Prefer
  # source "editor-added" for maker submissions. Crawled-source slugs that left
  # upstream are still dropped on purpose.
  crawl_sources = {name for name, _, _ in SOURCES}
  kept = 0
  for s, p in old.items():
    if s in out: continue
    src = p.get("source")
    if src in crawl_sources: continue
    out[s] = p
    kept += 1
  if kept:
    print(f"kept {kept} non-crawled listings (editor-added/featured-order/maker-submitted/...)")
  add_stars(out, old)
  # Re-apply hand-maintained about/description/install/homepage/docs after the crawl.
  import sys as _sys
  _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
  from listing_overrides import apply_map
  _n=apply_map(out)
  if _n: print(f"applied {_n} listing override fields")
  data=sorted(out.values(),key=lambda p:p["name"].lower())
  json.dump(data,open(path,"w"),indent=1,ensure_ascii=False)
  print(f"{len(data)} plugins written ({len(set(out)-set(old))} new)")
  try:
    import sys as _s; _s.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    from listing_quality import content_hash, load_enrichment
    _e=load_enrichment()
    _chg=[x["slug"] for x in data if x["slug"] in old and content_hash(x,_e.get(x["slug"]))!=content_hash(old[x["slug"]],_e.get(x["slug"]))]
    print(f"listing content changed for {len(_chg)} existing listings (only these, new ones and pages that list them move lastmod)"+(": "+", ".join(_chg[:20]) if _chg else ""))
  except Exception as ex: print("content-change report skipped:",ex)
if __name__=="__main__": main()
