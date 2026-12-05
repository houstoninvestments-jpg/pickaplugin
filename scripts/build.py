#!/usr/bin/env python3
"""Static site generator: data/plugins.json -> dist/ (Cloudflare Pages output dir)."""
import json, os, html, shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Print-style redesign is the default (scripts/redesign.py). REDESIGN=0 builds the old look; OUT=dir overrides output.
PREVIEW=os.environ.get("REDESIGN","1")!="0"; D=os.path.join(ROOT,os.environ.get("OUT","dist"))
P=json.load(open(os.path.join(ROOT,"data","plugins.json")))
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from listing_overrides import apply_list
apply_list(P)
for p in P:
  if p["category"]=="Other": p["category"]="Miscellany"
# TODO(Aaron): paste real Stripe Payment Links here once created in Stripe. Leave "" until then.
# Live Stripe Payment Links (acct_1UUidjAJ19i9R4dz). Sandbox (test-mode) links, for local preview only:
#   featured_monthly: https://buy.stripe.com/test_14AaEZ8TC3vJelQ2ai73G00
#   expedited_review: https://buy.stripe.com/test_bJe5kF4Dmd6j4Lg9CK73G01
# Preview with: STRIPE_PREVIEW=test python3 scripts/build.py   (never deploy that build)
import os as _os
STRIPE={"featured_monthly":"https://buy.stripe.com/aFa14m2Ih7DV2ep15bcQU00","expedited_review":"https://buy.stripe.com/eVqbJ02Ih6zRg5fg05cQU01",
 "top_spot":"https://buy.stripe.com/14A28q82Bgarg5f3djcQU02","belt":"https://buy.stripe.com/00w7sKfv3cYf4mx7tzcQU03",
 "category_sponsor":"https://buy.stripe.com/14A3cu3Mlf6ng5f5lrcQU05","verified":"https://buy.stripe.com/4gMcN45Ute2j1albJPcQU04"}
if _os.environ.get("STRIPE_PREVIEW")=="test":
    STRIPE.update({"featured_monthly":"https://buy.stripe.com/test_14AaEZ8TC3vJelQ2ai73G00","expedited_review":"https://buy.stripe.com/test_bJe5kF4Dmd6j4Lg9CK73G01"})
EMAIL="hello@pickaplugin.com"; e=html.escape
# Founding featured offer (first 10 makers). Spots left = total - claimed.
_founding_path=os.path.join(ROOT,"data","founding.json")
FOUNDING_DATA=json.load(open(_founding_path)) if os.path.exists(_founding_path) else {"spots_total":10,"claimed":[],"price_monthly":29,"regular_price_monthly":49,"trial_days":7,"stripe_payment_link":""}
if FOUNDING_DATA.get("stripe_payment_link"):
  STRIPE["featured_founding"]=FOUNDING_DATA["stripe_payment_link"]
FOUNDING_LEFT=max(0,int(FOUNDING_DATA.get("spots_total",10))-len(FOUNDING_DATA.get("claimed") or []))
FOUNDING_ACTIVE=FOUNDING_LEFT>0
# Editor's picks. Notes paraphrase each project's own README description; not independently audited.
PICKS={"agent-guard":"Hooks that catch secrets before they leak out of an agent session. Local by default, no telemetry. The first thing we'd install.",
 "deja":"Full-text search over the coding sessions already on your disk, across two dozen tools. No model in the loop — just an index.",
 "brooks-lint":"Code review that cites its sources: six classic engineering books, severity labels, and a tech-debt mode.",
 "codex-mem":"Captures and compresses session context so tomorrow's Codex remembers what today's Codex learned.",
 "babeldoc-pdf-translate":"Translates PDFs while keeping the typesetting intact. Bilingual output, your own glossary.",
 "agent-retro":"A weekly slideshow of how you actually use your agents, built locally from your own logs."}
BLURB={"Agent Workflows":"Orchestrators, specialist crews and spec-first pipelines.","Memory & Context":"Things that help an agent remember.",
 "Review & Testing":"Second opinions, test harnesses, gates.","Security & Governance":"Guards, audits and policy.","Usage & Quotas":"Know where your tokens went.",
 "Docs, Content & SEO":"PDFs, transcripts, notes and words.","Design & Frontend":"Pixels, CSS and terminal UIs.","Messaging & Remote":"Reach your agent from your phone.",
 "Deploy & DevOps":"Ship it somewhere.","Data & Backend":"Databases, analytics, telemetry.","Industry Tools":"Niche, specific, often surprising.","Miscellany":"Hard to file, worth a look."}
