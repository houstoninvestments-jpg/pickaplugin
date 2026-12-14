#!/usr/bin/env python3
"""Search a PickAPlugin snapshot or check a bounded sample of public GitHub sources."""
# SPDX-License-Identifier: MIT
import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

DEFAULT = Path(__file__).resolve().parents[1] / "data" / "plugins.json"


def github_repo(url):
    u = urlsplit(url)
    if u.netloc.lower() != "github.com" or u.scheme != "https":
        return None
    parts = u.path.strip("/").split("/")[:2]
    if len(parts) != 2 or any(not re.fullmatch(r"[\w.-]+", s, re.ASCII)
                              or s in (".", "..") for s in parts):
        return None
    parts[1] = parts[1].removesuffix(".git")
    if parts[1] in ("", ".", ".."):
        return None
    return "/".join(parts).lower()


def normalize(data):
    """Read the source list or the hosted catalog. Emit only the public search fields."""
    if isinstance(data, dict):
        rows = data.get("plugins")
        if not isinstance(rows, list) or data.get("count") != len(rows):
            raise ValueError("invalid plugins array or count")
    else:
        rows = data
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a non-empty catalog")
    index = {}
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"invalid record at index {i}")
        slug = row.get("slug")
        if not isinstance(slug, str) or not re.fullmatch("[a-z0-9-]+", slug) or slug in index:
            raise ValueError(f"invalid or duplicate slug at index {i}")
        fields = dict(name=row.get("name"), category=row.get("category"),
                      summary=row.get("description", row.get("summary")),
                      source=row.get("link", row.get("repo", row.get("source"))))
        if not all(isinstance(v, str) and v.strip() for v in fields.values()):
            raise ValueError(f"missing catalog fields for {slug}")
        u = urlsplit(fields["source"])
        if u.scheme != "https" or not u.hostname or u.username is not None:
            raise ValueError(f"expected a public HTTPS source for {slug}")
        if fields["category"] == "Other":
            fields["category"] = "Miscellany"
        index[slug] = dict(slug=slug, **fields, license=row.get("license") or None,
                           archived=row.get("archived"), featured=bool(row.get("featured")),
                           github=github_repo(fields["source"]))
    return index


def search(index, query):
    terms = query.casefold().split()
    for key in sorted(index):
        row = index[key]
        text = " ".join(row[k] for k in ("slug", "name", "category", "summary")).casefold()
        if all(t in text for t in terms):
            yield row


def stats(index):
    repos = {r["github"] for r in index.values() if r["github"]}
    return dict(listings=len(index), distinct_github_repos=len(repos),
                without_github_source=sum(not r["github"] for r in index.values()),
                categories=dict(sorted(Counter(r["category"] for r in index.values()).items())))


def sample(index, day, size):
    # Keep a stable, deduplicated sequence. A full pass takes ceil(N / size) days.
    repos = sorted({r["github"] for r in index.values() if r["github"]})
    if not repos:
        return []
    offset = (day.toordinal() * size) % len(repos)
    return (repos[offset:] + repos[:offset])[:size]


def check(repo):
    # Only the public GitHub metadata API. Never fetch or execute listing URLs or commands.
    req = Request("https://api.github.com/repos/" + repo,
                  headers={"User-Agent": "PickAPlugin-catalog/1.0"})
    try:
        with urlopen(req, timeout=12) as response:
            obj = json.load(response)
        if not isinstance(obj, dict) or not isinstance(obj.get("archived"), bool):
            return "unknown"
        return "archived" if obj["archived"] else "public"
    except HTTPError as exc:
        exc.close()
        if exc.code in (403, 429):
            return "limited"
        return "not_visible" if exc.code == 404 else "unknown"
    except (OSError, ValueError):
        return "unknown"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["stats", "search", "check", "export"])
    parser.add_argument("query", nargs="?", default="")
    parser.add_argument("--file", type=Path, default=DEFAULT)
    parser.add_argument("--size", type=int, default=25, help="GitHub checks per run (1–40)")
    parser.add_argument("--day", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    if not 1 <= args.size <= 40:
        parser.error("size must be 1 to 40")
    if args.command != "search" and args.query:
        parser.error("only search takes a query")
    try:
        index = normalize(json.loads(args.file.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.command == "stats":
        result = stats(index)
    elif args.command == "export":
        result = {"version": 1, "count": len(index), "plugins": list(search(index, ""))}
    elif args.command == "search":
        result = list(search(index, args.query))
    else:
        selected = sample(index, args.day, args.size)
        results = {}
        for repo in selected:
            if results:
                time.sleep(1)
            results[repo] = check(repo)
            if results[repo] == "limited":
                break
        result = dict(sample_day=str(args.day), requested=len(selected), results=results)
    print(json.dumps(result, indent=2))
    if args.command == "check":
        if not selected or set(results.values()) & {"limited", "unknown"}:
            return 2
        if "not_visible" in results.values():
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
