# @dailyresetting – content playbook

Faceless self-improvement Instagram account. Angle: small habits, no hype, 1% better daily.

## Posting plan
- 3 posts a day, US Eastern time (America/New_York; UTC-05:00 in winter, UTC-04:00 from the second Sunday of March to the first Sunday of November): 07:30 quote Reel, 12:30 carousel, 19:00 tip Reel.
- Plus 1 Story a day at 13:00 promoting that day's carousel: story(path, carousel headline), posted with metadata.instagram {type: "story", shouldShareToFeed: false}, one image asset, no caption needed.
- Buffer free plan: at most 10 scheduled posts at a time (Stories count). Never go over it. Fill the soonest empty slots first, in time order; feed posts take priority over a Story at the same date if only one slot is left.
- Captions: one-line hook, one question that invites comments, a save/share/follow line, then exactly 5 hashtags (Instagram's limit), always ending with #dailyresetting.
- Rotate topics so nothing repeats within a month: habits, mornings, focus, discipline, confidence, rest, boundaries, money discipline, growth, consistency.
- Only original wording. No quotes from famous people, no song lyrics, no other creators' lines.
- The free guide "The 7-Day Reset" is live at https://dailyresetting.gumroad.com/l/7dayreset (the link in bio). Every carousel's last slide uses the default CTA box (FREE GUIDE / The 7-Day Reset / → link in bio). Mention it in about 1 in 3 captions with a line like "Free 7-Day Reset → link in bio". Never say it costs money. The bio link goes to the shop page https://dailyresetting.gumroad.com, which lists the free 7-Day Reset and the paid 30-Day Reset (£7, https://dailyresetting.gumroad.com/l/30dayreset). Posts lead with the free guide; mention the 30-Day Reset in at most 1 caption a week, never in slides.

## Look
- Cream #F2EFE8, ink #16150F, burnt orange #C9441B (light orange #F08A5D on dark), bright orange #E8572A for some quote backgrounds.
- Fonts: Archivo Black for headlines (npm package @fontsource/archivo-black, file files/archivo-black-latin-400-normal.woff), Inter for body text.
- Carousels: 1080x1350 JPG, 5–6 slides: cover → optional dark statement → numbered points 01/02/03 → CTA slide.
- Reels: 1080x1920 MP4, 30 fps, 8–17 s, words pop in, progress bar. Every Reel gets original background music: after rendering, call add_music(path, seed) with a different seed each time (for example the date as a number plus the slot). Never use songs or audio from anywhere else.
- Grid previews: Instagram's profile grid shows every post as a 3:4 centre crop, and a Reel's cover is frame 0 unless set — which in these Reels is a blank background. So always set the cover: on each Reel's video asset add metadata.thumbnailOffset in milliseconds at a moment when the headline is fully shown (tip Reels: 2000, the first scene's hook; quote Reels: 5000, the full quote). Keep headlines inside the middle of the frame so the 3:4 crop never cuts them.
- `lib.py` in this repository draws both. It has `slide()`, `reel()`, `quote_reel()`, `add_music()` and `story()`.

## Where things are
- Media is hosted in this public repository. Buffer reads it from https://raw.githubusercontent.com/dailyresetting-media/dailyresetting-media/main/<file>
- Buffer organization "My organization" (6b1816c6130827f333947ad6), Instagram channel dailyresetting (6b1817d95ead0a865d5a0a2e).
- Instagram post settings: Reels use metadata.instagram {type: "reel", shouldShareToFeed: true}. Carousels use {type: "post", shouldShareToFeed: true} with several image assets. schedulingType "automatic", mode "customScheduled".