CSS="""@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600;9..144,800&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap');
:root{--ink:#16130f;--paper:#f3efe6;--rule:#cfc6b4;--mute:#6b6457;--acc:#c8381e}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 'IBM Plex Sans',sans-serif}
a{color:inherit}.w{max-width:1160px;margin:auto;padding:0 28px}.mono{font-family:'IBM Plex Mono',monospace;font-size:12px;letter-spacing:.06em;text-transform:uppercase}
.mast{border-bottom:3px double var(--ink)}.top{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid var(--ink)}
.brand{display:flex;align-items:baseline;justify-content:space-between;padding:18px 0 14px}.brand a.n{font:800 54px/1 Fraunces,serif;letter-spacing:-.02em;text-decoration:none}
.brand a.n i{color:var(--acc);font-style:normal}nav a{margin-left:22px;text-decoration:none}nav a:hover,.row a:hover h3{color:var(--acc)}
.lede{display:grid;grid-template-columns:1.3fr 1fr;gap:48px;padding:44px 0 36px;border-bottom:1px solid var(--ink)}
.lede h1{font:600 46px/1.08 Fraunces,serif;margin:0;letter-spacing:-.015em}.lede h1 em{color:var(--acc)}.lede p{color:var(--mute);margin:16px 0 0;max-width:46ch}
#q{width:100%;border:0;border-bottom:2px solid var(--ink);background:transparent;font:400 22px Fraunces,serif;padding:10px 0;outline:none}#q::placeholder{color:#a39a88}
.cats{margin-top:18px;display:flex;flex-wrap:wrap;gap:6px 14px}.cats button{all:unset;cursor:pointer;font-size:14px;border-bottom:1px solid transparent}.cats button.on{border-color:var(--acc);color:var(--acc)}.cats sup{color:var(--mute);font-size:10px}
.sec{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid var(--ink);padding:36px 0 8px}.sec h2{font:600 28px Fraunces,serif;margin:0}
.picks{display:grid;grid-template-columns:repeat(3,1fr);border-left:1px solid var(--rule)}.pick{padding:22px 22px 26px;border-right:1px solid var(--rule);border-bottom:1px solid var(--rule);text-decoration:none}
.pick .no{color:var(--acc)}.pick h3{font:600 22px/1.2 Fraunces,serif;margin:8px 0}.pick p{margin:0;font-size:15px}.pick .by{color:var(--mute);margin-top:12px}
.slots{display:grid;grid-template-columns:repeat(3,1fr);gap:0;border:1px solid var(--ink);margin-top:18px}.slot{padding:18px 20px;border-right:1px solid var(--ink);text-decoration:none}.slot:last-child{border:0}.slot b{font-family:Fraunces,serif;font-size:18px;display:block}.slot span{color:var(--mute);font-size:14px}
.row{display:grid;grid-template-columns:70px 1fr 190px;gap:20px;padding:14px 0;border-bottom:1px solid var(--rule);text-decoration:none;align-items:baseline}
.row h3{font:600 19px Fraunces,serif;margin:0 0 2px}.row p{margin:0;color:#3d382f;font-size:14.5px}.side+x{}.doc .row p{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.row .c{text-align:right;color:var(--mute)}.row .no{color:var(--mute)}
.doc{display:grid;grid-template-columns:1fr 300px;gap:56px;padding:40px 0 60px}.doc h1{font:800 56px/1.02 Fraunces,serif;margin:10px 0 18px;letter-spacing:-.02em}.doc .d{font:400 22px/1.45 Fraunces,serif}
.side{border-top:3px solid var(--ink);padding-top:14px}.side dl{margin:0}.side dt{margin-top:14px;color:var(--mute)}.side dd{margin:2px 0 0}
.btn{display:inline-block;background:var(--ink);color:var(--paper);padding:12px 20px;text-decoration:none;font-weight:600;margin-top:22px}.btn:hover{background:var(--acc)}
.note{border-left:3px solid var(--acc);padding:4px 0 4px 16px;margin:26px 0;font-style:italic}
.todo{border:1px dashed var(--acc);color:var(--acc);padding:12px 14px;font-size:14px;margin-top:18px}.prose{max-width:680px;padding:40px 0 70px}.prose h1{font:800 48px/1.05 Fraunces,serif;margin:0 0 20px}.prose h3{font:600 22px Fraunces,serif;margin:34px 0 6px}.price{font:600 40px Fraunces,serif}
footer{border-top:3px double var(--ink);padding:22px 0 40px;color:var(--mute);font-size:13px;display:flex;justify-content:space-between;gap:30px}
.fband{background:var(--ink);color:var(--paper);margin:26px 0 0;padding:26px 26px 28px}.fband .hd{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid #4a443a;padding-bottom:12px}
.fband .hd h2{font:600 26px Fraunces,serif;margin:0}.fband .hd a{color:#e9b8ab}.fgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:18px}
.fcard{display:flex;flex-direction:column;background:#211d17;border:1px solid #4a443a;padding:22px;text-decoration:none;color:var(--paper);min-height:230px;transition:border-color .15s}.fcard:hover{border-color:var(--acc)}
.badge{display:inline-block;background:var(--acc);color:#fff;font:500 11px 'IBM Plex Mono',monospace;letter-spacing:.1em;text-transform:uppercase;padding:3px 8px;align-self:flex-start}
.fcard h3{font:800 30px/1.08 Fraunces,serif;margin:14px 0 8px;letter-spacing:-.01em}.fcard p{margin:0;color:#d8d0c0;font-size:15px}.fcard .by{margin-top:auto;padding-top:16px;color:#a39a88}
.fcard.open{border-style:dashed;background:transparent}.fcard.open h3{color:#fff}.fcard .cta{margin-top:auto;padding-top:16px;color:#fff;font-weight:600}.fcard .cta b{color:#e9b8ab}
.fpin{border:2px solid var(--ink);margin:14px 0 4px}.fpin .row{border-bottom:0;padding:16px 14px;background:#fbf8f1}.fpin .row+.row{border-top:1px solid var(--rule)}
.fopen{display:flex;justify-content:space-between;gap:16px;align-items:center;border:1px dashed var(--acc);padding:12px 14px;margin:14px 0 4px;font-size:14px;text-decoration:none}.fopen b{color:var(--acc)}
.mine{font-size:13px;color:var(--mute);margin:14px 0 0}.mine a{color:var(--acc)}.shelves{display:flex;flex-wrap:wrap;gap:8px 18px;padding:14px 0 4px;font-size:14px}
.faq h3{margin-top:26px}.where li{margin:6px 0}.slotstat{display:flex;gap:10px;margin:18px 0}.slotstat span{flex:1;border:1px solid var(--ink);padding:12px;text-align:center}.slotstat .taken{background:var(--ink);color:var(--paper)}
@media(max-width:800px){.fgrid{grid-template-columns:1fr}.lede,.doc{grid-template-columns:1fr}.picks,.slots{grid-template-columns:1fr}.row{grid-template-columns:44px 1fr}.side+x{}.doc .row p{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.row .c{display:none}.brand a.n{font-size:38px}}
.belt{border-bottom:1px solid var(--ink);background:#ebe5d8;overflow:hidden}.bhd{display:flex;justify-content:space-between;max-width:1160px;margin:auto;padding:7px 28px 0;font-family:'IBM Plex Mono',monospace;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--mute)}.bhd a{color:var(--acc);text-decoration:none}
.btrack{display:flex;width:max-content;padding:8px 0 12px;animation:belt 70s linear infinite}.belt:hover .btrack,.btrack:focus-within{animation-play-state:paused}
.brow{display:flex;gap:12px;padding-right:12px}@keyframes belt{to{transform:translateX(-50%)}}
.bc{flex:0 0 230px;display:flex;flex-direction:column;gap:2px;padding:10px 14px;border:1px solid var(--ink);background:var(--paper);text-decoration:none;transition:transform .2s,border-color .2s}.bc:hover{transform:translateY(-2px);border-color:var(--acc)}
.bc b{font:600 17px/1.15 Fraunces,serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.bc .bd{font-size:12.5px;color:var(--mute);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bc .bl{font:500 10px 'IBM Plex Mono',monospace;letter-spacing:.1em;text-transform:uppercase;align-self:flex-start;padding:1px 6px}
.bc.paid .bl{background:var(--acc);color:#fff}.bc.pk .bl{border:1px solid var(--ink)}.bc.open{border-style:dashed;border-color:var(--acc);background:transparent}.bc.open .bl,.bc.open b{color:var(--acc)}
@media(prefers-reduced-motion:reduce){.btrack{animation:none;overflow-x:auto;width:auto}.brow[aria-hidden]{display:none}}
.hero{display:block;margin-top:26px;padding:34px 34px 30px;border:3px solid var(--ink);background:#fbf8f1;text-decoration:none;position:relative}.hero h2{font:800 52px/1.02 Fraunces,serif;margin:14px 0 10px;letter-spacing:-.02em}.hero h2 a{text-decoration:none}.hero p{font:400 20px/1.45 Fraunces,serif;max-width:62ch;margin:0}.hero .by{display:block;margin-top:14px;color:var(--mute)}
.hbtn{display:inline-block;margin-top:18px;background:var(--ink);color:var(--paper);padding:11px 18px;font-weight:600;text-decoration:none}.hero:hover .hbtn{background:var(--acc)}.hero.open{border-style:dashed;border-color:var(--acc);background:transparent}.hero.open h2{color:var(--ink)}
.spons{display:grid;grid-template-columns:200px 1fr;gap:4px 20px;align-items:baseline;border:2px solid var(--ink);background:#fbf8f1;padding:14px 16px;margin:14px 0 0;text-decoration:none}.spons b{font:600 20px Fraunces,serif}.spons span:last-child{grid-column:2;color:var(--mute);font-size:14px}.spons.open{border:1px dashed var(--acc);background:transparent}.spons.open b{color:var(--acc)}
.vchk{font:500 11px 'IBM Plex Mono',monospace;letter-spacing:.06em;color:#1d6b3a;border:1px solid #1d6b3a;padding:1px 6px;margin-left:8px;vertical-align:middle;white-space:nowrap}.vbig{color:#1d6b3a;font-weight:600;margin:0 0 12px}.vbig .mono{color:var(--mute);font-weight:400;font-size:11px}
.ladder{border-top:3px solid var(--ink);margin-top:26px}.tier{display:grid;grid-template-columns:1fr 150px 230px;gap:24px;padding:22px 0;border-bottom:1px solid var(--rule);align-items:start}.tier h3{margin:0 0 4px !important}.tier .pr{font:600 30px Fraunces,serif}.tier .pr small{display:block;font:400 12px 'IBM Plex Mono',monospace;color:var(--mute);text-transform:uppercase;letter-spacing:.06em}.tier .st{font-size:14px;color:var(--mute)}.tier .btn{margin-top:6px}.tier.soon{opacity:.7}
@media(max-width:800px){.tier{grid-template-columns:1fr}.hero h2{font-size:36px}.spons{grid-template-columns:1fr}.spons span:last-child{grid-column:1}}"""
def layout(title,body,depth=0,desc="An independent, hand-edited catalog of ChatGPT and Codex plugins.",robots=None):
  r="../"*depth
  _rb=f'<meta name=robots content="{e(robots)}">' if robots else ""
  return f"""<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>{e(title)}</title>
<meta name=description content="{e(desc)}">{_rb}<link rel=stylesheet href="{r}style.css"></head><body><div class=w>
<header class=mast><div class="top mono"><span>Independent · not affiliated with OpenAI</span><span>{len(P)} plugins catalogued</span></div>
<div class=brand><a class=n href="{r}index.html">PickA<i>Plugin</i></a><nav><a href="{r}index.html#catalog">Catalog</a><a href="{r}submit.html">Submit</a><a href="{r}featured.html" style="color:var(--acc);font-weight:600">Get featured</a><a href="{r}advertise.html">Advertise</a><a href="{r}about.html">About</a></nav></div></header></div>
{belt(r)}<div class=w>
{body}<footer><span>PickAPlugin is an independent catalog. Not affiliated with, endorsed by, or sponsored by OpenAI. ChatGPT and Codex are trademarks of OpenAI. Listings come from public sources — read the code before you install anything.</span><span><a href="{r}advertise.html">Advertise</a> · <a href="{r}privacy.html">Privacy</a> · <a href="{r}terms.html">Terms</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></span></footer></div></body></html>"""
idx={p["slug"]:i+1 for i,p in enumerate(P)}
def num(p): return f"No.{idx[p['slug']]:03d}"
def row(p,pre="p/"): return f'<a class=row href="{pre}{p["slug"]}.html" data-c="{e(p["category"])}"><span class="no mono">{num(p)}</span><span><h3>{e(p["name"])}{vmark(p)}</h3><p>{e(p["description"])}</p></span><span class="c mono">{e(p["category"])}</span></a>'
def slug(c): return "".join(ch if ch.isalnum() else "-" for ch in c.lower()).replace("--","-").replace("--","-").strip("-")
def pinrow(p,pre): return f'<a class=row style="grid-template-columns:110px 1fr" href="{pre}{p["slug"]}.html"><span class=badge>Featured</span><span><h3>{e(p["name"])}</h3><p>{e(p["description"])}</p></span></a>'
def pinned(cat,pre,r):
  fs=[p for p in FEAT if p["category"]==cat]
  if fs: return '<div class=fpin>'+"".join(pinrow(p,pre) for p in fs)+'</div>'
  if OPEN: return f'<a class=fopen href="{r}featured.html"><span><b>Featured spot open in {e(cat)}.</b> Pin your plugin here, above every list in this category.</span><span class=mono>{feat_price_short()} →</span></a>'
  return ""
