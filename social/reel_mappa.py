"""
Reel «L'evento della settimana» con la mappa (deciso il 21/12/2026).

Un solo evento raccontato con una mappa animata: si parte dal territorio con i punti di tutti gli eventi
della settimana, uno si accende, la mappa scende fino al comune e il punto si apre sulla scheda dell'evento.
Mappe in social/mappe/<territorio>.json (confini ISTAT, CC-BY 4.0, preparati con mappe_build.py).

grafica = {
  "tipo": "evento_mappa", "comune": "Canazei", "cat": "concerti", "titolo": "...", "descrizione": "...",
  "giorno": "mercoledì 30 dicembre", "ora": "ore 21", "luogo": "Cinema Teatro Marmolada", "prezzo": "15 €",
  "punti": ["Trento", "Rovereto", ...]   # comuni degli altri eventi della settimana (facoltativo)
}
"""
import json, os, subprocess, sys, tempfile, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render  # noqa: E402

DUR, FPS = 14.0, 30
NOME = {'trentino': 'in Trentino', 'treviso': 'a Treviso', 'venezia': 'a Venezia'}


def norm(s):
    s = unicodedata.normalize('NFD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    return ''.join(ch for ch in s if ch.isalnum())


def trova(mappa, nome):
    n = norm(nome)
    for c in mappa['comuni']:
        if norm(c['n']) == n:
            return c
    for c in mappa['comuni']:
        if n and (n in norm(c['n']) or norm(c['n']) in n):
            return c
    return None


def pagina(g, territorio):
    mappa = json.load(open(os.path.join(render.SOC, 'mappe', f'{territorio}.json'), encoding='utf-8'))
    target = trova(mappa, g.get('comune'))
    if not target:
        raise ValueError(f'comune non trovato nella mappa: {g.get("comune")}')
    punti = []
    for nome in g.get('punti', []):
        c = trova(mappa, nome)
        if c and c is not target and c['c'] not in punti:
            punti.append(c['c'])
    cat = g.get('cat') if g.get('cat') in render.COL else 'cultura'
    col, chiaro = render.COL[cat]
    url = render.URL.get(territorio, 'cosadovequando.it')
    e = render.e
    comuni = ''.join(f'<path d="{c["d"]}"/>' for c in mappa['comuni'] if c is not target)
    dati = {'W': mappa['w'], 'H': mappa['h'], 'b': target['b'], 'c': target['c'], 'punti': punti, 'DUR': DUR}
    return f'''<!doctype html><html lang="it"><head><meta charset="utf-8"><style>{render.FONT}
*{{box-sizing:border-box}}body{{margin:0;font-family:B,sans-serif}}
.s{{width:1080px;height:1920px;background:#12707A;position:relative;overflow:hidden}}
svg.m{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.top{{position:absolute;left:80px;right:80px;top:120px}}
.chip{{display:inline-block;font-size:34px;font-weight:700;color:#2A1712;background:#F6C343;border-radius:999px;padding:14px 32px}}
.h{{font-size:104px;font-weight:800;line-height:.96;letter-spacing:-.03em;color:#FFF4E6;margin-top:34px}}
.h span{{color:#F6C343}}
.nome{{position:absolute;left:80px;right:80px;bottom:300px}}
.nome .n{{font-size:150px;font-weight:800;line-height:.92;letter-spacing:-.04em;color:#FFF4E6}}
.nome .d{{font-size:54px;font-weight:700;color:#F6C343;margin-top:20px}}
.card{{position:absolute;left:64px;right:64px;top:820px;background:#FFF4E6;border-radius:44px;padding:56px 60px}}
.cat{{font-size:30px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:{col}}}
.card .t{{font-size:84px;font-weight:800;line-height:.98;letter-spacing:-.03em;color:#2A1712;margin-top:20px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.card .x{{font-size:40px;line-height:1.3;color:#5C4A44;margin-top:22px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.card .f{{margin-top:34px;padding-top:30px;border-top:3px solid #EBDCC8;font-size:44px;line-height:1.35;font-weight:700;color:#2A1712}}
.cta{{position:absolute;left:80px;right:80px;bottom:110px;display:flex;flex-direction:column;gap:18px}}
.cta .a{{font-size:72px;font-weight:800;line-height:1.02;color:#FFF4E6}}
.cta .u{{display:flex;align-items:center;gap:18px;font-size:36px;font-weight:700;color:#D3EEF0}}
.cta .u .logo{{width:64px;height:55px}}
.sfuma{{position:absolute;left:0;right:0;bottom:0;height:900px;background:linear-gradient(180deg,rgba(18,112,122,0) 0%,rgba(18,112,122,.92) 45%,#12707A 70%)}}
.fonte{{position:absolute;right:30px;bottom:24px;font-size:20px;color:#D3EEF0;opacity:.7}}
</style></head><body><div class="s">
<svg class="m" viewBox="0 0 1080 1920"><g id="cam">
<g id="com" fill="none" stroke="#D3EEF0" stroke-width="1.4" vector-effect="non-scaling-stroke">{comuni}</g>
<path id="tgt" d="{target["d"]}" fill="#F6C343" fill-opacity="0" stroke="#F6C343" stroke-width="3" vector-effect="non-scaling-stroke"/>
<path id="prov" d="{mappa["prov"]}" fill="#D3EEF0" fill-opacity="0.12" stroke="#FFF4E6" stroke-width="5" stroke-linejoin="round" vector-effect="non-scaling-stroke" pathLength="1000"/>
<g id="dots"></g><g id="glow"></g></g>
<g id="pin"><path d="M0 0 C-14 -20 -40 -38 -40 -66 A40 40 0 1 1 40 -66 C40 -38 14 -20 0 0 Z" fill="#F6C343"/><circle cx="0" cy="-66" r="15" fill="#12707A"/></g>
</svg>
<div class="sfuma" id="sfuma"></div>
<div class="top" id="top"><span class="chip">L'evento della settimana</span><div class="h">Questa settimana {e(NOME.get(territorio, ""))},<br>guardiamo <span>qui</span>.</div></div>
<div class="nome" id="nome"><div class="n">{e(target["n"])}</div><div class="d">{e(g.get("giorno"))}</div></div>
<div class="card" id="card"><div class="cat">{e(render.LAB[cat])}</div><div class="t">{e(g.get("titolo"))}</div>
<div class="x">{e(g.get("descrizione"))}</div>
<div class="f">{e(g.get("giorno", "").capitalize())} · {e(g.get("ora"))}<br>{e(g.get("luogo"))}{("<br>Ingresso " + e(g.get("prezzo"))) if g.get("prezzo") else ""}</div></div>
<div class="cta" id="cta"><div class="a">Mandalo a chi<br>viene con te →</div><div class="u">{render.LOGO}<span>Tutti gli eventi sulla mappa: {e(url)}</span></div></div>
<div class="fonte">Confini: ISTAT</div>
</div>
<script>
const D = {json.dumps(dati)};
const NS = 'http://www.w3.org/2000/svg';
const dots = D.punti.map(p => {{ const c = document.createElementNS(NS, 'circle'); c.setAttribute('cx', p[0]); c.setAttribute('cy', p[1]);
  c.setAttribute('fill', '#FFF4E6'); document.getElementById('dots').appendChild(c); return c; }});
const g1 = document.createElementNS(NS, 'circle'), g2 = document.createElementNS(NS, 'circle');
[g1, g2].forEach((c, i) => {{ c.setAttribute('cx', D.c[0]); c.setAttribute('cy', D.c[1]); c.setAttribute('fill', '#F6C343'); document.getElementById('glow').appendChild(c); }});
const cl = x => Math.max(0, Math.min(1, x)), seg = (t, a, b) => cl((t - a) / (b - a));
const io = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, out = x => 1 - Math.pow(1 - x, 3);
const back = x => {{ const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); }};
// riquadri della camera: tutto il territorio, poi il comune con un po' di contesto
const A0 = [60, 470, 960, 1180], A1 = [60, 300, 960, 760];
const full = [0, 0, D.W, D.H];
let [bx0, by0, bx1, by1] = D.b; let bw = Math.max(bx1 - bx0, 60) * 2.4, bh = Math.max(by1 - by0, 60) * 2.4;
const near = [D.c[0] - bw / 2, D.c[1] - bh / 2, bw, bh];
function fit(box, area) {{ const s = Math.min(area[2] / box[2], area[3] / box[3]);
  return [s, area[0] + (area[2] - box[2] * s) / 2 - box[0] * s, area[1] + (area[3] - box[3] * s) / 2 - box[1] * s]; }}
const F0 = fit(full, A0), F1 = fit(near, A1);
function setT(t) {{
  // zoom: si interpolano il riquadro inquadrato (centro lineare, scala esponenziale) e l'area dello schermo
  const z = io(seg(t, 3.0, 5.6));
  const sc = Math.pow(F1[0] / F0[0], z);
  const cx0 = full[0] + full[2] / 2, cy0 = full[1] + full[3] / 2, cx1 = near[0] + near[2] / 2, cy1 = near[1] + near[3] / 2;
  const ax = A0.map((v, i) => v + (A1[i] - v) * z);
  const s = F0[0] * sc, ccx = cx0 + (cx1 - cx0) * z, ccy = cy0 + (cy1 - cy0) * z;
  const tx = ax[0] + ax[2] / 2 - ccx * s, ty = ax[1] + ax[3] / 2 - ccy * s;
  document.getElementById('cam').setAttribute('transform', `translate(${{tx}} ${{ty}}) scale(${{s}})`);
  const draw = out(seg(t, 0.3, 2.2));
  const prov = document.getElementById('prov');
  prov.setAttribute('stroke-dasharray', '1000'); prov.setAttribute('stroke-dashoffset', String(1000 * (1 - draw)));
  prov.setAttribute('fill-opacity', String(0.12 * seg(t, 1.6, 2.4)));
  document.getElementById('com').setAttribute('stroke-opacity', String(0.28 * seg(t, 1.2, 2.6)));
  dots.forEach((c, i) => {{ const k = back(seg(t, 1.3 + i * 0.05, 1.7 + i * 0.05)); c.setAttribute('r', String(Math.max(0, 7 * k) / s));
    c.setAttribute('opacity', String(0.75 * (1 - 0.6 * seg(t, 4.0, 5.0)))); }});
  const on = seg(t, 2.3, 2.8), pul = (Math.sin((t - 2.3) * 5) + 1) / 2;
  g2.setAttribute('r', String((14 * back(on)) / s)); g1.setAttribute('r', String(((26 + 14 * pul) * on) / s));
  g1.setAttribute('opacity', String(0.3 * on * (1 - seg(t, 5.2, 5.8)))); g2.setAttribute('opacity', String(on * (1 - seg(t, 5.2, 5.8))));
  document.getElementById('tgt').setAttribute('fill-opacity', String(0.38 * seg(t, 4.4, 5.6)));
  document.getElementById('sfuma').style.opacity = String(seg(t, 4.3, 5.0));
  const top = document.getElementById('top'); top.style.opacity = String(seg(t, 0, .6) * (1 - seg(t, 2.9, 3.4)));
  top.style.transform = `translateY(${{40 * (1 - out(seg(t, 0, .7)))}}px)`;
  const nome = document.getElementById('nome'); nome.style.opacity = String(seg(t, 4.6, 5.2) * (1 - seg(t, 6.6, 7.0)));
  nome.style.transform = `translateY(${{80 * (1 - out(seg(t, 4.6, 5.4)))}}px)`;
  const px = tx + D.c[0] * s, py = ty + D.c[1] * s, drop = seg(t, 5.7, 6.4);
  document.getElementById('pin').setAttribute('transform', `translate(${{px}} ${{py - 260 * (1 - back(drop))}})`);
  document.getElementById('pin').setAttribute('opacity', String(drop > 0 ? 1 : 0));
  const card = document.getElementById('card'), ck = seg(t, 6.8, 7.6);
  card.style.opacity = String(ck); card.style.transform = `translateY(${{120 * (1 - back(ck))}}px) scale(${{0.9 + 0.1 * out(ck)}})`;
  const cta = document.getElementById('cta'), ak = seg(t, 9.6, 10.3);
  cta.style.opacity = String(ak); cta.style.transform = `translateY(${{50 * (1 - out(ak))}}px)`;
}}
setT(0);
</script></body></html>'''


def genera(voce, cartella):
    os.makedirs(cartella, exist_ok=True)
    vid = voce['id']
    territorio = voce['grafica'].get('territorio') or voce.get('territorio') or voce.get('pagina') or 'trentino'
    h = pagina(voce['grafica'], territorio)
    out = os.path.join(cartella, f'{vid}.mp4')
    copertina = os.path.join(cartella, f'{vid}-copertina.jpg')
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, 'r.html')
        open(f, 'w', encoding='utf-8').write(h)
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
            pg = b.new_page(viewport={'width': 1080, 'height': 1920})
            pg.goto('file://' + f)
            pg.wait_for_timeout(600)
            n = int(DUR * FPS)
            for i in range(n):
                pg.evaluate(f'setT({i / FPS})')
                pg.screenshot(path=os.path.join(tmp, f'f{i:04d}.jpg'), type='jpeg', quality=90)
            pg.evaluate('setT(8.5)')
            pg.screenshot(path=copertina, type='jpeg', quality=90)
            b.close()
        wav = os.path.join(tmp, 'm.wav')
        subprocess.run([sys.executable, os.path.join(render.SOC, 'musica_stili.py'), wav, f'{DUR:.1f}', str(sum(map(ord, vid)) % 97),
                        voce['grafica'].get('musica', 'marimba')], check=True)  # marimba: scelta di Maurizio il 21/12
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, 'f%04d.jpg'), '-i', wav,
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                        '-shortest', '-movflags', '+faststart', out], check=True)
    return [out, copertina]


if __name__ == '__main__':
    voce = json.load(open(sys.argv[1], encoding='utf-8'))
    print(genera(voce, sys.argv[2] if len(sys.argv) > 2 else os.path.join(render.R, 'media')))
