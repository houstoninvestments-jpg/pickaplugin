# Black Friday page: pickaplugin.com/black-friday

Live since Oct 27, 2026. On Dec 6, 2026 this URL was changed to a short "Black Friday 2026 is over, back next year" note with a link to /christmas. It stays live so the old URL does not break, but it is no longer in the header or footer. The old deals builder lived in `scripts/build_blackfriday.py` and `data/black_friday.json` (0 verified 2026 deals; last vendor check 2026-11-30). `data/black_friday.json` is kept for history and is no longer read by the build.

Holiday deals now live at /christmas. See `launch/christmas.md` and `scripts/build_christmas.py`.

## Dec 6, 2026 change
Aaron asked to remove the Black Friday deal link and change it to Christmas.
- Header/hero and footer now say "Christmas deals" and point at /christmas.
- /black-friday kept, short over note, still in the sitemap.
- Undo: `git revert 7436775` (and the follow-up state commit if any), run `python3 scripts/build.py`, then deploy per scripts/deploy_notes.md.

## Refresh schedule (historical)
Weekly until Dec 2 (Cyber Monday is Nov 30): Nov 3, Nov 10, Nov 17, Nov 24, then daily Nov 25–Dec 2.
Each refresh:
1. Check each "watch" tool's own pricing/blog page and any deals emailed to hello@pickaplugin.com.
2. Only add a deal you saw on the vendor's own page. Add `{"name","what","offer","ends","url","checked"}` to `deals`; bump `checked`.
3. Remove expired deals. After Dec 2, take the deals down and leave a "back next year" note.
4. Build, deploy, `python3 scripts/indexnow.py`.

Status Oct 27: 0 verified 2026 deals. (Codeanywhere's /blackfriday page is an old 2024 offer, so it's not listed.)
Status Dec 6: still 0 verified deals. Page is now the over note.

## X drafts
1. black friday is a month out and people are already asking which AI coding tools go on sale. honest answer right now: none have announced anything yet. we're keeping a list that only adds real deals, with a link and the date we checked. pickaplugin.com/black-friday

2. if you make a Codex/ChatGPT plugin or an MCP tool and you're running a black friday deal, send it over. free to list, we just check it's real first. no countdown timers, no fake "70% off" stuff. pickaplugin.com/black-friday