def pay(key,label,price):
  if STRIPE.get(key): return f'<a class=btn href="{STRIPE[key]}">{label} — {price}</a>'
  return f'<div class=todo>TODO: Stripe Payment Link for “{label}” ({price}) isn\'t connected yet, so payments aren\'t live. Until then, email <a href="mailto:{EMAIL}">{EMAIL}</a>.</div>'
def feat_price_short():
  return f"$29/mo founding · {FOUNDING_LEFT} of 10 left" if FOUNDING_ACTIVE else "$49/mo"
def founding_cta(label="Claim a founding featured spot"):
  """Primary CTA while founding spots remain. Prefers Stripe founding link; else email."""
  if not FOUNDING_ACTIVE:
    return pay("featured_monthly","Claim a featured slot","$49/month") if OPEN else f'<p><b>All three slots are taken.</b> Email <a href="mailto:{EMAIL}?subject=Featured%20waitlist">{EMAIL}</a> and we\'ll tell you the moment one frees up.</p>'
  if STRIPE.get("featured_founding"):
    return pay("featured_founding",label,"$29/mo for life · first week free")
  return (f'<p><b>{FOUNDING_LEFT} of 10 founding spots left.</b> Self-serve founding checkout is being set up. '
          f'Email <a href="mailto:{EMAIL}?subject=Founding%20featured%20spot">{EMAIL}</a> with your plugin URL to claim one now — we\'ll send the payment link.</p>')
shutil.rmtree(D,ignore_errors=True); os.makedirs(D+"/p"); open(D+"/style.css","w").write(CSS)
FEAT=[p for p in P if p.get("featured")][:3]; OPEN=3-len(FEAT)
by={p["slug"]:p for p in P}; cats=sorted({p["category"] for p in P},key=lambda c:(c=="Miscellany",c))
exec(open(os.path.join(ROOT,"scripts","build_collections.py")).read())
count={c:sum(p["category"]==c for p in P) for c in cats}
# ---- paid placements beyond Featured (see scripts/fulfill.py) ----
TOP=[p for p in P if p.get("top_spot")][:1]
BELT=[p for p in P if p.get("belt")][:12]; BELT_OPEN=12-len(BELT)
SPONS={}
for p in P:
  if p.get("sponsor_category") and p["sponsor_category"] not in SPONS: SPONS[p["sponsor_category"]]=p
def vmark(p): return ' <span class=vchk title="Verified by maker (paid badge)">✓ Verified by maker</span>' if p.get("verified") else ""
PK=[x for x in PICKS if x in by]
def belt(r):
  paid=[f'<a class="bc paid" href="{r}p/{p["slug"]}.html"><span class=bl>On the Belt</span><b>{e(p["name"])}</b><span class=bd>{e(p["description"][:70])}</span></a>' for p in BELT]
  ps={p["slug"] for p in BELT}
  picks=[f'<a class="bc pk" href="{r}p/{s}.html"><span class=bl>Editor\'s pick, unpaid</span><b>{e(by[s]["name"])}</b><span class=bd>{e(by[s]["category"])}</span></a>' for s in PK if s not in ps][:max(0,BELT_OPEN-1) if BELT_OPEN else 0]
  opens=[f'<a class="bc open" href="{r}advertise.html#belt"><span class=bl>Open slot</span><b>Your plugin here</b><span class=bd>$19/mo · labelled “On the Belt”</span></a>'] if BELT_OPEN else []
  t="".join(paid+picks+opens)
  return f'<div class=belt aria-label="On the Belt: paid placements (labelled) and unpaid editor\'s picks"><div class=bhd mono><span>On the Belt</span><a href="{r}advertise.html#belt">Put your plugin on the belt · $19/mo</a></div><div class=btrack><div class=brow>{t}</div><div class=brow aria-hidden=true>{t}</div></div></div>'
def topspot():
  if TOP:
    p=TOP[0]; w=p.get("top_spot_note") or p["description"]
    return f'<section class=hero><span class=badge>The Top Spot · Paid placement</span><h2><a href="p/{p["slug"]}.html">{e(p["name"])}</a></h2><p>{e(w)}</p><span class="mono by">by {e(p["maker"])} · {e(p["category"])}</span><a class=hbtn href="p/{p["slug"]}.html">See the plugin →</a></section>'
  p=by[PK[0]]
  return f'<section class=hero><span class=badge>Editor\'s pick · unpaid</span><h2><a href="p/{p["slug"]}.html">{e(p["name"])}</a></h2><p>{e(PICKS[p["slug"]])}</p><span class="mono by">by {e(p["maker"])} · {e(p["category"])}</span><a class=hbtn href="p/{p["slug"]}.html">See the plugin →</a><a href="advertise.html#top" style="display:block;margin-top:10px;font-size:12px;opacity:.7;color:inherit">This spot is available →</a></section>'
def sponsor(c):
  p=SPONS.get(c)
  if p: return f'<a class=spons href="../p/{p["slug"]}.html"><span class=mono>Presented by · sponsor</span><b>{e(p["name"])}</b><span>{e(p["description"][:120])}</span></a>'
  return f'<a class="spons open" href="../advertise.html#sponsor"><span class=mono>Presented by · open</span><b>Sponsor the {e(c)} shelf</b><span>One sponsor per category, labelled. $29/mo →</span></a>'
picks="".join(f'<a class=pick href="p/{s}.html"><span class="no mono">Pick {i+1:02d} · {e(by[s]["category"])}</span><h3>{e(by[s]["name"])}</h3><p>{e(n)}</p><div class="by mono">by {e(by[s]["maker"])}</div></a>' for i,(s,n) in enumerate(PICKS.items()) if s in by)
feat=FEAT
slots="".join(f'<a class=slot href="p/{p["slug"]}.html"><span class=mono>Featured</span><b>{e(p["name"])}</b><span>{e(p["description"][:90])}</span></a>' for p in feat)+(f'<a class=slot href="featured.html" style="grid-column:span {3-len(feat)}"><span class=mono>Sponsored · {3-len(feat)} of 3 slots open</span><b>Built a plugin? Put it here — {("founding $29/mo · "+str(FOUNDING_LEFT)+" of 10 left") if FOUNDING_ACTIVE else "$49/mo"}.</b><span>Clearly labelled, never touches our picks or the catalog order. Cancel anytime.</span></a>' if len(feat)<3 else "")
def fband(r):
  cards="".join(f'<a class=fcard href="{r}p/{p["slug"]}.html"><span class=badge>Featured</span><h3>{e(p["name"])}</h3><p>{e(p["description"][:150])}</p><span class="by mono">by {e(p["maker"])} · {e(p["category"])}</span></a>' for p in FEAT)
  fs={p["slug"] for p in FEAT}; top=None if TOP else PK[0]
  fill=[s for s in PK if s not in fs and s!=top][:max(0,OPEN-1)]
  cards+="".join(f'<a class=fcard href="{r}p/{s}.html"><span class=badge>Editor\'s pick · unpaid</span><h3>{e(by[s]["name"])}</h3><p>{e(PICKS[s][:150])}</p><span class="by mono">by {e(by[s]["maker"])} · {e(by[s]["category"])}</span></a>' for s in fill)
  if OPEN: cards+=f'<a class="fcard open" href="{r}featured.html"><span class="mono" style="color:#e9b8ab">Featured slot · open</span><h3>Feature your<br>plugin here.</h3><p>The first thing every visitor sees, plus the top of your category page and every related list.</p><span class=cta>Claim this slot · <b>{feat_price_short()}</b> →</span></a>'
  return f'<section class=fband><div class=hd><h2>Featured</h2><span class=mono>Paid placements labelled “Featured” · picks are unpaid · <a href="{r}featured.html">how it works</a></span></div><div class=fgrid>{cards}</div></section>'
