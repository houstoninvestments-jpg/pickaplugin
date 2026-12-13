"""Content gate for /p/<slug> listing pages (2026-12-05 indexing fix).

A listing is indexable only when its own written copy is substantial: at least
THRESHOLD distinct words across description and about (since 2026-12-13; README
enrichment and install lines are shown on the page but no longer counted). Shared boilerplate (nav, footer, sibling rows, the
generated comparison) is NOT counted, so a page cannot pass on template text.

Below the gate the page is still built and linked, but carries
<meta name=robots content="noindex, follow"> and is left out of sitemap.xml.
Raise or lower THRESHOLD here only; build.py, build_seo.py and the tests read it.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THRESHOLD = 60
ENRICH_PATH = os.path.join(ROOT, "data", "enrichment.json")
_WORD = re.compile(r"[a-z][a-z0-9'+-]{1,}")

def load_enrichment():
    return json.load(open(ENRICH_PATH)) if os.path.exists(ENRICH_PATH) else {}

def _norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()

def shown_summary(p, enr=None):
    """README summary, unless it repeats the description or about text already on the page."""
    s = (enr or {}).get("summary") or ""
    if not s: return ""
    ns = _norm(s)[:80]
    if ns and (ns in _norm(p.get("about")) or ns in _norm(p.get("description"))): return ""
    return s

def text_of(p, enr=None):
    parts = [p.get("description") or "", p.get("about") or "", p.get("install") or ""]
    x = enr or {}
    parts.append(shown_summary(p, x))
    parts += x.get("features") or []
    parts += [q.get("code", "") + " " + q.get("label", "") for q in x.get("quickstart") or []]
    parts += x.get("clients") or []
    return " ".join(parts)

def unique_words(p, enr=None):
    return len(set(_WORD.findall(text_of(p, enr).lower())))

def editorial_words(p):
    """Distinct words in the listing's own written copy (description + about) only.
    README extracts, install commands and client lists are NOT counted: they repeat
    text that already lives on GitHub, so they don't make a page original."""
    t = (p.get("description") or "") + " " + (p.get("about") or "")
    return len(set(_WORD.findall(t.lower())))

# 2026-12-13: the gate counts editorial copy only. Before this, README-derived text
# (data/enrichment.json) and install lines let ~500 listings pass whose own copy is a
# one-line description; Google kept them all "Crawled - currently not indexed" and
# stopped crawling the site after Nov 10. Undo: return unique_words(p, enr) >= THRESHOLD.
def indexable(p, enr=None):
    return editorial_words(p) >= THRESHOLD

# ---- content hash for sitemap lastmod (step 6) ----
# Only the listing's own substantive content. Excludes stars, stars_checked and
# pushed_at (they move daily without the page saying anything new), sibling rows,
# ads and site chrome. build_seo.py stores these in data/lastmod.json; refresh.py
# reports how many listings actually changed.
import hashlib as _hl
CONTENT_FIELDS = ("name", "description", "about", "install", "homepage", "docs", "link",
                  "category", "maker", "license", "language", "archived", "link_missing")
ENRICH_FIELDS = ("summary", "features", "quickstart", "clients")

def content_hash(p, enr=None):
    d = {k: p.get(k) for k in CONTENT_FIELDS}
    d["enrichment"] = {k: (enr or {}).get(k) for k in ENRICH_FIELDS}
    return _hl.sha256(json.dumps(d, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:20]
