# Executed by build.py before build_seo.py. Writes /black-friday.
# Black Friday 2026 is over. This URL stays live as a short note with a link to /christmas.
import json as _bj
_today="2026-12-06"
_bfbody=f'''{TCSS}<div class=prose style="max-width:900px"><span class=mono style="color:var(--acc)">Black Friday 2026</span>
<h1>Black Friday 2026 is over</h1>
<p style="font-size:19px">Black Friday and Cyber Monday 2026 have ended. We'll bring this page back next year.</p>
<p>For holiday offers that are still being announced, see the <a href="christmas.html">Christmas 2026 deals</a> page. Same rule as before: we only list a deal after checking it on the vendor's own site, with a link and the date we looked.</p>
<p><a href="christmas.html">See Christmas 2026 deals</a> · <a href="index.html#catalog">Browse all {len(P)} plugins</a></p></div>
<script type="application/ld+json">{_bj.dumps({"@context":"https://schema.org","@type":"WebPage","name":"Black Friday 2026 is over","url":SITE_URL+"/black-friday","dateModified":_today,"isPartOf":{"@type":"WebSite","name":"PickAPlugin","url":SITE_URL+"/"},"relatedLink":SITE_URL+"/christmas"}).replace("</","<\\/")}</script>'''
open(D+"/black-friday.html","w").write(layout("Black Friday 2026 is over — PickAPlugin",_bfbody,0,
 "Black Friday 2026 is over. We'll be back next year. For current holiday offers, see the Christmas 2026 deals page."))
print("black-friday: over, points to /christmas")