if PREVIEW: exec(open(os.path.join(ROOT,"scripts","redesign.py")).read())
dates=sorted({p["first_seen"] for p in P}); new=[p for p in P if len(dates)>1 and p["first_seen"]>dates[0]][-10:]
newsec=f'<div class=sec><h2>Fresh in the catalog</h2><span class=mono>added since {dates[0]}</span></div>'+"".join(row(p) for p in new) if new else ""
chips='<button class=on data-c="">Everything</button>'+"".join(f'<button data-c="{e(c)}">{e(c)}<sup>{count[c]}</sup></button>' for c in cats)
shelves='<div class=shelves><span class=mono>Shelves:</span>'+"".join(f'<a href="c/{slug(c)}.html">{e(c)}</a>' for c in cats)+'</div>'
home=topspot()+fband("")+f"""<section class=lede><div><span class="mono" style="color:var(--acc)">The catalog · Issue 01</span><h1>Plugins for ChatGPT &amp; Codex, <em>sorted by a person</em>, not a leaderboard.</h1>
<p>We read the lists so you don't have to. Every plugin here links back to its source. A few we'd actually install are marked as picks.</p></div>
<div><label class=mono for=q>Search {len(P)} plugins</label><input id=q placeholder="memory, PDF, secret scanning…"><div class=cats>{chips}</div></div></section>
<div class=sec><h2>Editor's picks</h2><span class=mono>Chosen from each project's own description · not audited</span></div><div class=picks>{picks}</div>
{newsec}
<div class=sec id=catalog><h2>The full catalog</h2><span class=mono id=n></span></div>{shelves}<div id=list>{"".join(row(p) for p in P)}</div>
<script>let c="",q=document.getElementById('q'),rs=[...document.querySelectorAll('#list .row')];function f(){{let t=q.value.toLowerCase(),n=0;rs.forEach(x=>{{let ok=(!c||x.dataset.c==c)&&x.textContent.toLowerCase().includes(t);x.style.display=ok?'':'none';n+=ok}});document.getElementById('n').textContent=n+' of {len(P)} shown'}}
q.oninput=f;document.querySelectorAll('.cats button').forEach(b=>b.onclick=()=>{{document.querySelectorAll('.cats button').forEach(z=>z.classList.remove('on'));b.classList.add('on');c=b.dataset.c;f();document.getElementById('catalog').scrollIntoView({{behavior:'smooth'}})}});f()</script>"""
if PREVIEW: home=preview_home()
open(D+"/index.html","w").write(layout("PickAPlugin — an independent catalog of ChatGPT & Codex plugins",home))
SITE_URL="https://pickaplugin.com"
def ghfacts(p):
  out=""
  if p.get("pushed_at"): out+=f'<dt class=mono>Last push to GitHub</dt><dd>{e(p["pushed_at"])}</dd>'
  if p.get("license"): _h=coll_href("license",p["license"]); out+=f'<dt class=mono>License</dt><dd>'+(f'<a href="{_h}">{e(p["license"])}</a>' if _h else e(p["license"]))+'</dd>'
  if p.get("language"): _h=coll_href("language",p["language"]); out+=f'<dt class=mono>Main language</dt><dd>'+(f'<a href="{_h}">{e(p["language"])}</a>' if _h else e(p["language"]))+'</dd>'
  if p.get("archived"): out+='<dt class=mono>Status</dt><dd>Archived on GitHub</dd>'
  return out
def installbox(p):
  if not p.get("install"): return ""
  return f'<div style="margin-top:18px"><span class=mono>Install (copied from the project README)</span><pre class=code>{e(p["install"])}</pre><span class=mono style="color:var(--mute);font-size:9px">Check the README for the current steps · read the code first</span></div>'
def claimbox(p):
  return f'''<div class=box id=claim><span class="mono" style="color:var(--acc)">Free · for makers</span><h3>Is this your plugin? Claim this listing.</h3>
<p>Tell us it's yours and what to fix. Claiming is free. We'll check that you own or maintain the repo before changing anything.</p>
<form method=post action="/api/claim"><input type=hidden name=slug value="{e(p["slug"])}">
<label class=mono>Your email<input type=email name=email required autocomplete=email></label>
<label class=mono>GitHub handle<input name=github required pattern="@?[A-Za-z0-9-]{{1,39}}" placeholder="{e(p["maker"] or "your-handle")}"></label>
<label class=mono>Corrections (optional)<textarea name=corrections maxlength=2000 placeholder="Better description, wrong category, new link…"></textarea></label>{HONEY}{ts()}<button>Claim it free</button></form></div>'''
def badge_snippets(sl,alt="Listed on PickAPlugin"):
  img=f'{SITE_URL}/badge/{sl}.svg'; url=f'{SITE_URL}/p/{sl}' if sl not in ("listed","listed-light","listed-dark") else SITE_URL
  return (f'[![{alt}]({img})]({url})', f'<a href="{url}"><img src="{img}" alt="{alt}" height="20"></a>')
BADGE_JS='<script>function cpy(b){navigator.clipboard.writeText(b.previousElementSibling.textContent).then(()=>{b.textContent="Copied";setTimeout(()=>b.textContent="Copy",1500)})}</script>'
def _snip(label,t): return f'<p class=mono style="margin:10px 0 0">{label}</p><pre class=code>{e(t)}</pre><button type=button onclick="cpy(this)" style="margin-top:0">Copy</button>'
def badgebox(p):
  alt=_blabel(p)+" PickAPlugin"; md,ht=badge_snippets(p["slug"],alt)
  return f'''<div class=box id=badge><span class=mono>Get your badge</span><h3>Made this? Show it's listed.</h3><p><img src="../badge/{p["slug"]}.svg" alt="{e(alt)}" height=20> &nbsp; <img src="../badge/{p["slug"]}-light.svg" alt="{e(alt)} (light)" height=20></p><p>Free, optional, and it links back to this page. Paste one of these into your README or site:</p>{_snip("Markdown (README)",md)}{_snip("HTML (your site)",ht)}<p style="margin-top:10px">Light version: add <code>-light</code> before <code>.svg</code>. <a href="../badge.html">More styles →</a></p>{BADGE_JS}</div>'''
# ---- "Listed on PickAPlugin" badges (static SVGs; old URLs kept working) ----
_CW={**{c:6.1 for c in "abcdeghknopqsuvxyz"},**{c:3.1 for c in "fijlrt"},"m":9.7,"w":8.2," ":3.5,"'":2.7,"·":3.5,
 **{c:7.4 for c in "ABCDEFGHKNOPQRSUVXYZ"},"I":4.3,"J":4.6,"L":6.2,"M":8.6,"T":6.8,"W":10.2}
def _tw(t,bold=False): return round(sum(_CW.get(c,6.6) for c in t)*(1.07 if bold else 1),1)
_PLUG='<g transform="translate(6 4)" fill="{c}"><rect x="2.5" y="0" width="1.6" height="4" rx=".6"/><rect x="7.9" y="0" width="1.6" height="4" rx=".6"/><path d="M0 3.6h12v2.6a4.6 4.6 0 0 1-4.6 4.6h-.5V12h-1.8v-1.2h-.5A4.6 4.6 0 0 1 0 6.2z"/></g>'
def badge_svg(left,right="PickAPlugin",lbg="#14171f",lfg="#f4efe1",rbg="#1f3a8a",rfg="#ffffff",stroke=None):
  lt=_tw(left); rt=_tw(right,True); lw=round(24+lt+7); rw=round(rt+16); w=lw+rw
  st=f'<rect x=".5" y=".5" width="{w-1}" height="19" rx="3.5" fill="none" stroke="{stroke}"/>' if stroke else ""
  return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="20" viewBox="0 0 {w} 20" role="img" aria-label="{e(left)} {e(right)}">'
    f'<title>{e(left)} {e(right)}</title><clipPath id="r"><rect width="{w}" height="20" rx="4"/></clipPath><g clip-path="url(#r)">'
    f'<rect width="{lw}" height="20" fill="{lbg}"/><rect x="{lw}" width="{rw}" height="20" fill="{rbg}"/></g>{st}'
    +_PLUG.format(c=lfg)+
    f'<g font-family="Verdana,DejaVu Sans,Geneva,sans-serif" font-size="11" text-rendering="geometricPrecision">'
    f'<text x="24" y="14" fill="{lfg}" textLength="{lt}" lengthAdjust="spacingAndGlyphs">{e(left)}</text>'
    f'<text x="{lw+8}" y="14" fill="{rfg}" font-weight="bold" textLength="{rt}" lengthAdjust="spacingAndGlyphs">{e(right)}</text></g></svg>')
BADGE_DARK=dict(); BADGE_LIGHT=dict(lbg="#ffffff",lfg="#14171f",stroke="#cfc6ad")
os.makedirs(D+"/badge",exist_ok=True)
def _blabel(p): return "Featured on" if p.get("featured") else ("Editor's pick on" if p["slug"] in PICKS else "Listed on")
for p in P:
  open(f'{D}/badge/{p["slug"]}.svg',"w").write(badge_svg(_blabel(p)))
  open(f'{D}/badge/{p["slug"]}-light.svg',"w").write(badge_svg(_blabel(p),**BADGE_LIGHT))
