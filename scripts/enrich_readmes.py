#!/usr/bin/env python3
"""Build data/enrichment.json from fetched project READMEs (2026-12-05 indexing fix).

Usage: python3 scripts/enrich_readmes.py <readme_dir> [slug ...]
  <readme_dir>/<slug>.md holds each project's README as fetched from GitHub
  (gh api repos/<owner>/<repo>/readme -H 'Accept: application/vnd.github.raw').

Extracts only what the README says, never paraphrased into new claims:
  summary     first prose paragraph(s) of the README (markdown stripped)
  features    bullets under a Features / What it does / Highlights style heading
  quickstart  code blocks under Install / Quick start / Getting started / Setup headings
              (pipe-to-shell installers are skipped)
  clients     AI clients the README documents with a client-specific command,
              config path or section heading (not bare name-drops)
Merges into data/enrichment.json (other slugs are kept). Review output before committing.
"""
import json, os, re, sys, datetime, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "enrichment.json")

CLIENTS = [  # (label, evidence regexes: commands / config paths / headings)
 ("Claude Code", [r"\bclaude (mcp|plugin) (add|install)", r"/plugin (install|marketplace add)", r"^#+ .*claude code", r"\.claude/(skills|agents|commands|settings)"]),
 ("Claude Desktop", [r"claude_desktop_config\.json", r"^#+ .*claude desktop"]),
 ("Codex", [r"\bcodex (mcp|plugin) (add|marketplace|install)", r"\.codex/(config\.toml|skills|plugins)", r"\[mcp_servers", r"^#+ .*\bcodex\b"]),
 ("Cursor", [r"\.cursor/(mcp\.json|rules)", r"cursor\.com/install-mcp", r"cursor://", r"^#+ .*\bcursor\b"]),
 ("VS Code", [r"\.vscode/mcp\.json", r"code --add-mcp", r"vscode:mcp/install", r"vscode\.dev/redirect", r"^#+ .*(vs ?code|visual studio code)"]),
 ("Windsurf", [r"windsurf/mcp_config\.json", r"\.codeium/windsurf", r"^#+ .*windsurf"]),
 ("Gemini CLI", [r"\bgemini extensions install", r"\.gemini/(settings\.json|extensions)", r"^#+ .*gemini cli"]),
 ("GitHub Copilot", [r"\bcopilot plugin (install|marketplace)", r"^#+ .*copilot"]),
 ("Cline", [r"cline_mcp_settings\.json", r"^#+ .*\bcline\b"]),
 ("Zed", [r"\"context_servers\"", r"^#+ .*\bzed\b"]),
 ("OpenCode", [r"opencode\.json", r"^#+ .*opencode"]),
 ("Qwen Code", [r"\bqwen extensions install", r"^#+ .*qwen code"]),
 ("Kiro", [r"\.kiro/", r"kiro\.dev/launch", r"^#+ .*\bkiro\b"]),
 ("Goose", [r"\bgoose (configure|session)", r"^#+ .*\bgoose\b"]),
 ("ChatGPT", [r"^#+ .*chatgpt"]),
]
FEAT_H = re.compile(r"(?i)^(key )?(features?|what it does|what you get|highlights|capabilities|why [a-z0-9 -]+|what'?s included|tools?( provided| available)?|skills?( included)?)\b")
INST_H = re.compile(r"(?i)(install|quick ?start|getting started|setup|set up|usage|configuration|how to use)")
NAVRUN = re.compile(r"(?:[A-Z][^·.!?]{0,24}?\s·\s){2,}[A-Z][\w ?'/-]{0,24}?(?=\s+[A-Z]|$)")
PIPE_SH = re.compile(r"(?i)(curl|wget|iwr|irm)[^\n|]*\|\s*(sudo\s+)?(ba|z)?sh\b|\|\s*iex\b")

