"""Render one day of @thelastlookarchive posts from a spec file.

Usage (from inside lastlook/):  python3 render.py specs/<YYYY-MM-DD>.json posts

Writes JPEGs (1080x1350) to the output folder:
  <date>_0900_object.jpg   morning "Object of the day"
  <date>_1300_fact.jpg     midday "Archive fact" card
  <date>_1830_<nn>.jpg     evening carousel slides (cover, plate, 5 story slides, end card)
Any of the three parts can be left out of the spec.
Needs Playwright with Chrome (/usr/bin/google-chrome) or Playwright's own Chromium.
"""
import json, html, sys, os, re, base64
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'fonts')

def font_face(name, file, style='normal', weight='400'):
    b64 = base64.b64encode(open(os.path.join(FONTS, file), 'rb').read()).decode()
    return f"@font-face{{font-family:'{name}';src:url(data:font/ttf;base64,{b64}) format('truetype');font-style:{style};font-weight:{weight}}}"

CSS = font_face('Cardo', 'Cardo-Regular.ttf') + font_face('Cardo', 'Cardo-Italic.ttf', 'italic') + font_face('Cardo', 'Cardo-Bold.ttf', 'normal', '700') + """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;background:#EDE7DC;color:#1B1915;position:relative;overflow:hidden;font-family:'Cardo',serif}
.paper{position:absolute;inset:0;background:radial-gradient(ellipse at 30% 20%,rgba(255,255,255,.35),transparent 60%),radial-gradient(ellipse at 80% 90%,rgba(120,100,70,.10),transparent 55%)}
.frame{position:absolute;inset:48px;border:1.5px solid #1B1915}
.frame2{position:absolute;inset:58px;border:.75px solid rgba(27,25,21,.55)}
.mono{font-family:'Courier 10 Pitch','Courier New','Liberation Mono',monospace;letter-spacing:.14em;text-transform:uppercase}
.top{position:absolute;top:96px;left:110px;right:110px;display:flex;justify-content:space-between;font-size:22px}
.bot{position:absolute;bottom:96px;left:110px;right:110px;display:flex;justify-content:space-between;font-size:20px;color:#55504A}
.rule{height:1.5px;background:#1B1915;margin:0}
.c{position:absolute;left:110px;right:110px}
.cov .no{top:230px;font-size:24px}
.cov .big{top:250px;font-size:420px;line-height:1;color:rgba(27,25,21,.07);font-style:italic;text-align:right}
.cov .designer{top:560px;font-size:44px;letter-spacing:.08em;text-transform:uppercase}
.cov .title{top:630px;font-size:150px;line-height:.98;font-style:italic}
.cov .season{bottom:330px;font-size:24px}
.cov .hook{bottom:200px;font-size:46px;font-style:italic;color:#3a352e}
.cov .r1{bottom:300px}
.bd .label{top:230px;font-size:24px}
.bd .roman{top:270px;font-size:200px;line-height:1;color:rgba(27,25,21,.09);right:110px;left:auto;font-style:italic}
.bd .head{top:500px;font-size:96px;line-height:1.05;font-style:italic}
.bd .text{top:0;font-size:48px;line-height:1.42}
.pl .label{top:150px;font-size:22px}
.pl .mat{position:absolute;left:110px;right:110px;top:200px;height:820px;background:#E4DDD0;border:1px solid rgba(27,25,21,.35);display:flex;align-items:center;justify-content:center;padding:22px}
.pl .mat img{max-width:100%;max-height:100%;object-fit:contain;box-shadow:0 2px 10px rgba(0,0,0,.18)}
.pl .ptitle{top:1045px;font-size:42px;font-style:italic;line-height:1.15}
.pl .psub{top:0;font-size:32px;color:#3a352e}
.pl .pcred{bottom:140px;font-size:17px;color:#6b655c}
.fact .label{top:300px;font-size:24px}
.fact .q{top:240px;font-size:300px;line-height:1;color:rgba(27,25,21,.08);font-style:italic}
.fact .head{top:420px;font-size:104px;line-height:1.05;font-style:italic}
.fact .text{top:0;font-size:48px;line-height:1.42}
.end .label{top:300px;font-size:24px}
.end .head{top:360px;font-size:84px;line-height:1.08;font-style:italic}
.end .cta{bottom:250px;font-size:40px;line-height:1.4}
"""
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII']

def e(t):
    """Escape text and turn straight quotes into curly ones."""
    t = re.sub(r'"(?=\w|\')', '“', t); t = t.replace('"', '”')
    t = re.sub(r"(?<=\w)'", '’', t); t = t.replace("'", '‘')
    return html.escape(t, quote=False)

