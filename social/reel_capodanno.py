"""
Reel di auguri di buon anno (2027), uguale per tutte le pagine.
Uso: python social/reel_capodanno.py <cartella_uscita>
"""
import os, subprocess, sys, tempfile, random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render  # noqa: E402

DUR, FPS = 12.0, 30


def pagina():
    rnd = random.Random(25)
    neve = [[rnd.uniform(0, 1080), rnd.uniform(-1920, 1920), rnd.uniform(3, 11), rnd.uniform(40, 120), rnd.uniform(0, 6.28)] for _ in range(140)]
    col = ['246,195,67', '255,244,230', '242,112,89', '120,200,255']
    fuochi = [[rnd.uniform(160, 920), rnd.uniform(180, 700), col[i % 4], rnd.uniform(0, 2.6)] for i in range(7)]
    import json
    return f'''<!doctype html><html lang="it"><head><meta charset="utf-8"><style>{render.FONT}
*{{box-sizing:border-box}}body{{margin:0;font-family:B,sans-serif}}
.s{{width:1080px;height:1920px;background:radial-gradient(ellipse at 50% 35%,#1F3A6E 0%,#132447 55%,#0A1430 100%);position:relative;overflow:hidden}}
canvas{{position:absolute;left:0;top:0}}
.logo-big{{position:absolute;left:50%;top:330px;width:240px;height:206px;margin-left:-120px}}
.logo-big svg{{width:100%;height:100%}}
.t1{{position:absolute;left:60px;right:60px;top:640px;text-align:center;color:#FFF4E6;font-weight:800;letter-spacing:-.04em;line-height:.9}}
.t1 .a{{font-size:96px;color:#F6C343;letter-spacing:.02em}}
.t1 .b{{font-size:230px;margin-top:10px}}
.t2{{position:absolute;left:60px;right:60px;top:1215px;text-align:center;color:#FFF4E6}}
.t2 .c{{font-size:78px;font-weight:800;letter-spacing:-.02em}}
.t2 .d{{font-size:46px;font-weight:700;color:#F6D58A;margin-top:34px;line-height:1.25}}
.t3{{position:absolute;left:80px;right:80px;bottom:150px;text-align:center}}
.t3 .e{{font-size:52px;font-weight:700;color:#FFF4E6;line-height:1.2}}
.t3 .u{{display:inline-flex;align-items:center;gap:18px;margin-top:40px;font-size:44px;font-weight:800;color:#2A1712;background:#F6C343;border-radius:999px;padding:18px 40px}}
.t3 .u svg{{width:58px;height:50px}}
</style></head><body><div class="s">
<canvas id="cv" width="1080" height="1920"></canvas>
<div class="logo-big" id="lg">{render.LOGO}</div>
<div class="t1" id="t1"><div class="a">Tanti auguri di</div><div class="b">Buon<br>2027</div></div>
<div class="t2" id="t2"><div class="c">Un anno pieno di eventi!</div><div class="d">dallo staff di<br>Cosa Dove Quando</div></div>
<div class="t3" id="t3"><div class="e">Grazie di averci seguito nel 2026.<br>Ci vediamo per i prossimi eventi!</div><div class="u">{render.LOGO}<span>cosadovequando.it</span></div></div>
</div>
<script>
const N = {json.dumps(neve)}, F = {json.dumps(fuochi)};
const cv = document.getElementById('cv'), x = cv.getContext('2d');
const cl = v => Math.max(0, Math.min(1, v)), seg = (t, a, b) => cl((t - a) / (b - a));
const out = v => 1 - Math.pow(1 - v, 3);
const back = v => {{ const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(v - 1, 3) + c1 * Math.pow(v - 1, 2); }};
function show(id, t, a, b, dy, fine) {{
  const el = document.getElementById(id), k = seg(t, a, b), f = fine ? 1 - seg(t, fine[0], fine[1]) : 1;
  el.style.opacity = String(k * f); el.style.transform = `translateY(${{dy * (1 - out(k))}}px)`;
}}
function setT(t) {{
  x.clearRect(0, 0, 1080, 1920);
  F.forEach(f => {{ const dt = ((t - f[3]) % 2.6 + 2.6) % 2.6; if (dt > 1.6) return;
    const r = 30 + 260 * out(dt / 1.6), a = 1 - dt / 1.6;
    for (let k = 0; k < 28; k++) {{ const an = k / 28 * 6.283;
      const px = f[0] + Math.cos(an) * r, py = f[1] + Math.sin(an) * r + 60 * dt * dt;
      x.fillStyle = `rgba(${{f[2]}},${{a}})`; x.beginPath(); x.arc(px, py, 6 * a + 1.5, 0, 6.283); x.fill(); }} }});
  x.fillStyle = 'rgba(246,220,150,0.85)';
  N.forEach(n => {{ let y = ((n[1] + n[3] * t + 1920) % 3840) - 1920; if (y < -20) return;
    const xx = n[0] + 28 * Math.sin(t * 0.8 + n[4]); x.globalAlpha = 0.35 + n[2] / 18;
    x.beginPath(); x.arc(xx, y, n[2] / 2, 0, 6.283); x.fill(); }});
  x.globalAlpha = 1;
  const lg = document.getElementById('lg'), lk = seg(t, 0.2, 1.0);
  lg.style.opacity = String(lk); lg.style.transform = `scale(${{0.6 + 0.4 * back(lk)}})`;
  show('t1', t, 0.9, 1.8, 70);
  show('t2', t, 3.4, 4.2, 50);
  show('t3', t, 6.6, 7.4, 50);
}}
setT(0);
</script></body></html>'''


def genera(cartella, vid='auguri-capodanno-2027'):
    os.makedirs(cartella, exist_ok=True)
    out = os.path.join(cartella, f'{vid}.mp4')
    copertina = os.path.join(cartella, f'{vid}-copertina.jpg')
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, 'r.html')
        open(f, 'w', encoding='utf-8').write(pagina())
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
            pg = b.new_page(viewport={'width': 1080, 'height': 1920})
            pg.goto('file://' + f)
            pg.wait_for_timeout(600)
            for i in range(int(DUR * FPS)):
                pg.evaluate(f'setT({i / FPS})')
                pg.screenshot(path=os.path.join(tmp, f'f{i:04d}.jpg'), type='jpeg', quality=90)
            pg.evaluate('setT(9)')
            pg.screenshot(path=copertina, type='jpeg', quality=90)
            b.close()
        wav = os.path.join(tmp, 'm.wav')
        subprocess.run([sys.executable, os.path.join(render.SOC, 'musica_stili.py'), wav, f'{DUR:.1f}', '25', 'marimba'], check=True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, 'f%04d.jpg'), '-i', wav,
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                        '-shortest', '-movflags', '+faststart', out], check=True)
    return [out, copertina]


if __name__ == '__main__':
    print(genera(sys.argv[1] if len(sys.argv) > 1 else os.path.join(render.R, 'media')))
