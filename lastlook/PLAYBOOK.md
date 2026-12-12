# @thelastlookarchive — Playbook

A faceless Instagram page about **the lives of great fashion collections**: how each one came about, the show, how people reacted, and what happened to it afterwards. Tone: a well-read archivist. Clear, specific, a little wry. Plain English, no hype.

## Schedule (Europe/London)
Each day belongs to one collection from `collections.json` and has three posts:
- **09:00 — Object of the day**: one museum photo of a related garment, with a short story. Caption ends with "Tonight at 6:30: <teaser>".
- **13:00 — Archive fact**: one text card with a surprising true fact linked to the day's designer, plus a question in the caption.
- **18:30 — The carousel**: 8 slides telling the life of the collection.

Buffer free plan: at most **10 scheduled posts on this channel**. Fill slots in time order up to 10; keep anything extra as Buffer drafts with their dueAt set.

## Where things live
Everything for this account is in the `lastlook/` folder of the `dailyresetting-media/dailyresetting-media` repo. **Never touch files outside `lastlook/`** (the root belongs to @dailyresetting and `lastcall/` to @thelastcallarchive).
- `collections.json` — the collection bank, in posting order. `used` is null or the date it was posted.
- `specs/<YYYY-MM-DD>.json` — one spec per day (object, fact, carousel, captions, alt texts). This is the record of what went out.
- `src/` — downloaded museum photos. `vam.py` searches and downloads from the V&A.
- `render.py` — `python3 render.py specs/<date>.json posts` renders all of that day's images into `posts/`.
- `posts/` — finished JPEGs; Buffer pulls them from `https://raw.githubusercontent.com/dailyresetting-media/dailyresetting-media/main/lastlook/posts/<file>`.
- `fonts/` — Cardo, embedded by render.py.

## Images (strict)
- Only **museum photos of garments, shoes or accessories** (on mannequins, stands or flat). Use the V&A API via `vam.py` (`api.vam.ac.uk`, images from `framemark.vam.ac.uk`).
- **Never use photos of real people**: no runway shots, no portraits, no fashion photographs, no photos of designers or models.
- Prefer a piece from the exact collection. If the V&A has none, use a piece by the same designer from the same period and **label it honestly** with its real date (e.g. "Alexander McQueen, coat, c. 1995 — From the year of Highland Rape"). Never claim a piece is from a collection unless the museum record says so.
- Check the museum record with `vam.py info <id>` and look at every photo with the Read tool before using it (whole garment visible, sharp, no people).
- Credit every image: "© Victoria and Albert Museum, London" on the slide (render.py does this) and "Image: © Victoria and Albert Museum, London." in the caption.

## Research (most important rule: be accurate)
For each collection, search the web (at least 3 searches) and read reliable sources: museum records (V&A, the Met, Museum at FIT), Vogue Runway / Vogue archive reviews, major newspapers, Wikipedia, books cited there.
- Only state facts you found in a source during the run. Never invent dates, quotes, prices, numbers or anecdotes.
- If something is legend or disputed, say "reportedly" or leave it out. Use exact quotes only if they are famous and short (under 10 words), otherwise paraphrase.
- Write everything in your own words — never copy sentences from sources.
- Don't name real people except designers, well-known editors and models in their public role, and only for what they publicly did. No gossip, no health or private-life details.
- Avoid sexualised descriptions. If a collection's story is mainly about something Instagram would flag, pick the next one.

## The carousel (8 slides)
Spec `carousel`: `designer`, `title`, `season` ("Autumn/Winter 1995 · London"), `hook` (max ~8 words), `plate` {img, vam, title, sub}, `slides` = five [label, headline, text] lists in this order:
1. "The moment" — the context (headline like "Paris, 1947.")
2. "The show" — what was shown and how
3. "The reaction" — what critics/the public said
4. "The afterlife" — revivals, museums, resale, influence
5. "Why it matters" — one clear idea
Headline max ~6 words. Text 25–45 words. render.py exits with "TEXT TOO LONG" if it doesn't fit; shorten it.
`next` = the next collection's short name, e.g. "Yves Saint Laurent, Le Smoking (1966)".
`alt` = a list of 8 short alt texts, one per slide in order.

## Object post
Spec `object`: `img`, `vam`, `title` (max ~45 characters, e.g. "Christian Dior, ‘Maxim’s’ dress, 1947"), `sub` (max ~50 characters), `caption`, `alt`.
Caption:
```
From the archive: <designer>, <piece>, <date>.

<2–3 sentences from the museum record and your research, in your own words.>

Tonight at 6:30: <teaser for the carousel>.

Image: © Victoria and Albert Museum, London.

#<designer> #<3–4 specific tags> #fashionhistory #thelastlookarchive
```

## Fact card
Spec `fact`: `head` (one punchy true statement, max ~8 words), `body` (one or two sentences, 20–35 words), `caption`, `alt`.
Caption: one hook sentence, a question to spark comments, then 4–5 hashtags ending in #thelastlookarchive.

## Carousel caption
```
No. <NNN> — <Designer>, <Collection>, <season short e.g. AW 1995>.

<One or two sentences: the hook.> Swipe for the full life of the collection →

Image: © Victoria and Albert Museum, London.

#<designer> #<2–3 specific tags> #fashionhistory #archivefashion #thelastlookarchive
```
`no` is the collection id padded to 3 digits.

## Variety
Follow the order in `collections.json`, but don't post the same designer on two days in a row (skip ahead one and come back). Facts must not repeat facts already used in earlier specs.

## Keeping the bank full
When fewer than 10 collections are unused, add 10 more to `collections.json` (new ids, `used: null`): famous, well-documented collections from different decades and countries (e.g. Chanel 1950s comeback, Halston, Issey Miyake Pleats Please, Alaïa, Yohji Yamamoto debut, Hedi Slimane Dior Homme, Phoebe Philo Céline, Martine Sitbon, Moschino, Ossie Clark, Biba, Mary Quant). Only add ones you can verify.

## Buffer
Organization `6b1816c6130827f333947ad6`, channel `6b1d76205ead0a865dab8f66`. Upload images with `upload_asset` using the raw GitHub URL, wait until each asset is "ready", then `create_post` with schedulingType "automatic", mode "customScheduled", dueAt in Europe/London with the right offset (+00:00 winter, +01:00 summer), images in order each with altText, metadata.instagram {type: "post", shouldShareToFeed: true}. If the 10-post limit is reached, create the rest with saveToDraft true (same dueAt) so a later run can schedule them.
