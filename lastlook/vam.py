"""Find and download garment photos from the V&A collections API.

Search:    python3 vam.py search "Dior 1947" [maker]
Details:   python3 vam.py info O75379
Download:  python3 vam.py get O75379 src/dior_bar_1947.jpg

Search prints: systemNumber | title | object type | date | maker | image id.
Only use photos of garments, shoes or accessories on stands or mannequins.
Never use photos of real people (runway shots, portraits, fashion photographs).
"""
import json, sys, urllib.request, urllib.parse
from io import BytesIO

API = 'https://api.vam.ac.uk/v2'

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'thelastlookarchive/1.0'})
    return urllib.request.urlopen(req, timeout=60).read()

def search(q, maker=None, n=25):
    p = {'q': q, 'images_exist': 1, 'page_size': n}
    if maker: p['q_actor'] = maker
    d = json.loads(fetch(f'{API}/objects/search?' + urllib.parse.urlencode(p)))
    for r in d['records']:
        print(r['systemNumber'], '|', r.get('_primaryTitle') or '-', '|', r.get('objectType'), '|',
              r.get('_primaryDate'), '|', (r.get('_primaryMaker') or {}).get('name'), '|', r.get('_primaryImageId'))

def info(sid):
    d = json.loads(fetch(f'{API}/object/{sid}'))['record']
    print('Title:', [t.get('title') for t in d.get('titles', [])])
    print('Type:', d.get('objectType'))
    print('Date:', [x.get('date', {}).get('text') for x in d.get('productionDates', [])])
    print('Makers:', [m.get('name', {}).get('text') for m in d.get('artistMakerPerson', [])])
    print('Summary:', d.get('summaryDescription'))
    print('Physical:', d.get('physicalDescription'))
    print('Images:', d.get('images'))
    return d

def get(sid, out):
    d = json.loads(fetch(f'{API}/object/{sid}'))['record']
    img = (d.get('images') or [None])[0]
    if not img: sys.exit('no image for ' + sid)
    data = fetch(f'https://framemark.vam.ac.uk/collections/{img}/full/1600,/0/default.jpg')
    from PIL import Image
    im = Image.open(BytesIO(data)).convert('RGB'); im.save(out, quality=90)
    print('saved', out, im.size)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'search': search(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == 'info': info(sys.argv[2])
    elif cmd == 'get': get(sys.argv[2], sys.argv[3])