open(D+"/badge/listed-light.svg","w").write(badge_svg("Listed on",**BADGE_LIGHT))
open(D+"/badge/listed-dark.svg","w").write(badge_svg("Listed on"))
open(D+"/badge/mcp.svg","w").write(badge_svg("MCP server",rbg="#1f3a8a"))
_ex=next((p for p in P if p["slug"] in ("context7",)),P[0]); _xs=_ex["slug"]
def _pre(t): return f'<pre class=code>{e(t)}</pre>'
open(D+"/badge.html","w").write(layout("Add a 'Listed on PickAPlugin' badge — PickAPlugin",f"""<div class=prose><span class=mono style="color:var(--acc)">Free, for listed plugins</span><h1>Add a badge</h1>
<p style="font-size:19px">If your plugin or MCP server is on PickAPlugin, you can show it in your README or on your site. It's free, optional, and just links to your listing.</p>
<h3>Light</h3><p><img src="badge/listed-light.svg" alt="Listed on PickAPlugin" height=20></p>
<h3>Dark</h3><p style="background:#111;padding:10px;display:inline-block"><img src="badge/listed-dark.svg" alt="Listed on PickAPlugin" height=20></p>
<h3>Find your listing URL</h3><p>Every listing lives at <code>{SITE_URL}/p/&lt;your-slug&gt;</code>. For example, {e(_ex["name"])} is at <a href="p/{_xs}.html">{SITE_URL}/p/{_xs}</a>. Search the <a href="index.html#catalog">catalog</a> to find yours. Not listed yet? <a href="submit.html">Submit it free</a>.</p>
<p>Your listing page also has a ready-made snippet with your slug filled in.</p>
<h3>Markdown (README)</h3>{_pre(f"[![Listed on PickAPlugin]({SITE_URL}/badge/listed-light.svg)]({SITE_URL}/p/{_xs})")}
<p>Dark version:</p>{_pre(f"[![Listed on PickAPlugin]({SITE_URL}/badge/listed-dark.svg)]({SITE_URL}/p/{_xs})")}
<h3>HTML (your site)</h3>{_pre(f'<a href="{SITE_URL}/p/{_xs}"><img src="{SITE_URL}/badge/listed-light.svg" alt="Listed on PickAPlugin" height="20"></a>')}
<p>Auto light/dark on GitHub:</p>{_pre(f'<a href="{SITE_URL}/p/{_xs}"><picture><source media="(prefers-color-scheme: dark)" srcset="{SITE_URL}/badge/listed-dark.svg"><img src="{SITE_URL}/badge/listed-light.svg" alt="Listed on PickAPlugin" height="20"></picture></a>')}
<p>Rather link to the homepage? Swap the link for <code>{SITE_URL}</code>.</p>
<p class=mono>Swap <code>{_xs}</code> for your own slug. The badge only says you're listed. It isn't a review or a ranking.</p></div>""",0,"Free 'Listed on PickAPlugin' badge for your README or site, in light and dark, with copy-paste Markdown and HTML."))
open(D+"/badge/listed.svg","w").write(badge_svg("Listed on")); open(D+"/badge/editors-pick.svg","w").write(badge_svg("Editor's pick on"))
_msg=lambda t,h,body: open(f"{D}/{t}.html","w").write(layout(h+" — PickAPlugin",f'<div class=prose><h1>{h}</h1>{body}<p><a href="index.html">← Back to the catalog</a></p></div>',robots="noindex, nofollow"))
_msg("claimed","Thanks, we got your claim",'''<p style="font-size:19px">We'll verify that you own or maintain the repo, usually by checking that your GitHub handle matches the project's owner or contributors, then apply any corrections and reply by email.</p>
<p>Claiming is free and always will be. If you later want more visibility, there are clearly labelled paid options on the <a href="advertise.html">advertise page</a>, but you don't need any of them.</p>'''+(f'''<p>One you might like: while they last, our first 10 featured makers get the <a href="featured.html">featured spot</a> at <b>$29/mo for life</b> (normally $49), with the first week free. {FOUNDING_LEFT} of 10 founding spots are left. Traffic is still early, so we won't promise numbers.</p>''' if FOUNDING_ACTIVE else '')+'''<p id=back></p>
<script>let s=new URLSearchParams(location.search).get("s");if(s&&/^[a-z0-9-]+$/.test(s))document.getElementById("back").innerHTML='<a href="/p/'+s+'">← Back to your listing</a>'</script>''')
_msg("subscribed","Almost done: check your inbox","<p style='font-size:19px'>We just sent you a confirmation email. Click the link in it to start getting new MCP servers &amp; plugins, once a week. Nothing arrives until you confirm.</p><p>Not there in a few minutes? Check spam, or email <a href='mailto:hello@pickaplugin.com'>hello@pickaplugin.com</a>.</p>")
_msg("confirm","Confirm your subscription","""<p style='font-size:19px'>One click and you're on the list: new MCP servers &amp; plugins, once a week. Unsubscribe anytime from any email.</p>
<form method=post action="/api/confirm" class=box><input type=hidden name=e id=ce><input type=hidden name=t id=ct><button>Yes, subscribe me</button></form>
<script>let q=new URLSearchParams(location.search);document.getElementById("ce").value=q.get("e")||"";document.getElementById("ct").value=q.get("t")||""</script>""")
_msg("confirmed","You're subscribed","<p style='font-size:19px'>Thanks for confirming. You'll get new MCP servers &amp; plugins once a week. Every email has a one-click unsubscribe link.</p><p>Past issues live in the <a href='newsletter.html'>newsletter archive</a>.</p>")
_msg("unsubscribed","You're unsubscribed","<p style='font-size:19px'>Your email has been removed from the PickAPlugin list. Sorry to see you go.</p>")
_msg("form-error","That didn't go through",f'''<p style="font-size:19px" id=why>Something was missing or invalid. Please go back and try again.</p><p>Still stuck? Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<script>let w=new URLSearchParams(location.search).get("w"),m={{captcha:"The spam check didn't pass. Please go back, wait for the check box to finish, and submit again.",unsub:"That unsubscribe link isn't valid. Email us and we'll remove you by hand.",claim:"Please enter a valid email and GitHub handle.",sub:"Please enter a valid email address.",confirm:"That confirmation link isn\\u2019t valid or has expired. Please sign up again.",mail:"We couldn\\u2019t send the confirmation email just now. Please try again in a few minutes."}};if(m[w])document.getElementById("why").textContent=m[w]</script>''')
import re as _re
def stars(p): return p.get("stars") if isinstance(p.get("stars"),int) else -1
def words(p): return {w for w in _re.findall(r"[a-z]{4,}",((p.get("description") or "")+" "+(p.get("about") or "")).lower())}-{"with","your","that","from","into","codex","claude","code","plugin","plugins","agent","agents","skills","skill","tools","using","which","their","this","them","they","over"}
_bycat={}
for _x in P: _bycat.setdefault(_x["category"], []).append(_x)
_ww={_x["slug"]:words(_x) for _x in P}
def related(p,n=4):
  w=_ww[p["slug"]]
  cands=[x for x in _bycat.get(p["category"],[]) if x["slug"]!=p["slug"] and not x.get("featured") and not x.get("archived")]
  cands.sort(key=lambda x:(len(w & _ww[x["slug"]]), stars(x)), reverse=True)
  top=cands[:n]
  if len(top)<n:
    extra=[x for x in _bycat.get(p["category"],[]) if x["slug"]!=p["slug"] and x not in top]
    top+=extra[:n-len(top)]
  return top
from listing_quality import load_enrichment, indexable as _indexable, unique_words as _uw, THRESHOLD as _QT, shown_summary as _ssum
ENR=load_enrichment()
def readme_block(p):
  x=ENR.get(p["slug"]) or {}
  out=""
  s=_ssum(p,x)
  if s: out+=f'<h2>From the README</h2><p>{e(s)}</p>'
  if x.get("features"): out+='<h2>Features listed in the README</h2><ul class=where>'+"".join(f'<li>{e(f)}</li>' for f in x["features"])+'</ul>'
  if x.get("clients"): out+='<h2>Works with</h2><p>The README documents setup for: '+e(", ".join(x["clients"]))+'.</p>'
  if x.get("quickstart"): out+='<h2>Quick start from the README</h2>'+"".join(f'<p class=mono style="margin:10px 0 0">{e(q.get("label") or "")}</p><pre class=code>{e(q["code"])}</pre>' for q in x["quickstart"])
  if out: out+=f'<p style="color:var(--mute)">Taken from the project\'s README{(" (fetched "+e(x["fetched"])+")") if x.get("fetched") else ""}. We haven\'t tested it; check the README for current steps.</p>'
  return out
def _facts(x):
  bits=[]
  if isinstance(x.get("stars"),int): bits.append(f'{x["stars"]:,} GitHub stars')
  if x.get("license"): bits.append(x["license"])
  if x.get("language"): bits.append(x["language"])
  if x.get("pushed_at"): bits.append("last push "+x["pushed_at"][:10])
  if x.get("archived"): bits.append("archived")
  return bits
def compare_block(p,same):
  if not same: return ""
  me=ENR.get(p["slug"]) or {}
  rows=""
  for x in [p]+same[:3]:
    xe=ENR.get(x["slug"]) or {}
    cl=", ".join(xe.get("clients") or []) or ("none found" if xe else "not checked")
    nm=e(x["name"]) if x is p else f'<a href="{x["slug"]}.html">{e(x["name"])}</a>'
    rows+=f'<tr><td>{nm}</td><td>{e(" · ".join(_facts(x)) or "n/a")}</td><td>{"yes" if x.get("install") else "no"}</td><td>{e(cl)}</td></tr>'
  return (f'<h2>How it compares</h2><p>Side by side with similar listings in {e(p["category"])}, using only facts we pulled from GitHub and each README. Stars measure attention, not quality.</p>'
          f'<table class=cmp><tr><th>Listing</th><th>GitHub facts</th><th>Install line</th><th>Clients in README</th></tr>{rows}</table>')
THIN=set()
for p in P:
  if not _indexable(p,ENR.get(p["slug"])): THIN.add(p["slug"])
