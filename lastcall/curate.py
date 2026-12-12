"""Dedupe and filter the raw Commons harvest into library.json."""
import json, re, unicodedata

RAW = json.load(open("library_raw.json"))
EXCLUDE = re.compile(
    r"chemins de fer|paris-lyon|plm\.|railway|cadillac|wizard of oz|diaries|gazette|gillray|"
    r"\(BM |anticipation|aviation|biscuits|chocolat|twelve at noon|islander|town talk|"
    r"drames de l'ile|kalend|grande chartreuse - entr|route de la grande|detail,|"
    r"\(cropped text\)|maîtres de l'affiche|cocaine|monument de la paix", re.I)
ALCOHOL = re.compile(
    r"whisk|bourbon|rye|gin\b|absinth|cognac|champagne|champagner|rum\b|rhum|brandy|liqu|"
    r"vermouth|beer|bière|bier|bock|ale\b|stout|lager|brew|bitter|amer |wine|vin\b|vins|"
    r"bénédictine|benedictine|chartreuse|curaçao|anisette|kina|quinquina|dubonnet|cinzano|"
    r"campari|martell|hennessy|bisquit|pernod|guinness|pabst|schlitz|anheuser|budweiser|"
    r"apéritif|aperitif|aperitivo|digestif|abricotine|marquisette|angelus|heidsieck|mumm|"
    r"moët|clicquot|ruinart|bacardi|walker|dewar|old crow|belle of nelson|rainier|cascade|"
    r"fine d'alg|otard|frapin|pellisson|gautier|byrrh|lillet|picon|sherry|porto|port wine|"
    r"punch|kirsch|marc\b|eau-de-vie|grappa|sake", re.I)


def norm(t):
    t = t[5:]  # drop "File:"
    t = re.sub(r"\.(jpe?g|png|tiff?)$", "", t, flags=re.I)
    t = re.sub(r"\(cropped\)|LCCN\s?\d+|btv\w+|asset \w+|pga\d+\w*|\(\d\)", "", t)
    t = re.sub(r"\s*-\s*affiche\s*-.*$|\s*affiche,.*$|\s*-\s*\(affiche\).*$|: \[affiche\].*$", "", t, flags=re.I)
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9]+", " ", t).strip()
    return " ".join(t.split()[:6])


def score(x):
    s = 0
    if not x["title"].lower().endswith((".tif", ".tiff")):
        s += 10
    if "cropped" in x["title"].lower():
        s -= 3
    px = x["w"] * x["h"]
    s += 3 if 2e6 < px < 2.5e8 else 0
    return s


groups = {}
for x in RAW:
    text = x["title"] + " " + x["desc"]
    if EXCLUDE.search(x["title"]) or not ALCOHOL.search(text):
        continue
    groups.setdefault(norm(x["title"]), []).append(x)

lib = []
for k, xs in groups.items():
    best = max(xs, key=score)
    best["key"] = k
    lib.append(best)
lib.sort(key=lambda x: x["year"])
for i, x in enumerate(lib, 1):
    x["id"] = f"lca{i:03d}"
json.dump(lib, open("library.json", "w"), indent=1, ensure_ascii=False)
print(len(RAW), "raw ->", len(lib), "kept")
for x in lib:
    print(x["id"], x["year"], x["title"][5:80])
