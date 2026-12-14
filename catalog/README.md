# Catalog CLI 1.0.0

Download [catalog.py](catalog.py) and a [catalog snapshot](https://pickaplugin.com/catalog.json). Run with Python 3.10 or later. You can also use this repository's default `data/plugins.json`. No packages, account or token are required.

## Read and reuse a snapshot

- `python3 catalog.py stats --file latest.json` validates the snapshot and reports listing and source counts by category and host type.
- `python3 catalog.py search "review" --file latest.json` prints a JSON array. Terms match case-insensitively. An empty array means there were no matches.
- `python3 catalog.py export --file latest.json > index.json` builds a normalized index for another application. Search that index with the same commands.

The hosted feed has a generation date, count, categories and plugin array. The source snapshot is an array. The export has integer `version` and `count` fields and a `plugins` array. Version 1 uses these fields per record.

| Field | Meaning |
| --- | --- |
| slug | Unique identifier in this snapshot |
| name, summary | Display text from the listing |
| source | HTTPS link supplied by the listing |
| github | Lowercase owner/repository or null |
| category | Display category, with Other mapped to Miscellany |
| license | Reported repository license or null if unidentified |
| archived | Archive flag where supplied, otherwise null |
| featured | Placement flag from the input |

The site can apply overrides and placement settings during build. Use the hosted feed for its display values. Treat text and links as untrusted input. Escape them before rendering and never execute retrieved commands. Reuse of data is subject to its original terms.

## Check public repository status

Run `python3 catalog.py check --file latest.json --size 25`. The sample rotates by local calendar day. Use `--day 2026-12-14` to repeat that day's selection on the same snapshot. This always checks present availability.

Each run looks up 1–40 distinct repositories through GitHub's public metadata API with a one-second pause between requests. At a fixed size of 30, a stable set of 799 repositories takes 27 days to cover. External websites, installations, plugin execution and subdirectory availability are outside the check.

| Result | Interpretation |
| --- | --- |
| public | Repository metadata was returned |
| archived | Repository is public and marked archived |
| not_visible | GitHub returned 404. Check for a rename, removal or private repository |
| limited | GitHub denied or limited requests. The run stops early |
| unknown | Transport, service or response problem. Retry later |

Exit code 0 means every sampled repository returned public or archived. Code 1 means at least one was not visible. Code 2 means incomplete coverage, invalid input or a usage error. Incomplete coverage takes precedence. Review the JSON before acting. A single failed lookup should never trigger automatic delisting.
