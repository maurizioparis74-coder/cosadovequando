"""
Cosa Dove Quando – generatore automatico di grafiche e reel per la coda di pubblicazione.

Riceve la descrizione di un'uscita (JSON preparato da Haiku nello script del calendario)
e crea i file in media/<id>.png (post 1080x1350), media/<id>-storia.png (storia 1080x1920)
oppure media/<id>.mp4 (reel «La settimana», 1080x1920, ~20 s con musica nostra).

Stessi modelli usati finora a mano (guida/daily.py, guida/reel06.py).
"""
import html, json, os, subprocess, sys, tempfile

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # radice del repository
SOC = os.path.join(R, 'social')
SF = os.path.join(SOC, 'sfondi')
F1 = os.path.join(R, 'fonts', 'bricolage-grotesque-latin-wght-normal.woff2')
F2 = os.path.join(R, 'fonts', 'bricolage-grotesque-latin-ext-wght-normal.woff2')
LOGO = open(os.path.join(SOC, 'logo.svg'), encoding='utf-8').read()
SFONDI = sorted(f for f in os.listdir(SF) if f.endswith('.jpg'))

PIN = {'sagre': '#E0A21C', 'cultura': '#3B6FB6', 'concerti': '#7A4BC9', 'natura': '#3E8A6E'}
COL = {'teatro': ('#1F4E8C', '#D9E6F7'), 'concerti': ('#5B3A9E', '#E6DDF7'), 'bambini': ('#2C7A57', '#D7EEE2'),
       'sagre': ('#8E2338', '#F5D9DF'), 'cultura': ('#C8452A', '#FFE1C7'), 'natura': ('#12707A', '#D3EEF0'),
       'libri': ('#12707A', '#D3EEF0')}
LAB = {'teatro': 'Teatro', 'concerti': 'Concerti', 'bambini': 'Con i bambini', 'sagre': 'Sagre e feste',
       'cultura': 'Cultura', 'natura': 'Natura', 'libri': 'Libri'}
URL = {'trentino': 'cosadovequando.it/trentino', 'treviso': 'cosadovequando.it/treviso'}

e = lambda s: html.escape(str(s or ''), quote=False)


def sfondo(nome, fallback='trentino-19043551.jpg'):
    nome = os.path.basename(str(nome or ''))
    return nome if nome in SFONDI else fallback


def pin(col, w=34):
    return (f'<svg width="{w}" height="{int(w*48/36)}" viewBox="0 0 36 48"><path d="M18 47 C8 35 0 27 0 18 A18 18 0 1 1 36 18 '
            f'C36 27 28 35 18 47 Z" fill="{col}"/><circle cx="18" cy="18" r="6" fill="#FFF4E6"/></svg>')


FONT = (f"@font-face{{font-family:B;font-weight:200 800;src:url(file://{F1}) format('woff2')}}"
        f"@font-face{{font-family:B;font-weight:200 800;src:url(file://{F2}) format('woff2');unicode-range:U+0100-024F}}")

# ---------------------------------------------------------------- post / storia «Stasera · Oggi · Domani · Weekend»
CSS_POST = FONT + '''*{box-sizing:border-box}body{margin:0;font-family:B,sans-serif;color:#2A1712}
.s{width:1080px;height:1350px;display:flex;flex-direction:column;padding:64px 72px 56px;position:relative;overflow:hidden;background:#C8452A;color:#FFF4E6}
.top{display:flex;align-items:center;justify-content:space-between}
.badge{background:#FFF4E6;border-radius:28px;padding:16px 20px;display:inline-flex}.badge .logo{width:110px;height:94px}
.wm{font-size:44px;font-weight:800;letter-spacing:-.03em;margin-left:22px}.wm span{color:#F6C343}
.chip{font-size:28px;font-weight:700;background:#F6C343;color:#2A1712;border-radius:999px;padding:12px 28px;white-space:nowrap}
h1{font-size:104px;font-weight:800;line-height:.98;letter-spacing:-.03em;margin:48px 0 0;color:#FFF4E6}
h1 em{font-style:normal;color:#F6C343}
.sub{font-size:36px;font-weight:500;color:#FFE1C7;margin-top:14px;line-height:1.25}
.list{margin-top:30px;display:flex;flex-direction:column}
.it{display:flex;gap:26px;padding:22px 0;border-top:2px solid rgba(255,244,230,.25)}
.it svg{flex:none;margin-top:6px}.it svg circle{fill:#C8452A}
.it .t{font-size:46px;font-weight:800;line-height:1.1;color:#FFF4E6}
.it .d{font-size:34px;font-weight:500;color:#FFE1C7;margin-top:8px;line-height:1.3}
.foot{margin-top:auto;display:flex;flex-direction:column;align-items:flex-start;gap:10px;padding-top:28px}
.s>*{position:relative}
'''