for p in P:
  same=related(p)
  isf=p.get("featured")
  note=f'<p class=note>Editor\'s note: {e(PICKS[p["slug"]])}</p>' if p["slug"] in PICKS else ""
  about=""
  if (p.get("about") or "").strip() and p["about"].strip()!=p["description"].strip():
    about=(f'<h2>About this plugin</h2><p>{e(p["about"])}</p>'
           '<p style="color:var(--mute)">Summarized from the project\'s README or homepage. We haven\'t tested it.</p>')
  dead=""
  if p.get("link_missing"):
    when=p.get("link_checked") or ""
    dead=(f'<p class=note>We couldn\'t open this project\'s GitHub repository'
          +(f' on {e(when)}' if when else '')
          +'. It may have been renamed, removed, or made private. The listing stays because it was on a source list we read.</p>')
  rel="".join(f'<a class=row style="grid-template-columns:70px 1fr" href="{x["slug"]}.html"><span class="no mono">{num(x)}</span><span><h3>{e(x["name"])}</h3><p>{e(x["description"])}</p></span></a>' for x in same)
  b=f"""<article class=doc><div><a class=mono href="../index.html#catalog" style="text-decoration:none">← Catalog</a> <span class=mono>/</span> <a class=mono href="../c/{slug(p["category"])}.html" style="text-decoration:none">{e(p["category"])}</a>{'<div style="margin-top:14px"><span class=badge>Featured</span></div>' if isf else ""}<h1>{e(p["name"])}</h1>{'<p class=vbig>✓ Verified by maker <span class=mono>· paid badge: the maker claimed this listing and keeps it current</span></p>' if p.get("verified") else ""}<p class=d>{e(p["description"])}</p>{note}{about}{readme_block(p)}{dead}
<a class=btn href="/go/{p["slug"]}" rel="nofollow noopener" target=_blank>Open the project ↗</a>{(' <a class=btn href="/go/'+p["slug"]+'?to=home" rel="nofollow noopener" target=_blank>Homepage ↗</a>') if p.get("homepage") else ""}{(' <a class=btn href="/go/'+p["slug"]+'?to=docs" rel="nofollow noopener" target=_blank>Docs ↗</a>') if p.get("docs") else ""}<p class="mono vs" id=vs hidden></p>{"" if isf else '<p class=mine>Is this your plugin? <a href="../featured.html">Get featured</a>'+(f' (founding rate: $29/mo for life, first week free, {FOUNDING_LEFT} of 10 left)' if FOUNDING_ACTIVE else '')+("" if p.get("verified") else ' or <a href="../advertise.html#verified">get a Verified badge ($9/mo)</a>')+' →</p>'}
{nlform("plugin:"+p["slug"]) if PREVIEW else ""}{claimbox(p)}{badgebox(p)}{compare_block(p,same)}<div class=sec><h2>Also in <a href="../c/{slug(p["category"])}.html">{e(p["category"])}</a></h2><span class=mono>{BLURB.get(p["category"],"")}</span></div>{pinned(p["category"],"",  "../")}{rel}</div>
<aside class=side><span class=mono>{num(p)}</span><dl><dt class=mono>Maker</dt><dd>{e(p["maker"] or "Unknown")}</dd><dt class=mono>Category</dt><dd>{e(p["category"])}</dd>
<dt class=mono>Listed via</dt><dd><a href="{e(p["source_url"])}">{e(p["source"])}</a></dd><dt class=mono>In our catalog since</dt><dd>{p["first_seen"]}</dd>{checked(p) if PREVIEW else ""}{ghfacts(p)}</dl>{installbox(p)}
<p style="font-size:14px;color:var(--mute);margin-top:24px">Made this? You can <a href="../featured.html">feature it</a> or <a href="mailto:{EMAIL}?subject=Listing%20fix:%20{e(p['name'])}">ask for a correction</a>.</p></aside></article>"""
  open(f'{D}/p/{p["slug"]}.html',"w").write(layout(f'{p["name"]} — PickAPlugin',b,1,p["description"][:155],robots="noindex, follow" if p["slug"] in THIN else None))
print(f"listings: {len(P)-len(THIN)} of {len(P)} indexable (gate: {_QT}+ unique README-derived words); {len(THIN)} noindex,follow")
os.makedirs(D+"/c",exist_ok=True)
# ---- best-of rankings + comparisons (real signals only: GitHub stars, editor's picks) ----
def rankkey(p): return (p.get("archived") is True, -(1 if p["slug"] in PICKS else 0), -stars(p), p["name"].lower())
PAIRS=[]
for c in cats:
  if c=="Miscellany": continue
  top=sorted([p for p in P if p["category"]==c and not p.get("archived") and stars(p)>=0],key=rankkey)[:25]
  for i,a in enumerate(top):
    for b2 in top[i+1:]:
      PAIRS.append((len(words(a)&words(b2))/max(1,len(words(a)|words(b2))),a,b2))
_sel=[]; _used=set(); _per={}
for j,a,b2 in sorted(PAIRS,key=lambda t:-t[0]):
  if len(_sel)==10 or j<0.12: break
  if a["slug"] in _used or b2["slug"] in _used or _per.get(a["category"],0)>=2: continue
  _sel.append((a,b2)); _used|={a["slug"],b2["slug"]}; _per[a["category"]]=_per.get(a["category"],0)+1
PAIRS=_sel
def cslug(a,b2): return f"{a['slug']}-vs-{b2['slug']}"
# Category-hub copy (also used in place of the old /best/<cat> pages, which 301 here).
CAT_INTRO={
"Agent Workflows":"This is the busiest shelf: tools that split work across several agents, enforce a plan-then-build loop, or wrap a whole delivery process. The ones worth a closer look write their plan to files you can open, because that's what makes a long run debuggable. If you're new to plugins, start here, then look at review and testing before you merge anything an agent wrote.",
"Memory & Context":"These plugins try to give an agent something it lacks by default: memory that survives the session. Before you trust one with a real codebase, check where it stores what it remembers — a local file you can delete is a different proposition from a hosted service.",
"Security & Governance":"Secret scanning, policy hooks, pentest helpers and guardrails. An agent with shell access can read more than you think, so this is the shelf we'd open first if the agent is going to touch a real repo. Read the code, and don't give a plugin credentials you wouldn't paste into a chat.",
"Review & Testing":"Plugins that review diffs, write or run tests, or check an agent's work before you merge it. Most are prompts plus scripts, so read what they actually run. A useful pattern is to let the agent write the change, then run a reviewer plugin as a second pass.",
"Messaging & Remote":"Ways to reach an agent, or be reached by one, from a phone, Slack, Telegram or Discord. Several route through hosted services, so check what leaves your machine and who can trigger a run.",
"Design & Frontend":"UI, CSS, image and front-end helpers. Quality varies a lot here, so the project's own screenshots and a recent commit date are the best quick signals. If a README is just a logo and a one-liner, keep looking.",
"Docs, Content & SEO":"Writing, PDFs, transcripts, translation and SEO tooling for agents. Handy when the job is words rather than code. Watch for tools that send the document to a third-party API — that's fine if you meant it, surprising if you didn't.",
"Data & Backend":"Database, analytics, dbt and observability helpers. Be careful about giving any of these credentials to production systems; use a throwaway database until you've read the repo. If you came here looking for a backend the agent can stand up, or a dbt workflow, the short notes below call out a few starting points.",
"Deploy & DevOps":"Deploys, containers, git hosting and publishing. These touch real infrastructure, so start them on a test project, not the thing your weekend depends on.",
"Usage & Quotas":"Small tools that show how much of your plan or rate limit an agent has used, and when it resets. A few will try to resume a Codex session after a limit lifts — useful overnight, but only on the platforms they actually support.",
"Industry Tools":"Niche plugins for specific trades and businesses, from CAD to legal research. These are often written by people in that trade, which is good, but they may assume tools or file formats you don't have.",
"Miscellany":"Plugins that didn't fit a tighter shelf, or that do a bit of everything. Worth a scan if the obvious categories didn't have what you wanted. We'll recategorize anything that clearly belongs somewhere else — email us if we missed it.",
}
CAT_EXTRA={
"Data & Backend":'<h2>What is the best backend for OpenAI Codex?</h2><p>It depends on what "backend" means for your project. From the plugins on this shelf:</p><ul class=where>'
'<li><b>A backend the agent can set up for you</b> (hosting, Postgres, email, storage): <a href="../p/cohesivity.html">Cohesivity</a>, or <a href="../p/host0.html">host0</a> for publishing an app with a shared database.</li>'
'<li><b>A web search and scraping API</b> the agent calls as an MCP server: <a href="../p/crw.html">crw</a>, often the most-starred plugin here.</li>'
'<li><b>A data warehouse and dbt</b>: <a href="../p/dex.html">Dex</a> for exploring and modeling, or the <a href="../p/data-product-builder-for-dbt.html">data product builder for dbt</a> if you use data contracts.</li>'
'<li><b>Postgres extensions</b>: <a href="../p/villagesql-skills.html">VillageSQL skills</a>.</li></ul>'
'<p>We haven\'t tested any of these. Give an agent a test database before you give it production credentials.</p>',
"Usage & Quotas":'<p>Codex stopped at the 5-hour limit overnight? <a href="../p/codex-auto-resume.html">Codex Auto Resume</a> picks the same conversation back up when the limit resets (Windows only, per its README).</p>',
"Agent Workflows":'<p>Agent workflow plugins split work across several agents, enforce a plan-then-build loop, or wrap a whole delivery process for Codex and Claude Code. This shelf also has <a href="../p/devin-plugin-cc.html">Devin plugins for Codex</a>.</p>',
}
CAT_TITLE={"data-backend":"Best backend & database plugins for OpenAI Codex and ChatGPT ({n} ranked) — PickAPlugin"}
def catlinks(c):
  sib=" · ".join(f'<a href="{slug(x)}.html">{e(x)}</a>' for x in cats if x!=c)
  return (f'<p class=shelves><span class=mono>Also see:</span> <a href="../guides/install-codex-plugin.html">Install a plugin</a> · <a href="../guides/install-mcp-server-claude-cursor-codex.html">Install an MCP server</a> · <a href="../guides/vet-a-plugin.html">Vet a plugin</a> · <a href="../guides/check-mcp-server-safe.html">Check an MCP server</a> · <a href="../compare.html">How we compare plugins</a></p>'
          f'<p class=shelves><span class=mono>Other shelves:</span> {sib}</p>')
