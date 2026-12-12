"""Search Commons for vintage alcohol ads; keep public-domain bitmaps with a date before 1931."""
import json, re, sys, time
import commons

QUERIES = sys.argv[1:] or [
    "whisky advertisement", "whiskey advertisement", "gin advertisement poster",
    "absinthe poster", "cognac poster", "champagne poster advertisement",
    "rum advertisement", "brandy advertisement", "liqueur poster",
    "vermouth poster", "beer advertisement poster", "bitters advertisement",
    "Dewar's advertisement", "Johnnie Walker advertisement", "Guinness advertisement",
    "Bass ale advertisement", "Martini Rossi poster", "Bénédictine poster",
    "Cointreau poster", "Chartreuse poster", "Hennessy advertisement",
    "Moët Chandon poster", "Pabst advertisement", "Budweiser advertisement",
    "Schlitz beer advertisement", "Anheuser-Busch advertisement", "Gordon's gin",
    "Old Crow whiskey", "Jameson whiskey advertisement", "Bacardi advertisement",
    "Campari poster", "Cinzano poster", "Byrrh poster", "Dubonnet poster",
    "Pernod absinthe poster", "Kina Lillet poster", "Mumm champagne poster",
]


def strip(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def year_of(meta):
    s = strip(meta.get("DateTimeOriginal", {}).get("value", ""))
    m = re.findall(r"\b(1[7-9]\d\d)\b", s)
    return int(m[0]) if m else None


found = {}
try:
    found = {x["title"]: x for x in json.load(open("library_raw.json"))}
except FileNotFoundError:
    pass

for q in QUERIES:
    d = commons.get({
        "action": "query", "generator": "search", "gsrnamespace": "6",
        "gsrsearch": f"{q} filetype:bitmap", "gsrlimit": "50",
        "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": "1600",
    })
    pages = d.get("query", {}).get("pages", [])
    kept = 0
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = strip(meta.get("LicenseShortName", {}).get("value", ""))
        yr = year_of(meta)
        if not lic.lower().startswith(("public domain", "pd")):
            continue
        if not yr or yr > 1930:
            continue
        if min(ii.get("width", 0), ii.get("height", 0)) < 700:
            continue
        found[p["title"]] = {
            "title": p["title"], "year": yr, "license": lic,
            "w": ii["width"], "h": ii["height"],
            "url": ii.get("url"), "thumb": ii.get("thumburl"),
            "page": ii.get("descriptionurl"),
            "desc": strip(meta.get("ImageDescription", {}).get("value", ""))[:400],
            "artist": strip(meta.get("Artist", {}).get("value", ""))[:120],
            "query": q,
        }
        kept += 1
    print(f"{q}: {len(pages)} results, kept {kept}, total {len(found)}", flush=True)
    json.dump(list(found.values()), open("library_raw.json", "w"), indent=1)
    time.sleep(3)