def overlay(variante, img, storia):
    u = f'file://{SF}/{img}'
    if variante == 'B':  # foto a tutto schermo, velatura scura dal basso
        return (f'.s{{background:#2A1712 url({u}) center/cover no-repeat}}'
                '.s:before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,12,10,.30) 0%,'
                'rgba(20,12,10,.05) 20%,rgba(20,12,10,.72) 48%,rgba(20,12,10,.94) 100%)}')
    h, mt = (560, 190) if storia else (520, 170)  # foto in alto, pannello corallo sotto
    return (f'.s{{background:#C8452A}}.s:before{{content:"";position:absolute;left:0;right:0;top:0;height:{h}px;background:url({u}) center/cover no-repeat}}'
            f'.s:after{{content:"";position:absolute;left:0;right:0;top:0;height:{h}px;background:linear-gradient(180deg,rgba(0,0,0,.45),'
            f'rgba(0,0,0,.05) 40%,rgba(200,69,42,0) 70%,#C8452A 100%)}}.s>*{{z-index:1}}.s h1{{margin-top:{mt}px!important;text-shadow:0 4px 24px rgba(0,0,0,.45)}}')


def html_post(g, storia=False):
    """g: chip, titolo, titolo_evidenza, sottotitolo, eventi[{cat,titolo,dettaglio}], info, cta, sfondo, variante"""
    items = ''.join(f'<div class="it">{pin(PIN.get(x.get("cat"), PIN["cultura"]))}<div><div class="t">{e(x.get("titolo"))}</div>'
                    f'<div class="d">{e(x.get("dettaglio"))}</div></div></div>' for x in g.get('eventi', [])[:4])
    n = len(g.get('eventi', []))
    extra = '.it{padding:15px 0}.it .t{font-size:42px}.it .d{font-size:31px}' if n >= 4 else ''
    if storia:
        extra += '.s{height:1920px;padding-bottom:600px}'
    css = CSS_POST + overlay(g.get('variante', 'C'), sfondo(g.get('sfondo')), storia) + extra
    return f'''<!doctype html><html lang="it"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="s">
<div class="top"><div style="display:flex;align-items:center"><span class="badge">{LOGO}</span><span class="wm">cosadove<span>quando</span></span></div><span class="chip">{e(g.get("chip"))}</span></div>
<h1>{e(g.get("titolo"))}<br><em>{e(g.get("titolo_evidenza"))}</em></h1>
<div class="sub">{e(g.get("sottotitolo"))}</div>
<div class="list">{items}</div>
<div class="foot"><div style="font-size:26px;color:#FFE1C7">{e(g.get("info"))}</div><div style="font-size:36px;font-weight:800;color:#F6C343">{e(g.get("cta"))}</div></div>
</div></body></html>'''


