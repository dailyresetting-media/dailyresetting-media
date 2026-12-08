# @dailyresetting – content playbook

Faceless self-improvement Instagram account. Angle: small habits, no hype, 1% better daily.

## Posting plan
- 3 posts a day, UK time (Europe/London): 07:30 quote Reel, 12:30 carousel, 19:00 tip Reel.
- Plus 1 Story a day at 13:00 promoting that day's carousel: story(path, carousel headline), posted with metadata.instagram {type: "story", shouldShareToFeed: false}, one image asset, no caption needed.
- Buffer free plan: at most 10 scheduled posts at a time (Stories count). Never go over it. Fill the soonest empty slots first, in time order; feed posts take priority over a Story at the same date if only one slot is left.
- Captions: one-line hook, one question that invites comments, a save/share/follow line, then exactly 5 hashtags (Instagram's limit), always ending with #dailyresetting.
- Rotate topics so nothing repeats within a month: habits, mornings, focus, discipline, confidence, rest, boundaries, money discipline, growth, consistency.
- Only original wording. No quotes from famous people, no song lyrics, no other creators' lines.
- No free guide exists yet, so never mention a guide, link in bio, or freebie.

## Look
- Cream #F2EFE8, ink #16150F, burnt orange #C9441B (light orange #F08A5D on dark), bright orange #E8572A for some quote backgrounds.
- Fonts: Archivo Black for headlines (npm package @fontsource/archivo-black, file files/archivo-black-latin-400-normal.woff), Inter for body text.
- Carousels: 1080x1350 JPG, 5–6 slides: cover → optional dark statement → numbered points 01/02/03 → CTA slide.
- Reels: 1080x1920 MP4, 30 fps, 8–17 s, words pop in, progress bar. Every Reel gets original background music: after rendering, call add_music(path, seed) with a different seed each time (for example the date as a number plus the slot). Never use songs or audio from anywhere else.
- `lib.py` in this repository draws both. It has `slide()`, `reel()`, `quote_reel()`, `add_music()` and `story()`.

## Where things are
- Media is hosted in this public repository. Buffer reads it from https://raw.githubusercontent.com/dailyresetting-media/dailyresetting-media/main/<file>
- Buffer organization "My organization" (6b1816c6130827f333947ad6), Instagram channel dailyresetting (6b1817d95ead0a865d5a0a2e).
- Instagram post settings: Reels use metadata.instagram {type: "reel", shouldShareToFeed: true}. Carousels use {type: "post", shouldShareToFeed: true} with several image assets. schedulingType "automatic", mode "customScheduled".
