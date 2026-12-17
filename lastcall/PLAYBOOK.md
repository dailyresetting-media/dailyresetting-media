# @thelastcallarchive — Playbook

A faceless Instagram page that posts **real vintage alcohol advertisements** (posters, magazine ads, labels, trade cards) with the **true story behind each one**. Tone: a well-read bartender telling you something surprising. Curious, warm, a little dry. Never glamorises heavy drinking, never targets under-18s.

## Schedule (Europe/London)
Three carousel posts a day: **12:15**, **17:45**, **21:15**.
Buffer free plan: max **10 scheduled posts per channel**. Fill slots in time order up to 10.

## Where things live
Everything for this account is in the `lastcall/` folder of the `dailyresetting-media/dailyresetting-media` repo. **Never touch files outside `lastcall/`** (the root belongs to @dailyresetting).

- `library.json` — the ad library. Each entry: `id`, `title` (Commons file), `year`, `license`, `url`, `page`, `desc`, `artist`, `used` (null, or the date+slot it was posted).
- `src/<id>.jpg` — downloaded scans (max 2000 px). Download missing ones with `commons.py` (see below).
- `render.py` — renders slides from a post spec. `fonts/` — fonts it needs.
- `posts/<YYYY-MM-DD>_<HHMM>_<n>.jpg` — finished slides (these are what Buffer pulls).
- `specs/<YYYY-MM-DD>_<HHMM>.json` — the spec + caption for each post (record of what went out).

## Picking ads
- Pick unused entries from `library.json`. Mix it up: don't post the same brand, artist or drink type twice in a row, and don't repeat a brand within 7 days. Alternate eras and countries (US / French / Italian / British...).
- Prefer striking images and ads with a real story (famous artists such as Mucha, Cappiello, Chéret, Privat-Livemont; famous brands; Prohibition-era oddities; medicinal "bitters" claims).
- Skip anything that turns out not to be an alcohol ad, is a near-duplicate of a posted one, is too low-res or blurry when you look at it, or shows nudity/sexualised content that Instagram would flag. Mark skipped entries `"used": "skip"`.
- Copyright: only works **published in 1930 or earlier** and marked public domain on Commons. Never use anything later.

## Downloading a scan
Wikimedia only serves **standard thumbnail widths** (960, 1280, 1920) to us and rate-limits hard. Use:
`python3 -c "import sys; sys.path.insert(0,'.'); import commons; ..."` with the thumb URL pattern
`https://upload.wikimedia.org/wikipedia/commons/thumb/<a>/<ab>/<File>/<W>px-<File>` (add `.jpg` after the name for .tif files), where W is 1920 if the original is wider than 1920, else 1280, else 960 (or the original URL if smaller than 960). Strip the `?utm_...` query from the API's `url` before building this, or you get a 400. `commons.download()` retries 429s by itself; expect about one image a minute. Save with Pillow as RGB JPEG, longest side 2000, quality 88, to `src/<id>.jpg`. Look at it with the Read tool before using it.

## Research (most important rule: be accurate)
For every ad, search the web (at least 2 searches) and read reliable sources: museum/library records (LoC, BnF, V&A, LACMA, Met, Poster House), Wikipedia, brand histories, reputable drinks writers. Check the Commons file page description too.
- Only state facts you found in a source during this run. Never invent dates, quotes, sales figures or anecdotes.
- If a story is legend or disputed (e.g. "Grant's favourite whiskey"), say so: "legend says", "reportedly".
- If you can't find enough to say something interesting and true, pick a different ad.
- Write everything in your own words — never copy sentences from sources.

## Carousel structure (4–5 slides)
1. **Cover** (automatic): the ad, the year, the brand line.
2. **The story** — `{"type":"story","label":"The story", ...}`: who made it, what it was selling, the hook.
3. **Look closer** — `{"type":"detail","box":[x0,y0,x1,y1],"caption":...}`: zoom on one telling detail (a slogan, the mascot, a medical claim, the artist's signature). Box is fractions of the image, aspect between 1:2 and 2:1 (render.py refuses thin strips); check the crop by viewing the slide.
4. **What happened next** — another story slide: the brand's fate, Prohibition, the artist's career, a surprising twist.
5. **End card** — `{"type":"end"}`.

Story slide rules: title max ~9 words, punchy. Body 2 short paragraphs, 45–75 words total. `render.py` refuses text that doesn't fit; shorten it.
`year` can be "1896" or "c. 1860". `brand` is "Brand · Artist" or "Brand · Maker", short enough for one line.

## Caption
```
<Hook line — one sentence that makes people stop.>

<2–3 short paragraphs telling the story in more depth than the slides, ~80–140 words.>

🎨 <Artist or "Artist unknown"> · <Country>, <year>
📜 Public domain, via Wikimedia Commons

<A question to spark comments, e.g. "Would this ad work today?">

#vintageads #vintageposter #<3–6 specific tags: era, drink, artist, brand, style e.g. #artnouveau #cappiello #absinthe #bourbonhistory #prohibition #advertisinghistory>

Archive material for history lovers. 18+ · Please drink responsibly.
```
Max 10 hashtags. No links. No calls to buy alcohol, no prices, no "drink this".

## Instagram safety
- The account is an archive/history page; it is not selling alcohol. Never write captions encouraging drinking, drunkenness, or drinking with/for minors.
- Avoid nudity. Privat-Livemont/Mucha bare-shoulder imagery is fine; full nudity is not — skip it.

## Rendering & checking
```
python3 render.py specs/<name>.json posts/
```
Then look at **every slide** with the Read tool. Fix anything cut off, overlapping, badly cropped, or a detail box that misses the detail.

## Publishing
1. `git add lastcall/ && git commit` (author "Claude", noreply@anthropic.com), push with `git -c push.negotiate=true push origin main`. If rejected because main moved (the @dailyresetting task also pushes here), `git fetch --depth=5 origin main`, `git rebase origin/main`, push again.
2. Check every slide URL returns 200: `https://raw.githubusercontent.com/dailyresetting-media/dailyresetting-media/main/lastcall/posts/<file>` (retry for up to a minute).
3. Buffer (organization 6b1816c6130827f333947ad6, channel **6b1d2a2e5ead0a865da782c7** = thelastcallarchive — never post to the dailyresetting channel): `upload_asset` with each raw URL, wait until assets are `ready` (`list_assets`), then `create_post` with `schedulingType: "automatic"`, `mode: "customScheduled"`, `dueAt` in Europe/London with the right offset (+00:00 winter, +01:00 summer), images in order each with `altText` (describe the ad), and `metadata.instagram {type: "post", shouldShareToFeed: true}`.
4. Set `used` to e.g. `"2026-12-13 12:15"` in `library.json`, save the spec + caption in `specs/`, commit and push again.