def page(inner, left, right, footer):
    return f"""<html><head><style>{CSS}</style></head><body><div class=paper></div>
<div class=frame></div><div class=frame2></div>
<div class="top mono"><span>{left}</span><span>{right}</span></div>
{inner}
<div class="bot mono"><span>@thelastlookarchive</span><span>{footer}</span></div></body></html>"""

def img_b64(path):
    return base64.b64encode(open(os.path.join(HERE, path), 'rb').read()).decode()

def plate(pl, label):
    return f"""<div class=pl>
<div class="c label mono">{label}</div>
<div class=mat><img src="data:image/jpeg;base64,{img_b64(pl['img'])}"></div>
<div class="c ptitle">{e(pl['title'])}</div>
<div class="c psub">{e(pl['sub'])}</div>
<div class="c pcred mono">{e(pl.get('credit', '© Victoria and Albert Museum, London'))}</div></div>"""

FIT = """()=>{
  const t=document.getElementById('t');
  if(t){let s=150;while(t.scrollWidth>t.clientWidth+2||t.offsetHeight>320){s-=4;t.style.fontSize=s+'px'}}
  const pt=document.querySelector('.ptitle'),ps=document.querySelector('.psub');
  if(pt&&ps){let s=42;while(pt.offsetHeight>60){s-=2;pt.style.fontSize=s+'px'};ps.style.top=(pt.offsetTop+pt.offsetHeight+10)+'px'}
  const h=document.getElementById('h'),x=document.getElementById('x');
  if(h&&x){const max=h.dataset.max|0||220;let s=parseInt(getComputedStyle(h).fontSize);
    while(h.offsetHeight>max){s-=4;h.style.fontSize=s+'px'}
    x.style.top=(h.offsetTop+h.offsetHeight+60)+'px';
    let f=48;while(x.offsetTop+x.offsetHeight>1180){f-=2;x.style.fontSize=f+'px'}
    if(f<38) return 'TEXT TOO LONG: '+x.textContent.slice(0,40);}
  return 'ok';}"""

def main():
    spec_path, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    sp = json.load(open(spec_path)); d = sp['date']; no = sp['no']
    jobs = []
    if sp.get('object'):
        jobs.append((f'{d}_0900_object.jpg', page(plate(sp['object'], 'Object of the day'), 'The Last Look Archive', 'Object', f'No. {no}')))
    if sp.get('fact'):
        f = sp['fact']
        inner = f"""<div class=fact><div class="c q">“</div><div class="c label mono">Archive fact</div>
<div class="c head" id=h data-max=360>{e(f['head'])}</div><div class="c text" id=x>{e(f['body'])}</div></div>"""
        jobs.append((f'{d}_1300_fact.jpg', page(inner, 'The Last Look Archive', 'Archive fact', f'No. {no}')))
    if sp.get('carousel'):
        c = sp['carousel']; slides = []
        slides.append(f"""<div class=cov><div class="c big">{no}</div><div class="c no mono">The life of a collection</div>
<div class="c designer">{e(c['designer'])}</div><div class="c title" id=t>{e(c['title'])}</div>
<div class="c r1 rule"></div><div class="c season mono">{e(c['season'])}</div><div class="c hook">{e(c['hook'])}</div></div>""")
        if c.get('plate'):
            slides.append(plate(c['plate'], 'Plate I — From the archive'))
        for i, (lab, head, txt) in enumerate(c['slides']):
            slides.append(f"""<div class=bd><div class="c roman">{ROMAN[i]}</div><div class="c label mono">{ROMAN[i]}. {e(lab)}</div>
<div class="c head" id=h>{e(head)}</div><div class="c text" id=x>{e(txt)}</div></div>""")
        slides.append(f"""<div class=end><div class="c label mono">Next in the archive</div><div class="c head">{e(c['next'])}</div>
<div class="c cta">Follow <b>@thelastlookarchive</b> for the life of a new collection every day.<br><span style="font-style:italic;color:#55504A">Save this file for later.</span></div></div>""")
        n = len(slides)
        for k, s in enumerate(slides, 1):
            jobs.append((f'{d}_1830_{k:02d}.jpg', page(s, 'The Last Look Archive', f'No. {no}', f'{k:02d} / {n:02d}')))
    exe = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
    problems = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': 1350})
        for fn, h in jobs:
            pg.set_content(h); pg.wait_for_timeout(150)
            r = pg.evaluate(FIT)
            if r != 'ok': problems.append(f'{fn}: {r}')
            pg.screenshot(path=os.path.join(out, fn), type='jpeg', quality=92)
            print(fn)
        b.close()
    if problems:
        print('PROBLEMS:\n' + '\n'.join(problems)); sys.exit(1)

if __name__ == '__main__':
    main()
