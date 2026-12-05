"""Content gate for /p/<slug> listing pages (2026-12-05 indexing fix).

A listing is indexable only when its own README-derived text is substantial:
at least THRESHOLD distinct words across description, about, install and the
README enrichment in data/enrichment.json (summary, features, quick start,
documented clients). Shared boilerplate (nav, footer, sibling rows, the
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

def indexable(p, enr=None):
    return unique_words(p, enr) >= THRESHOLD
