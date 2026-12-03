#!/usr/bin/env python3
"""Imágenes para compartir (og) de las páginas de nicho nuevas, con el mismo diseño que og-z2-talleres.jpg.

Uso: python3 scripts/rebrand-v2/og_nichos.py <raíz_del_sitio> [slug ...]
Escribe la fuente en <raíz>/scripts/rebrand-v2/og/<slug>.html y el render (1200x630, JPEG) en
<raíz>/assets/images/og-z2-<slug>.jpg. Necesita Playwright (python) con Chromium y Pillow."""
import html
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PEDIDOS = sys.argv[2:]
sys.argv = sys.argv[:2] if len(sys.argv) > 1 else sys.argv + ['.']
RAIZ = os.path.abspath(sys.argv[1])
sys.path.insert(0, AQUI)
import build as B  # noqa: E402  (no escribe nada al importarse)

E = lambda s: html.escape(str(s), quote=True)
OG = {
    'compraventas': {'label': 'Para compraventas de coches y motos', 'h': ('Cada WhatsApp contestado', 'con tu stock, también de noche'),
                     'chat': [('in', '¿Sigue disponible el Golf blanco de 2019?'), ('out', 'Sí: 68.000 km y 16.900 €. ¿Quieres verlo mañana por la tarde?'), ('in', 'Sí, a las 17:00')]},
    'academias': {'label': 'Para academias de oposiciones e idiomas', 'h': ('Precios, horarios y', 'prueba de nivel por WhatsApp'),
                  'chat': [('in', '¿Cuánto cuesta el inglés para sacarme el B2?'), ('out', 'Te paso la cuota y la matrícula. ¿Hacemos antes la prueba de nivel? Es gratis.'), ('in', 'Vale, el martes a las 18:00')]},
}


def fuente(slug):
    d = OG[slug]
    burbujas = ''.join(f'<div class="b {"me" if k == "in" else "them"}">{E(t)}</div>' for k, t in d['chat'])
    return f'''<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&display=swap">
<style>
*{{box-sizing:border-box;margin:0}}
html,body{{width:1200px;height:630px;overflow:hidden}}
body{{font-family:Manrope,sans-serif;color:#F3F6FB;background:radial-gradient(700px 520px at 100% 0%,rgba(37,99,235,.32),transparent 70%),#070B13;position:relative}}
.brand{{position:absolute;left:72px;top:64px;display:flex;align-items:center;gap:14px;font-weight:800;font-size:30px;letter-spacing:-.02em}}
.brand svg{{width:48px;height:48px}}
.txt{{position:absolute;left:72px;top:170px;width:600px}}
.label{{font-size:17px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:#7AA2FF}}
h1{{margin-top:22px;font-size:58px;line-height:1.06;letter-spacing:-.035em;font-weight:700}}
h1 span{{color:#7AA2FF}}
.foot{{position:absolute;left:72px;bottom:56px;font-size:20px;color:#B4BED0;font-weight:500}}
.phone{{position:absolute;right:72px;top:96px;width:430px;height:438px;border-radius:34px;background:#000;padding:12px;box-shadow:0 30px 80px rgba(0,0,0,.55)}}
.scr{{width:100%;height:100%;border-radius:24px;background:#0B141A;display:flex;flex-direction:column;justify-content:center;gap:14px;padding:22px 26px}}
.b{{max-width:84%;padding:14px 18px;border-radius:16px;font-size:20px;line-height:1.38;color:#E9EDEF;font-weight:500}}
.me{{align-self:flex-end;background:#005C4B}}
.them{{align-self:flex-start;background:#202C33}}
</style></head><body>
<div class="brand">{B.MARK}<span>Zenia</span></div>
<div class="txt"><div class="label">{E(d['label'])}</div><h1>{E(d['h'][0])} <span>{E(d['h'][1])}</span></h1></div>
<div class="phone"><div class="scr">{burbujas}</div></div>
<div class="foot">zeniapartners.com · Tu demo con tu negocio en 48 h</div>
</body></html>'''


def render(slugs):
    from io import BytesIO
    from PIL import Image
    from playwright.sync_api import sync_playwright
    os.makedirs(os.path.join(AQUI, 'og'), exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=1)
        for slug in slugs:
            src = os.path.join(AQUI, 'og', f'{slug}.html')
            open(src, 'w', encoding='utf-8').write(fuente(slug))
            pg.goto('file://' + src)
            pg.wait_for_load_state('networkidle')
            pg.evaluate('document.fonts.ready')
            png = pg.screenshot(type='png')
            out = os.path.join(RAIZ, 'assets/images', f'og-z2-{slug}.jpg')
            Image.open(BytesIO(png)).convert('RGB').save(out, 'JPEG', quality=88, optimize=True, progressive=True)
            print(out.replace(RAIZ, ''))
        b.close()


if __name__ == '__main__':
    pedidos = [a for a in PEDIDOS if a in OG] or list(OG)
    render(pedidos)