def strip_md(s):
    s = re.sub(r"(?s)<!--.*?-->", "", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)              # images / badges
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)            # links -> text
    s = re.sub(r"[*_`]{1,3}([^*_`]+)[*_`]{1,3}", r"\1", s)
    s = re.sub(r"&[a-z]+;", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def sections(md):
    """Yield (heading, body) pairs; heading '' for text before the first heading."""
    md = re.sub(r"(?s)<!--.*?-->", "", md)
    out, head, buf, fence = [], "", [], False
    for line in md.splitlines():
        if line.strip().startswith("```"): fence = not fence
        m = None if fence else re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            out.append((head, "\n".join(buf))); head, buf = strip_md(m.group(2)), []
        else:
            buf.append(line)
    out.append((head, "\n".join(buf)))
    return out

def english(s):
    letters = re.findall(r"[^\W\d_]", s)
    return letters and sum(c.isascii() for c in letters) / len(letters) > 0.9

def summary(secs):
    paras = []
    for h, body in secs[:4]:
        if INST_H.search(h or "") or FEAT_H.match(h or ""): break
        nofence = re.sub(r"(?s)```.*?```", "", body)
        for para in re.split(r"\n\s*\n", nofence):
            if re.match(r"\s*([-*+]|\d+\.|\||>|\[!)", para): continue
            t = strip_md(para)
            t = NAVRUN.sub("", t).strip(" ·")
            t = re.sub(r"^(https?://\S+\s*)+", "", t)
            if re.match(r"(?i)(screenshots?|demo|video|gif)\b", t): continue
            if len(t) < 60 or not english(t) or t.count("|") > 2: continue
            if "{{" in t or t.count(":") > 4 or not re.search(r"[.!?]", t): continue
            paras.append(t)
            if sum(map(len, paras)) > 350 or len(paras) == 2: break
        if paras: break
    s = " ".join(paras)
    if len(s) > 600:
        cut = s[:600].rsplit(". ", 1)[0]
        s = cut + "." if len(cut) > 200 else s[:600].rsplit(" ", 1)[0] + "…"
    return s

def features(secs):
    for h, body in secs:
        if not FEAT_H.match(h or ""): continue
        items = []; raw = []
        for line in re.sub(r"(?s)```.*?```", "", body).splitlines():
            m = re.match(r"\s{0,3}[-*+]\s+(.*)", line)
            if m: raw.append(m.group(1))
            elif raw and raw[-1] is not None and line.strip() and not re.match(r"\s*(#|\||\d+\.)", line) and line.startswith((" ", "\t")): raw[-1] += " " + line.strip()
            elif not line.strip() and raw and raw[-1] is not None: raw.append(None)
        for r_ in raw:
            if r_ is None: continue
            t = strip_md(r_)
            if 15 <= len(t) and english(t): items.append(t if len(t) <= 220 else t[:217].rsplit(" ", 1)[0] + "…")
            if len(items) == 6: break
        if len(items) >= 2: return items
    return []

def quickstart(secs):
    blocks = []
    for h, body in secs:
        if not INST_H.search(h or ""): continue
        for m in re.finditer(r"(?s)```([a-zA-Z0-9_+-]*)\n(.*?)```", body):
            lang, code = m.group(1).lower(), m.group(2).strip("\n")
            if not code.strip() or PIPE_SH.search(code): continue
            if re.search(r"(?i)uninstall|remove|troubleshoot", h or ""): continue
            ls_ = [l for l in code.splitlines() if l.strip()]
            if any(l.lstrip().startswith("$ ") for l in ls_) and any(not l.lstrip().startswith(("$ ", "#")) for l in ls_): continue
            if all(l.lstrip().startswith("#") for l in ls_): continue
            if lang in ("mermaid", "text", "txt", "diff", "console-output", "output"): continue
            lines = code.splitlines()
            if len(lines) > 14 or len(code) > 700: continue
            if re.search(r"(?i)(api[_-]?key|token|secret|password)\s*[=:]\s*['\"]?[A-Za-z0-9_-]{16,}", code): continue
            blocks.append({"label": h[:80], "code": code})
            if len(blocks) == 3: return blocks
    return blocks

def clients(md):
    low = md.lower(); found = []
    for label, pats in CLIENTS:
        if any(re.search(p, low, re.M) for p in pats): found.append(label)
    return found

def extract(md):
    secs = sections(md)
    x = {"summary": summary(secs), "features": features(secs), "quickstart": quickstart(secs), "clients": clients(md)}
    return {k: v for k, v in x.items() if v}

def main():
    src = sys.argv[1]; only = set(sys.argv[2:])
    data = json.load(open(OUT)) if os.path.exists(OUT) else {}
    today = datetime.date.today().isoformat(); n = 0
    for f in sorted(os.listdir(src)):
        if not f.endswith(".md"): continue
        slug = f[:-3]
        if only and slug not in only: continue
        md = open(os.path.join(src, f), encoding="utf-8", errors="replace").read()
        if len(md) < 200: continue
        x = extract(md)
        if not x: continue
        x["readme_sha"] = hashlib.sha256(md.encode()).hexdigest()[:16]; x["fetched"] = today
        data[slug] = x; n += 1
    json.dump(dict(sorted(data.items())), open(OUT, "w"), indent=1, ensure_ascii=False)
    open(OUT, "a").write("\n")
    print("enrichment:", n, "slugs written;", len(data), "total in", OUT)

if __name__ == "__main__":
    main()