# ---------------------------------------------------------------- reel «La settimana» (copertina + 7 giorni + finale)
CSS_REEL = FONT + '''*{box-sizing:border-box}body{margin:0;font-family:B,sans-serif}
.s{width:1080px;height:1920px;position:relative;overflow:hidden;display:flex;flex-direction:column;padding:150px 84px 290px}
.badge{background:#FFF4E6;border-radius:28px;padding:16px 20px;display:inline-flex}.badge .logo{width:110px;height:94px}
.wm{font-size:52px;font-weight:800;letter-spacing:-.03em;margin-left:22px;color:#FFF4E6}.wm span{color:#F6C343}
.brand{display:flex;align-items:center}
.day{font-size:64px;font-weight:800;letter-spacing:.02em;text-transform:uppercase;color:#F6C343;margin-top:auto}
.chip{display:inline-block;font-size:34px;font-weight:700;border-radius:999px;padding:14px 32px;background:#FFF4E6}
h1{font-size:118px;font-weight:800;line-height:.98;letter-spacing:-.035em;margin:34px 0 0;color:#FFF4E6}
.where{font-size:50px;font-weight:600;color:#FFF4E6;margin-top:46px;line-height:1.2;opacity:.92}
.when{display:inline-block;font-size:56px;font-weight:800;background:#F6C343;color:#2A1712;border-radius:22px;padding:16px 34px;margin-top:40px}
.foot{position:absolute;left:84px;right:84px;bottom:150px;display:flex;justify-content:space-between;align-items:center;font-size:36px;font-weight:700;color:#FFF4E6;opacity:.85}
'''


def rpage(body, bg):
    return f'<!doctype html><html lang="it"><head><meta charset="utf-8"><style>{CSS_REEL}</style></head><body><div class="s" style="background:{bg}">{body}</div></body></html>'


def photo(img, grad):
    return (f'<div style="position:absolute;inset:0;background:url(file://{SF}/{img}) center/cover"></div>'
            f'<div style="position:absolute;inset:0;background:{grad}"></div><div style="position:relative;display:flex;flex-direction:column;height:100%">')


def reel_pagine(g, territorio):
    url = URL.get(territorio, URL['trentino'])
    prov = g.get('provincia') or ('in Trentino' if territorio == 'trentino' else 'a Treviso')
    small = LOGO.replace('class="logo"', 'class="logo" style="width:72px;height:62px"')
    gr = 'linear-gradient(180deg,rgba(42,23,18,.55) 0%,rgba(42,23,18,.25) 30%,rgba(200,69,42,.85) 62%,#C8452A 100%)'
    pages = [rpage(photo(sfondo(g.get('sfondo')), gr) + f'''<div class="brand"><span class="badge">{LOGO}</span><span class="wm">cosadove<span>quando</span></span></div>
<div style="margin-top:auto"><div class="chip" style="color:#2A1712;background:#F6C343">{e(g.get("periodo"))}</div>
<h1 style="font-size:150px;margin-top:40px">La settimana<br><span style="color:#F6C343">{e(prov)}</span></h1>
<div class="where" style="font-size:52px;margin-top:44px">Un'idea per ogni giorno,<br><b style="color:#F6C343">da lunedì a domenica</b></div></div>
<div class="foot" style="bottom:-140px;left:0;right:0"><span>Scorri i giorni →</span><span>{url}</span></div></div>''', '#C8452A')]
    giorni = g.get('giorni', [])[:7]
    for i, d in enumerate(giorni):
        cat = d.get('cat') if d.get('cat') in COL else 'cultura'
        c = COL[cat][0]
        g2 = f'linear-gradient(180deg,rgba(0,0,0,.35) 0%,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 34%,{c}E6 58%,{c} 74%)'
        pages.append(rpage(photo(sfondo(d.get('sfondo')), g2) + f'''<div class="brand"><span class="badge" style="padding:10px 14px">{small}</span></div>
<div class="day">{e(d.get("giorno"))} {e(d.get("numero"))}</div>
<div class="chip" style="margin-top:28px;align-self:flex-start;color:{c}">{LAB[cat]}</div>
<h1>{e(d.get("titolo"))}</h1>
<div class="where">📍 {e(d.get("dove"))}</div>
<div><span class="when">{e(d.get("quando"))}</span></div>
<div class="foot" style="bottom:-140px;left:0;right:0"><span>{url}</span><span>{i+1}/{len(giorni)}</span></div></div>''', c))
    rows = ''.join(f'<div style="display:flex;align-items:center;gap:26px;background:{c};border-radius:24px;padding:24px 32px;margin-top:18px">'
                   f'<div style="font-size:30px;font-weight:700;color:#FFE1C7;text-transform:uppercase;letter-spacing:.06em;width:230px">{a}</div>'
                   f'<div style="font-size:46px;font-weight:800;color:#FFF4E6">{b}</div></div>'
                   for c, a, b in [('#C8452A', 'Giovedì', 'Guida del weekend'), ('#5B3A9E', 'Domenica', 'La settimana'), ('#1F4E8C', 'Ogni giorno', 'Stasera e Domani')])
    pages.append(rpage(f'''<div class="brand"><span class="badge">{LOGO}</span><span class="wm">cosadove<span>quando</span></span></div>
<h1 style="font-size:150px;margin-top:150px">Ci vediamo<br><span style="color:#F6C343">giovedì</span></h1>
<div class="where" style="font-weight:700;margin-top:30px">con la guida del weekend</div>
<div style="margin-top:90px">{rows}</div>
<div class="foot" style="opacity:1"><span style="color:#F6C343;font-size:44px;font-weight:800">Tutti gli eventi su {url}</span></div>''', '#2A1712'))
    return pages