for c in cats:
  items=sorted([p for p in P if p["category"]==c],key=rankkey)
  checked=max((p.get("stars_checked") or "" for p in items),default="")
  top=[p for p in items if not p.get("archived")][:3]
  start=""
  if top:
    start="<h2>A few to start with</h2><ul class=where>"+"".join(
      f'<li><a href="../p/{p["slug"]}.html"><b>{e(p["name"])}</b></a> by {e(p["maker"] or "unknown")}'
      +(f' · ★ {p["stars"]:,}' if isinstance(p.get("stars"),int) else "")
      +f' — {e(p["description"])}</li>' for p in top)+"</ul>"
  intro=CAT_INTRO.get(c,"")
  extra=CAT_EXTRA.get(c,"")
  b=f'''<div class=prose style="max-width:900px;padding-bottom:10px"><span class=mono style="color:var(--acc)">Shelf · ranked by public signals · not tested by us</span>
<h1>{e(c)} plugins for ChatGPT &amp; Codex</h1>
<p style="font-size:19px">{len(items)} plugins on this shelf ({e(BLURB.get(c,""))}). They're ordered by editor's picks first, then GitHub stars{f" (checked {checked})" if checked else ""}, with archived repos at the bottom.</p>
<p>{e(intro)}</p>
<p style="color:var(--mute)">Stars measure popularity, not quality or safety. We haven't installed or audited these; every description is the project's own. Read the code before you install anything. Paid placements are labelled and never affect this order.</p>
{extra}{start}{catlinks(c)}</div>
{sponsor(c)}{pinned(c,"../p/","../")}<div>{"".join(row(p,"../p/") for p in items)}</div>'''
  _t=CAT_TITLE.get(slug(c),"Best {c} plugins for ChatGPT & Codex ({n} ranked) — PickAPlugin").format(c=c,n=len(items))
  open(f"{D}/c/{slug(c)}.html","w").write(layout(_t,b,1,f"The {len(items)} {c} plugins for ChatGPT and Codex in our catalog, ranked by editor's picks and GitHub stars. No paid ordering."))

open(D+"/submit.html","w").write(layout("Submit a plugin — PickAPlugin",f"""<div class=prose><span class=mono style="color:var(--acc)">Free, always</span><h1>Submit a plugin</h1>
<p>Listing costs nothing. We re-read our public sources every day, so if your plugin is public and in a list like <a href="https://github.com/hashgraph-online/awesome-codex-plugins">awesome-codex-plugins</a>, it'll show up on its own.</p>
<p>Not in a list yet? Email <a href="mailto:{EMAIL}?subject=Submit%20a%20plugin">{EMAIL}</a> with the repo link and one sentence on what it does. We read every one.</p>
<p>Got an MCP server too? Here's <a href="guides/where-to-submit-mcp-server.html">every other place to submit it</a>, and <a href="guides/install-mcp-server-claude-cursor-codex.html">how people install one in Claude Desktop, Cursor and Codex</a>.</p>
<p>Want it in OpenAI's official Plugins Directory too? Here's <a href="guides/publish-codex-plugin.html">how to publish a Codex or ChatGPT plugin</a>.</p>
<div class=box id=badge><span class=mono>Get your badge</span><h3>Already listed? Show it.</h3><p><img src="badge/listed-dark.svg" alt="Listed on PickAPlugin" height=20> &nbsp; <img src="badge/listed-light.svg" alt="Listed on PickAPlugin (light)" height=20></p><p>Swap <code>your-slug</code> for the slug in your listing URL (<code>pickaplugin.com/p/your-slug</code>). Every listing page also has this snippet with the slug filled in.</p>"""+_snip("Markdown (README)",f"[![Listed on PickAPlugin]({SITE_URL}/badge/your-slug.svg)]({SITE_URL}/p/your-slug)")+_snip("HTML (your site)",f'<a href="{SITE_URL}/p/your-slug"><img src="{SITE_URL}/badge/your-slug.svg" alt="Listed on PickAPlugin" height="20"></a>')+f"""<p style="margin-top:10px">Light version: <code>your-slug-light.svg</code>. <a href="badge.html">More styles →</a></p>{BADGE_JS}</div>
<p>Building with an agent? Our free <a href="mcp-server.html">MCP server</a> lets Claude, Cursor, Codex or VS Code search the catalog directly.</p>
<h3>In a hurry?</h3><p class=price>$19 <span class=mono>one-time</span></p><p>Expedited review: a decision within 24 hours. Paying buys speed, not a yes — if we pass, you get a refund.</p>{pay("expedited_review","Expedited review","$19")}"""+(f"""<h3>Want it seen first?</h3><p>Once you're listed, you can take one of three <a href="featured.html">featured spots</a> (homepage + top of your category). Our first 10 featured makers pay <b>$29/mo for life</b> instead of $49, and the first week is free. {FOUNDING_LEFT} of 10 founding spots left. Traffic is still early, so we don't promise numbers, and free listings stay free either way.</p>""" if FOUNDING_ACTIVE else "")+"""</div>"""))
stat="".join(f'<span class=taken>Slot {k+1:02d}<br><b>{e(p["name"])}</b></span>' for k,p in enumerate(FEAT))+"".join(f'<span>Slot {len(FEAT)+k+1:02d}<br><b>Open</b></span>' for k in range(OPEN))
avail=f"{OPEN} of 3 open right now" if OPEN else "All 3 slots are taken right now"
cta=founding_cta() if OPEN else f'<p><b>All three slots are taken.</b> Email <a href="mailto:{EMAIL}?subject=Featured%20waitlist">{EMAIL}</a> and we\'ll tell you the moment one frees up.</p>'
founding_box=(f'<div class=box style="margin:18px 0 8px"><span class="mono" style="color:var(--acc)">Founding offer · Nov 2026</span>'
  f'<p style="font-size:18px"><b>$29/mo for life for our first 10 featured makers (normally $49), first week free.</b> '
  f'Your Stripe subscription stays at $29 for as long as you stay subscribed.</p>'
  f'<p class=mono style="color:var(--mute)">Founding spots left: {FOUNDING_LEFT} of {FOUNDING_DATA.get("spots_total",10)}</p></div>') if FOUNDING_ACTIVE else ""
price_line=(f'<p class=price>$29 <span class=mono>per month for life · normally $49 · first week free</span></p>' if FOUNDING_ACTIVE
            else '<p class=price>$49 <span class=mono>per month · cancel anytime</span></p>')
howto=("Email us with your plugin URL to claim a founding spot. We'll send the $29/mo payment link (first week free)."
       if FOUNDING_ACTIVE and not STRIPE.get("featured_founding")
       else "Click the button and pay with Stripe. Put your plugin's URL (GitHub repo or homepage) in the “Plugin URL” box. If it isn't in the catalog yet, we'll add it.")
_feat_desc=("Paid, clearly labelled featured spots on PickAPlugin, a hand-sorted catalog of ChatGPT and Codex plugins."
            +(" Founding rate $29/mo for life while spots last." if FOUNDING_ACTIVE else " $49/mo, cancel anytime."))
