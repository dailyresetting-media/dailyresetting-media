"""Small, polite Wikimedia Commons API helper (retries on 429)."""
import json, sys, time, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "TheLastCallArchive/0.1 (https://www.instagram.com/thelastcallarchive/) python-urllib"


def get(params, tries=6):
    params = dict(params, format="json", formatversion="2")
    url = API + "?" + urllib.parse.urlencode(params)
    for i in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = int(e.headers.get("retry-after") or 10) + 2
                print(f"429, waiting {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
    raise RuntimeError("rate limited")


def download(url, path, tries=6):
    for i in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
                f.write(r.read())
            return path
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(int(e.headers.get("retry-after") or 10) + 2)
                continue
            raise
    raise RuntimeError("rate limited")


def members(cat, ns="6|14"):
    out, cont = [], {}
    while True:
        d = get({"action": "query", "list": "categorymembers", "cmtitle": cat,
                 "cmlimit": "500", "cmnamespace": ns, **cont})
        out += d["query"]["categorymembers"]
        if "continue" not in d:
            return out
        cont = d["continue"]


def info(titles):
    """imageinfo + extmetadata for up to 50 file titles."""
    d = get({"action": "query", "prop": "imageinfo", "titles": "|".join(titles),
             "iiprop": "url|size|extmetadata", "iiurlwidth": "1600"})
    return d["query"]["pages"]