# ---------------------------------------------------------------- rendering
def screenshot(pagine, altezza, uscite):
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': altezza})
        for i, (h, out) in enumerate(zip(pagine, uscite)):
            f = os.path.join(tmp, f'p{i}.html')
            open(f, 'w', encoding='utf-8').write(h)
            pg.goto('file://' + f)
            pg.wait_for_timeout(500)
            # se i testi sono lunghi e la pagina trabocca, rimpicciolisce l'elenco finché tutto entra
            pg.evaluate('''() => { const s = document.querySelector('.s'), l = document.querySelector('.list');
              if (!s || !l) return; let k = 1;
              for (let i = 0; i < 14 && s.scrollHeight > s.clientHeight + 1; i++) { k *= 0.95; l.style.zoom = k; } }''')
            pg.screenshot(path=out)
        b.close()


def video(pngs, out, seme=7):
    n = len(pngs)
    slot, tr = 2.2, 0.4
    dur = slot * (n - 1) + slot + tr
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, 'm.wav')
        subprocess.run([sys.executable, os.path.join(SOC, 'musica.py'), wav, f'{dur:.1f}', str(seme)], check=True)
        cmd = ['ffmpeg', '-y', '-loglevel', 'error']
        for p in pngs:
            cmd += ['-loop', '1', '-t', f'{slot+tr:.2f}', '-i', p]
        cmd += ['-i', wav]
        fc, prev = [], '0:v'
        for i in range(1, n):
            lab = f'v{i}'
            fc.append(f'[{prev}][{i}:v]xfade=transition=slideleft:duration={tr}:offset={slot*i:.2f}[{lab}]')
            prev = lab
        fc.append(f'[{prev}]format=yuv420p,fps=30[vout]')
        cmd += ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', f'{n}:a', '-c:v', 'libx264', '-preset', 'veryfast',
                '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out]
        subprocess.run(cmd, check=True)


def genera(voce, cartella):
    """voce: {id, territorio, formato ('post'|'storia'|'reel'), grafica:{...}} → elenco dei file creati"""
    os.makedirs(cartella, exist_ok=True)
    g, vid, fmt = voce['grafica'], voce['id'], voce['formato']
    if fmt == 'reel':
        pagine = reel_pagine(g, voce.get('territorio'))
        with tempfile.TemporaryDirectory() as tmp:
            pngs = [os.path.join(tmp, f'{i:02d}.png') for i in range(len(pagine))]
            screenshot(pagine, 1920, pngs)
            out = os.path.join(cartella, f'{vid}.mp4')
            video(pngs, out, seme=sum(map(ord, vid)) % 97)
            copertina = os.path.join(cartella, f'{vid}-copertina.jpg')
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', pngs[0], '-q:v', '3', copertina], check=True)
        return [out, copertina]
    storia = fmt == 'storia'
    out = os.path.join(cartella, f'{vid}.png')
    screenshot([html_post(g, storia)], 1920 if storia else 1350, [out])
    jpg = out[:-4] + '.jpg'  # Instagram accetta solo JPEG per le foto
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-q:v', '2', jpg], check=True)
    return [out, jpg]


if __name__ == '__main__':
    voce = json.load(open(sys.argv[1], encoding='utf-8'))
    print(genera(voce, sys.argv[2] if len(sys.argv) > 2 else os.path.join(R, 'media')))
