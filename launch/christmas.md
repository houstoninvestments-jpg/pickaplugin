# Christmas / holiday 2026 deals: pickaplugin.com/christmas

Added Dec 6, 2026. Data lives in `data/christmas_deals.json`; page built by `scripts/build_christmas.py` (wired in `scripts/build.py`).

Same honest format as the old Black Friday page: verified deals only, each checked on the vendor's own page with the date, a watch list, and a "send us your deal" mailto to hello@pickaplugin.com with subject "Christmas deal". Never invent a deal.

Christmas Day 2026 is Friday, December 25. Holiday sales usually run from mid-December to early January.

## Refresh
Check watch-list vendor pricing/blog pages and deals emailed to hello@pickaplugin.com. Weekly is enough unless a maker writes in.
1. Only add a deal you saw on the vendor's own page. Add `{"name","what","offer","ends","url","checked"}` to `deals`; bump `checked`.
2. Remove expired deals. After early January, take the deals down and leave a short "back next year" note (same idea as /black-friday).
3. Build, deploy per scripts/deploy_notes.md, `python3 scripts/indexnow.py` for /christmas (and / if the header copy changes).

Status Dec 6: 0 verified 2026 deals. The page says so plainly.