open(D+"/featured.html","w").write(layout("Get featured — PickAPlugin",f"""<div class=prose><span class=mono style="color:var(--acc)">Three slots. That's the whole inventory.</span><h1>Put your plugin where people pick plugins.</h1>
<p style="font-size:19px">PickAPlugin is a hand-sorted catalog of {len(P)} ChatGPT &amp; Codex plugins. Featured gets three slots, so each one actually stands out. (Other placements are on the <a href="advertise.html">advertise</a> page.)</p>
{founding_box}{price_line}
<div class=slotstat>{stat}</div><p class=mono style="margin-top:-6px">{avail}</p>
{cta}
<h3>Where you appear</h3><ul class=where>
<li><b>Top of the homepage</b>: a large card in the Featured band, above the search and editor's picks.</li>
<li><b>Top of your category page</b>: pinned above every other plugin in that category.</li>
<li><b>“Also in” lists</b>: pinned first on the page of every other plugin in your category.</li>
<li><b>Your own page</b> gets a Featured badge.</li>
<li><b>Newsletter mention</b>: founding featured makers also get a mention in the PickAPlugin weekly newsletter.</li></ul>
<h3>What you get</h3><ul class=where><li>A clear “Featured” label. We don't disguise ads as picks, which is why readers trust the rest of the page.</li><li>Your own name, description and link. Want different copy? Email us.</li><li>Live within 24 hours of payment.</li><li>Month to month. Email us to cancel any time, no questions asked.</li></ul>
<div class=faq><h3>How do I get set up?</h3><p>{howto}</p>
<h3>Will this get me installs?</h3><p>We don't promise traffic numbers, and we'll never invent any. Traffic is still early. What you get is the most visible spot on a site built for people who are choosing a plugin, at the founding rate while spots last.</p>
<h3>Does paying change your picks or the catalog order?</h3><p>No. Editor's picks and the numbered catalog are never for sale.</p>
<h3>Can you turn me down?</h3><p>Yes. If a plugin is broken, malicious or misleading, we'll refund you and pass.</p>
<h3>What happens when I cancel?</h3><p>Your slot stays up until the end of the period you've paid for, then opens for someone else. Founding pricing is for as long as you stay subscribed — if you cancel and come back later, the regular rate applies.</p>
<h3>Questions?</h3><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<p style="margin-top:30px">{cta if OPEN else ""}</p></div>""",0,_feat_desc))
open(D+"/about.html","w").write(layout("About — PickAPlugin",f"""<div class=prose><h1>About</h1><p>PickAPlugin is an independent catalog of plugins for ChatGPT and Codex. It is <b>not affiliated with, endorsed by, or sponsored by OpenAI</b>.</p>
<p>Listings are collected daily from public sources and link straight to the original project. We don't host plugin code and we haven't audited it — a plugin can run commands on your machine, so read it first.</p>
<p>Editor's picks are our opinion, based on what each project says about itself. Featured slots are paid and always labelled.</p><p>Corrections, removals, hellos: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></div>"""))
if PREVIEW: preview_pages()

def tier(id_,name,price,per,what,status,key):
  if key and STRIPE.get(key):
    btn=pay(key,f"Buy {name}",price)
  elif key=="featured_founding" and FOUNDING_ACTIVE:
    btn=f'<a class=btn href="mailto:{EMAIL}?subject=Founding%20featured%20spot">Email to claim founding rate — $29/mo</a>'
  elif key:
    btn=pay(key,f"Buy {name}",price)  # shows TODO/email if link missing
  else:
    btn='<span class="mono st">Coming soon · not on sale yet</span>'
  return f'<div class="tier{" soon" if not key else ""}" id={id_}><div><h3>{name}</h3><p style="margin:0">{what}</p></div><div class=pr>{price}<small>{per}</small></div><div><p class=st style="margin:0">{status}</p>{btn}</div></div>'
FOUNDING=min(10,sum(1 for p in P for k in ("featured","top_spot","belt","verified") if p.get(k))+len(SPONS))
FOUNDING_TAKEN=FOUNDING_DATA.get("spots_total",10)-FOUNDING_LEFT
spon_open=len(cats)-sum(1 for c in cats if c in SPONS)
ladder="".join([
 tier("top","The Top Spot","$199","per month",f"One plugin, one bold banner at the very top of the homepage, plus a short write-up on why it's worth a look. Labelled as paid.",f"{'1 of 1 open' if not TOP else '0 of 1 open · taken'}","top_spot" if not TOP else None),
 tier("featured","Featured",("$29" if FOUNDING_ACTIVE else "$49"),("per month for life · founding · normally $49 · first week free" if FOUNDING_ACTIVE else "per month"),"A large card in the Featured band on the homepage, pinned at the top of your category page and the “Also in” lists, plus a Featured badge on your page."+(f" Founding: {FOUNDING_LEFT} of 10 left." if FOUNDING_ACTIVE else ""),f"{OPEN} of 3 open"+(f" · email {EMAIL} to claim founding rate" if FOUNDING_ACTIVE and not STRIPE.get("featured_founding") else ""),("featured_founding" if FOUNDING_ACTIVE else "featured_monthly") if OPEN else None),
 tier("belt","On the Belt","$19","per month","A card on the slow-scrolling belt across the top of every page, labelled “On the Belt”. Up to 12 plugins share it.",f"{BELT_OPEN} of 12 open","belt" if BELT_OPEN else None),
 tier("sponsor","Category Sponsor","$29","per month",f"A “Presented by” band at the top of one category page. One sponsor per category; you pick the category at checkout.",f"{spon_open} of {len(cats)} categories open"+(f" · taken: {', '.join(e(c) for c in SPONS)}" if SPONS else ""),"category_sponsor" if spon_open else None),
 tier("verified","Verified badge","$9","per month","A “✓ Verified by maker” mark on your listing and plugin page. It says you claimed the listing and keep it current. We confirm you maintain the project before turning it on.",f"{sum(1 for p in P if p.get('verified'))} verified so far · no cap","verified"),
 tier("newsletter","Newsletter slot","$39","per send","A labelled sponsor slot in the weekly PickAPlugin email. Signups are open but the first issue hasn't gone out yet, so this isn't for sale.","Coming soon",None)])
open(D+"/advertise.html","w").write(layout("Advertise — PickAPlugin",f"""<div class=prose style="max-width:900px"><span class=mono style="color:var(--acc)">Advertise · every paid spot is labelled</span><h1>Put your plugin in front of people choosing plugins.</h1>
<p style="font-size:19px">PickAPlugin is a hand-sorted catalog of {len(P)} ChatGPT &amp; Codex plugins. Here's everything that's for sale, with live counts of what's still open. Pay with Stripe, put your plugin's URL in the “Plugin URL” box, and you're live within 24 hours.</p>
<p id=clicks-sent hidden style="font-size:17px;border-left:3px solid var(--acc);padding-left:12px"></p>
<div class=box><span class="mono" style="color:var(--acc)">Founding advertisers</span><p style="font-size:18px"><b>Featured founding offer: $29/mo for life for our first 10 featured makers (normally $49), first week free.</b> Your Stripe subscription stays at the price you signed up at. Other tiers also keep their signup price for life among the first 10 paid placements overall.</p><p class=mono style="color:var(--mute)">Featured founding spots left: {FOUNDING_LEFT} of {FOUNDING_DATA.get("spots_total",10)} · paid placements so far: {FOUNDING} of 10</p></div><div class=ladder>{ladder}</div>
<div class=faq><h3>The honest bits</h3><ul class=where><li>We only publish numbers we actually count, and we won't invent any. You're buying a clearly labelled spot, not a guaranteed number of installs.</li>
<li>Editor's picks and the catalog order are never for sale. On the belt, unpaid picks are labelled “Pick” and paid cards “On the Belt”.</li>
<li>Monthly, cancel anytime by emailing <a href="mailto:{EMAIL}">{EMAIL}</a>. Your spot stays up until the paid period ends.</li>
<li>If a spot fills up before your payment lands, or your plugin is broken, malicious or misleading, we refund you in full.</li></ul>
<h3>Questions?</h3><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div></div>"""))
exec(open(os.path.join(ROOT,"scripts","build_tools.py")).read())
exec(open(os.path.join(ROOT,"scripts","build_roundup.py")).read())
exec(open(os.path.join(ROOT,"scripts","build_blackfriday.py")).read())
exec(open(os.path.join(ROOT,"scripts","build_research.py")).read())
exec(open(os.path.join(ROOT,"scripts","build_mcp.py")).read())
exec(open(os.path.join(ROOT,"scripts","build_reports.py")).read())
exec(open(os.path.join(ROOT,"scripts","build_launch.py")).read())
exec(open(os.path.join(ROOT,"scripts","build_compare.py")).read())
exec(open(os.path.join(ROOT,"scripts","build_newsletter.py")).read())
exec(open(os.path.join(ROOT,"scripts","build_seo.py")).read())
# one URL style: no trailing slash. Nested index pages become <dir>.html so /dir serves 200 and /dir/ redirects.
import glob as _g
for _f in _g.glob(D+"/*/index.html"):
  _t=open(_f).read()
  if _re.search(r'(src|href)="(?![a-z]+:|/|#)',_t): print("WARN relative ref in",_f)
  os.replace(_f,_f[:-11]+".html")
# GA4 (Mediavine needs GA). Injected into every built HTML page once, right after <head>.
GA_ID="G-KR8QS9P1YR"
GA_TAG=('<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>'
 '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
 "gtag('js',new Date());gtag('config','%s');</script>")%(GA_ID,GA_ID)
for _f in _g.glob(D+"/**/*.html",recursive=True):
  _t=open(_f).read()
  if GA_ID in _t: continue
  _t2=_re.sub(r'(<head[^>]*>)',lambda m:m.group(1)+GA_TAG,_t,count=1,flags=_re.I)
  if _t2!=_t: open(_f,"w").write(_t2)
print("built",len(P),"pages")
