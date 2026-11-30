# Executed by build.py after build_tools.py (shares its namespace: P, D, e, _page, ...).
# Monthly "Best Codex plugins" roundups rendered from frozen snapshots in data/roundups/<YYYY-MM>.json
# (made once with scripts/make_roundup.py), so published numbers never drift with the daily refresh.
import json as _rj, datetime as _rdt
_RBY={p["slug"] for p in P}
_TD='style="padding:8px;border-bottom:1px solid var(--rule)"'
def _rlink(x):
  n=e(x["name"])
  return f'<a href="../p/{x["slug"]}.html">{n}</a>' if x.get("slug") in _RBY else n
def _rdate(s): return _rdt.date.fromisoformat(s).strftime("%b %-d, %Y")
ROUNDUPS=[]
_NEWTAG=' <span class=mono style="color:var(--acc);font-size:12px">NEW TO TOP 3</span>'
for _rf in sorted(os.listdir(os.path.join(ROOT,"data","roundups"))):
  if not _rf.endswith(".json"): continue
  _RS=_rj.load(open(os.path.join(ROOT,"data","roundups",_rf),encoding="utf-8"))
  _m=_rdt.date.fromisoformat(_RS["month"]+"-01"); _ml=_m.strftime("%B %Y"); _sl="best-codex-plugins-"+_m.strftime("%B").lower()+"-"+str(_m.year)
  _asof=_rdate(_RS["as_of"]); _base=_rdate(_RS["baseline_date"])
  _top=_RS["top3"]; _nt=sum(len(v) for v in _top.values())
  _newin=sum(1 for v in _top.values() for x in v if not x["was_top3"])
  _rrows="".join(f'<tr><td {_TD}>{e(c)}</td><td {_TD}>{_rlink(x)}{"" if x["was_top3"] else _NEWTAG}<br><span style="color:var(--mute);font-size:14px">{e(x["description"][:110])}</span></td><td {_TD} class=mono>{(x["stars"] or 0):,}</td><td {_TD} class=mono>{e((x["pushed_at"] or "")[:10])}</td><td {_TD} class=mono>{e(x["license"] or "none")}</td></tr>' for c,v in _top.items() for x in v)
  _rgrow="".join(f'<tr><td {_TD}>{_rlink(x)}<br><span style="color:var(--mute);font-size:14px">{e(x["category"])}</span></td><td {_TD} class=mono>{x["stars_before"]:,}</td><td {_TD} class=mono>{x["stars"]:,}</td><td {_TD} class=mono>+{x["gain"]:,}</td></tr>' for x in _RS["growth"])
  _rnew="".join(f'<tr><td {_TD}>{_rlink(x)}<br><span style="color:var(--mute);font-size:14px">{e(x["description"][:110])}</span></td><td {_TD}>{e(x["category"])}</td><td {_TD} class=mono>{(x["stars"] or 0):,}</td><td {_TD} class=mono>{e(x["first_seen"] or "")}</td></tr>' for x in _RS["new"])
  _rdrop="".join(f'<li><b>{e(c)}</b>: '+", ".join(f'{_rlink(x)} ({e(x["why"])})' for x in v)+'</li>' for c,v in _RS["dropped_from_top3"].items())
  _rcmds="".join(f'<h3>{e(c)}</h3>'+"".join(f'<p style="margin:6px 0"><b>{_rlink(x)}</b></p><pre>{e(x["install"])}</pre>' for x in v) for c,v in _top.items())
  _g=_RS["growth"][0] if _RS["growth"] else None
  _rbody=f'''<p class=mono style="color:var(--mute);font-size:14px">Snapshot frozen {_asof}. Compared with our {_base} snapshot. Previous edition: <a href="best-codex-plugins-november-2026.html">November 2026</a>.</p>
<h2>What changed this month</h2><ul>
<li>The catalog went from {_RS["catalog_baseline"]} to {_RS["catalog_now"]} plugins ({_RS["added_since_baseline"]} added).</li>
<li>{_newin} of the {_nt} top-3 spots are held by a plugin that wasn't in that category's top 3 on {_base}.</li>
{f'<li>Biggest star gain: {_rlink(_g)}, from {_g["stars_before"]:,} to {_g["stars"]:,} (+{_g["gain"]:,}).</li>' if _g else ""}
</ul>
<h2>Top 3 per category</h2><div style="overflow-x:auto"><table style="border-collapse:collapse;width:100%;font-size:15px"><tr class=mono style="text-align:left"><th style="padding:8px">Category</th><th style="padding:8px">Plugin</th><th style="padding:8px">Stars</th><th style="padding:8px">Last commit</th><th style="padding:8px">License</th></tr>{_rrows}</table></div>
<h2>Fastest-growing plugins since {_base}</h2><p>GitHub stars gained between our two snapshots, for plugins that were already in the catalog on {_base}. Growth isn't quality. It usually means a launch post, a mention or a big release.</p>
<div style="overflow-x:auto"><table style="border-collapse:collapse;width:100%;font-size:15px"><tr class=mono style="text-align:left"><th style="padding:8px">Plugin</th><th style="padding:8px">Stars {e(_RS["baseline_date"])}</th><th style="padding:8px">Stars {e(_RS["as_of"])}</th><th style="padding:8px">Gain</th></tr>{_rgrow}</table></div>
<h2>Most-starred new additions</h2><p>Plugins we added after {_base} that pass the same filter. Some are old repos we only found this month, so "new" means new to the catalog, not newly released.</p>
<div style="overflow-x:auto"><table style="border-collapse:collapse;width:100%;font-size:15px"><tr class=mono style="text-align:left"><th style="padding:8px">Plugin</th><th style="padding:8px">Category</th><th style="padding:8px">Stars</th><th style="padding:8px">Added</th></tr>{_rnew}</table></div>
<h2>Who left the top 3</h2><p>Plugins that were top 3 in their category on {_base} and aren't now, with the reason.</p><ul>{_rdrop}</ul>
<h2>Install commands</h2><p>Copied from each project's README. Some are written for Claude Code or a skills installer rather than for <code>codex plugin</code>. When that's the case, our <a href="../guides/install-codex-plugin.html">install guide</a> shows the Codex route, and the <a href="../guides/install-mcp-server-claude-cursor-codex.html">MCP server guide</a> covers Claude Desktop, Cursor and Codex config files.</p>{_rcmds}
<h2>How we picked</h2><p>Filter: {e(_RS["filter"])}. Stars and last-commit dates come from GitHub on our daily refresh, frozen on {_asof} so this page doesn't drift. "Other" is skipped because it's a catch-all. Nobody paid to be on this list, and featured placements don't affect it. Stars tell you a plugin is popular, not that it's good or safe, so run <a href="../guides/vet-a-plugin.html">the 2-minute safety check</a> before you install. Want everything? <a href="../index.html#catalog">Browse all {len(P)}</a>.</p>'''
  _qa=[("What's the best Codex plugin right now?",f"It depends on the job. As of {_asof}, the most-starred maintained plugins with an install command, per category, are in the table above. Start with your category and read the repo."),
   ("What changed since last month?",f"The catalog grew from {_RS['catalog_baseline']} to {_RS['catalog_now']} plugins, and {_newin} of {_nt} top-3 spots changed hands. The 'who left the top 3' list gives the reason for each change."),
   ("How was this list made?",f"From PickAPlugin's catalog: {_RS['filter']}. Data frozen {_asof}. Nobody paid to be on it.")]
  _page(f"blog/{_sl}.html",1,f"Best Codex plugins ({_ml}): top picks, fastest-growing and new — PickAPlugin",
   f"The {_nt} most-starred maintained Codex and ChatGPT plugins per category for {_ml}, plus the fastest-growing and newest, from our {_RS['catalog_now']}-plugin catalog. Data frozen {_asof}.",
   "Data frozen "+_asof+" · for "+_ml,f"Best Codex plugins ({_ml})",
   f"Same no-vibes filter as last month: an install command in the README, not archived, a commit in the last 60 days, then the 3 most-starred per category. New this month: which plugins grew fastest, which new additions made the cut, and who dropped out of the top 3 and why.",
   _rbody,_qa)
  ROUNDUPS.append((f"blog/{_sl}.html",f"Best Codex plugins ({_ml})","Top 3 per category, fastest-growing plugins and the most-starred new additions, with install commands.",_RS["as_of"]))
print("roundups:",len(ROUNDUPS))
