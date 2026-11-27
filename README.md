[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Kodoku05/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Kodoku05/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# The World / Early Edition

An entry for make.fun **news-image-20261127**, “Sum up 27 November's world news in one image”. This original illustrated news poster names **Friday 27 November 2026** and contains **50 stories, 7 regions and 20 fields**, led by Kuwait's fatal strike, cheaper HIV prevention in Africa and Guinea-Bissau's delayed election.

This is an **early edition**, with a research cutoff of **2026-11-27 00:13:57 UTC**, not a claim to cover the entire future day. The permitted reporting window starts **2026-11-26 10:00:00 UTC**, when 27 November begins at UTC+14. Both UTC dates appear on the reporting timeline. All 50 selected stories have feed timestamps and original article-publication or video-upload timestamps inside this window. Earlier events in new analysis, features and anniversary reports are identified as such; pledges, plans and disputed claims retain their qualifications.

Sources were fetched afresh with curl from **BBC** and **Al Jazeera** RSS feeds and article pages. The CIA brief attributes Al Jazeera's account of a **New York Times** investigation; the Times was not independently fetched. Guardian API access was unavailable and Guardian stories were not used. `research/source-evidence.csv` records source URLs, RSS `pubDate` values and original `datePublished` or `uploadDate` values; `research/window.json` freezes the reporting window. The five older-news exclusions were identified from original publication metadata, including two reports whose refreshed RSS timestamps otherwise passed the window test. `SOURCE_AUDIT.md` lists every selected item and both timestamps for spot checks.

`news_data.py` contains this session's original headlines, summaries and editorial assignments. Regeneration also writes `stories.json`, a pretty-printed enriched manifest; this redundant build output is ignored by Git. Three lead illustrations, twelve illustrated grid stories, thirty-five short briefs, a numbered location map and an older-news exclusion panel are drawn by `draw_poster.py` using Pillow and local DejaVu Sans fonts. The image is exactly **1024 × 1024** pixels and uses an optimized palette. The date and lead headlines retain priority at thumbnail size; dense briefs and source tags require native resolution.

`main.ts` uses only Node standard-library modules to copy the committed image to `/output/entry.png`. It performs no network requests or rendering at grade time. Node 22 with native TypeScript execution, or newer, is sufficient:

```sh
node main.ts
MAKEFUN_OUTPUT_DIR=./out node main.ts
```

Build-time regeneration only:

```sh
python3 draw_poster.py
```

Pillow is the only build-time Python dependency. The renderer validates all selected timestamps against the frozen research window and verifies the image-size limit. Repeated entrypoint runs must produce the same SHA-256 as the committed PNG. MIT licensed. No bundle or submission is created by this repository.
