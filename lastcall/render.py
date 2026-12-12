"""Render @thelastcallarchive carousel slides (1080x1350 JPEG).

Usage:  python3 render.py post.json OUTDIR
post.json:
{
  "id": "lca063",                 # library id (source image is src/<id>.jpg)
  "name": "2026-12-13_1200",      # file prefix
  "year": "1896",
  "brand": "Absinthe Robette",
  "credit": "Poster by Privat-Livemont, Brussels",
  "slides": [
     {"type": "story", "label": "The story", "title": "...", "body": "..."},
     {"type": "detail", "box": [x0, y0, x1, y1], "caption": "..."},   # box = fractions of the image
     {"type": "story", "label": "What happened next", "title": "...", "body": "..."},
     {"type": "end"}
  ]
}
Slide 1 (the ad itself) is always made automatically.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n: os.path.join(HERE, "fonts", n)
W, H = 1080, 1350
SAFE = 64                    # keeps text inside the 3:4 grid crop
INK = (21, 17, 13)
INK2 = (33, 27, 21)
CREAM = (239, 230, 210)
PAPER = (236, 226, 203)
BRASS = (196, 160, 74)
OXBLOOD = (122, 30, 30)
MUTED = (110, 98, 84)
HANDLE = "@thelastcallarchive"


def font(name, size):
    return ImageFont.truetype(F(name), size)


DISPLAY = lambda s: font("abril-fatface-400-normal.ttf", s)
SERIF = lambda s: font("libre-baskerville-400-normal.ttf", s)
SERIF_I = lambda s: font("libre-baskerville-400-italic.ttf", s)
SERIF_B = lambda s: font("libre-baskerville-700-normal.ttf", s)
CAPS = lambda s: font("oswald-700-normal.ttf", s)
CAPS_L = lambda s: font("oswald-400-normal.ttf", s)


def spaced(d, xy, text, f, fill, tracking=0.18, anchor="l"):
    """Letter-spaced small caps. anchor l / m / r on x."""
    text = text.upper()
    gap = f.size * tracking
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + gap * (len(text) - 1)
    x, y = xy
    if anchor == "m":
        x -= total / 2
    elif anchor == "r":
        x -= total
    for c, w in zip(text, widths):
        d.text((x, y), c, font=f, fill=fill)
        x += w + gap
    return total


def wrap(d, text, f, width):
    lines = []
    for para in text.split("\n"):
        words, line = para.split(), ""
        for w in words:
            t = (line + " " + w).strip()
            if d.textlength(t, font=f) <= width:
                line = t
            else:
                if line:
                    lines.append(line)
                line = w
        lines.append(line)
    return lines


def grain(img, amount=10):
    noise = Image.effect_noise(img.size, amount).convert("L")
    return Image.composite(img, Image.blend(img, Image.merge("RGB", [noise] * 3), 0.06),
                           Image.new("L", img.size, 255))


def paper_bg(color):
    img = Image.new("RGB", (W, H), color)
    n = Image.effect_noise((W // 2, H // 2), 18).convert("L").resize((W, H))
    tint = Image.merge("RGB", [n] * 3)
    img = Image.blend(img, tint, 0.045)
    # soft vignette
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse((-W * .25, -H * .2, W * 1.25, H * 1.2), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGB", (W, H), tuple(int(c * .82) for c in color))
    return Image.composite(img, dark, v)


def footer(d, i, n, dark):
    col = MUTED if not dark else (150, 132, 108)
    spaced(d, (SAFE, H - 78), HANDLE, CAPS_L(22), col, 0.16)
    spaced(d, (W - SAFE, H - 78), f"{i} / {n}", CAPS_L(22), col, 0.16, anchor="r")


def cover(src, post, n):
    img = paper_bg(INK)
    d = ImageDraw.Draw(img)
    spaced(d, (W / 2, 52), "The Last Call Archive", CAPS(24), BRASS, 0.32, anchor="m")
    # fit the ad
    top, bottom = 108, H - 250
    box_w, box_h = W - 2 * SAFE - 24, bottom - top
    ad = ImageOps.contain(src, (box_w, box_h), Image.LANCZOS)
    x = (W - ad.width) // 2
    y = top + (box_h - ad.height) // 2
    sh = Image.new("L", (ad.width + 60, ad.height + 60), 0)
    ImageDraw.Draw(sh).rectangle((30, 30, ad.width + 30, ad.height + 30), fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.paste((0, 0, 0), (x - 30 + 6, y - 30 + 10), sh)
    img.paste(ad, (x, y))
    d.rectangle((x - 10, y - 10, x + ad.width + 9, y + ad.height + 9), outline=BRASS, width=2)
    # caption block
    yr_f = DISPLAY(96)
    d.text((W / 2, H - 228), str(post["year"]), font=yr_f, fill=BRASS, anchor="ma")
    brand_f = SERIF_I(36)
    brand = post["brand"]
    while d.textlength(brand, font=brand_f) > W - 2 * SAFE and brand_f.size > 24:
        brand_f = SERIF_I(brand_f.size - 2)
    d.text((W / 2, H - 112), brand, font=brand_f, fill=CREAM, anchor="ma")
    if n > 1:
        col = (150, 132, 108)
        ax = W - SAFE
        d.line((ax - 30, H - 40, ax, H - 40), fill=col, width=2)
        d.line((ax - 9, H - 47, ax, H - 40), fill=col, width=2)
        d.line((ax - 9, H - 33, ax, H - 40), fill=col, width=2)
        spaced(d, (ax - 44, H - 52), "swipe for the story", CAPS_L(20), col, 0.12, anchor="r")
    return img


def story(s, i, n):
    img = paper_bg(PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = SAFE + 24, W - SAFE - 24
    y = 120
    spaced(d, (x0, y), s.get("label", "The story"), CAPS(26), OXBLOOD, 0.28)
    y += 62
    d.line((x0, y, x0 + 90, y), fill=OXBLOOD, width=3)
    y += 44
    tf = DISPLAY(70)
    lines = wrap(d, s["title"], tf, x1 - x0)
    while len(lines) > 3 and tf.size > 50:
        tf = DISPLAY(tf.size - 4)
        lines = wrap(d, s["title"], tf, x1 - x0)
    for ln in lines:
        d.text((x0, y), ln, font=tf, fill=INK)
        y += int(tf.size * 1.12)
    y += 50
    bf = SERIF(34)
    limit = H - 160
    for size in range(40, 25, -1):
        bf = SERIF(size)
        lh = int(size * 1.62)
        paras = [wrap(d, p, bf, x1 - x0) for p in s["body"].split("\n\n")]
        need = sum(len(p) * lh for p in paras) + (len(paras) - 1) * int(lh * .55)
        if y + need <= limit:
            break
    for p in paras:
        for ln in p:
            d.text((x0, y), ln, font=bf, fill=INK2)
            y += lh
        y += int(lh * .55)
    if y > limit + 10:
        raise ValueError(f"slide {i}: body text too long ({y}px > {limit}px)")
    footer(d, i, n, False)
    return img


def detail(src, s, i, n):
    img = paper_bg(INK)
    d = ImageDraw.Draw(img)
    spaced(d, (W / 2, 52), s.get("label", "Look closer"), CAPS(24), BRASS, 0.32, anchor="m")
    bx = s["box"]
    asp = ((bx[2] - bx[0]) * src.width) / max(1, (bx[3] - bx[1]) * src.height)
    if not 0.5 <= asp <= 2.0:
        raise ValueError(f"slide {i}: detail box aspect {asp:.2f} is too extreme; use a box between 1:2 and 2:1")
    crop = src.crop((int(bx[0] * src.width), int(bx[1] * src.height),
                     int(bx[2] * src.width), int(bx[3] * src.height)))
    top, bottom = 112, H - 300
    c = ImageOps.contain(crop, (W - 2 * SAFE, bottom - top), Image.LANCZOS)
    if c.width < W - 2 * SAFE and c.height < bottom - top:
        c = ImageOps.contain(crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS),
                             (W - 2 * SAFE, bottom - top), Image.LANCZOS)
    x = (W - c.width) // 2
    y = top + (bottom - top - c.height) // 2
    img.paste(c, (x, y))
    d.rectangle((x - 10, y - 10, x + c.width + 9, y + c.height + 9), outline=BRASS, width=2)
    cf = SERIF_I(32)
    yy = H - 262
    for ln in wrap(d, s["caption"], cf, W - 2 * SAFE - 40)[:4]:
        d.text((W / 2, yy), ln, font=cf, fill=CREAM, anchor="ma")
        yy += 48
    footer(d, i, n, True)
    return img


def end(i, n):
    img = paper_bg(INK)
    d = ImageDraw.Draw(img)
    d.text((W / 2, 430), "Last call.", font=DISPLAY(118), fill=BRASS, anchor="ma")
    d.line((W / 2 - 60, 600, W / 2 + 60, 600), fill=BRASS, width=2)
    f = SERIF(36)
    y = 650
    for ln in ["A new old ad, three times a day.", "Follow for the stories behind", "the bottles."]:
        d.text((W / 2, y), ln, font=f, fill=CREAM, anchor="ma")
        y += 58
    spaced(d, (W / 2, 880), HANDLE, CAPS(30), CREAM, 0.2, anchor="m")
    spaced(d, (W / 2, H - 150), "Archive material · Please drink responsibly · 18+",
           CAPS_L(19), (150, 132, 108), 0.12, anchor="m")
    footer(d, i, n, True)
    return img


def render(post, outdir):
    src = Image.open(os.path.join(HERE, "src", post["id"] + ".jpg")).convert("RGB")
    slides = post.get("slides", [])
    n = 1 + len(slides)
    out = []
    imgs = [cover(src, post, n)]
    for k, s in enumerate(slides, start=2):
        t = s["type"]
        imgs.append(story(s, k, n) if t == "story" else detail(src, s, k, n) if t == "detail" else end(k, n))
    os.makedirs(outdir, exist_ok=True)
    for k, im in enumerate(imgs, start=1):
        p = os.path.join(outdir, f"{post['name']}_{k}.jpg")
        im.save(p, quality=90, subsampling=0)
        out.append(p)
    return out


if __name__ == "__main__":
    post = json.load(open(sys.argv[1]))
    for p in render(post, sys.argv[2]):
        print(p)
