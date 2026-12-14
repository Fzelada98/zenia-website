#!/usr/bin/env python3
"""Páginas de caso en español con el diseño v3 de la portada (6-dic-2026).

    python3 scripts/rebrand-v3/casos_v3.py .            # escribe es/casos.html y es/caso-*.html
    python3 scripts/rebrand-v3/casos_v3.py . --preview  # escribe v3/es/... con noindex (NO subir v3/)

El CONTENIDO no se toca aquí:
  - Croian & Hein, Cicero, Global Watch Buyers y Throwin' Salt: textos y cifras de scripts/build_cases.py (CASES).
  - Migrafácil: los textos de caso_migrafacil() de scripts/rebrand-v2/build.py, copiados tal cual.
  - Despacho boutique (página hecha a mano): se lee de es/caso-despacho-boutique.html.
  - Índice: las tarjetas se leen de es/casos.html (incluye la de Migrafácil, que build_cases.py no tiene).
La cabecera de cada página (título, descripción, canonical, hreflang, og, datos estructurados, GA) se conserva
de la página publicada: el robot SEO la ha ido afinando y no hay que pisarla.
Estilos: /assets/z3/z3.css (portada) + /assets/z3/casos.css (este archivo los copia).
"""
import html
import importlib.util
import os
import re
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))


def _carga(nombre, ruta):
    s = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


z3 = _carga('z3build', os.path.join(AQUI, 'build.py'))          # nav, pie, ARR, iconos (no escribe nada al importarse)
bc = _carga('build_cases', os.path.join(AQUI, '..', 'build_cases.py'))
v2 = z3.v2
RAIZ, PREVIEW, PRE = z3.RAIZ, z3.PREVIEW, z3.PRE
ARR, WA_ICO, PLAY, MARK_SOLO, V = z3.ARR, z3.WA_ICO, z3.PLAY, z3.MARK_SOLO, z3.V
DEMO = f'{PRE}/es/#demo'


def sin_raya(s):
    """Nada de rayas (em-dash) en la web: se cambian por una coma."""
    return re.sub(r'\s*(?:&mdash;|—)\s*', ', ', s)


# ---------------------------------------------------------------- piezas comunes
def cabecera(ruta_publicada):
    """La <head> de la página publicada, sin sus estilos viejos, con los de v3."""
    s = open(os.path.join(RAIZ, ruta_publicada.lstrip('/')), encoding='utf-8').read()
    h = s[:s.index('</head>')]
    h = re.sub(r'<style.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<link[^>]+(?:fonts\.googleapis|fonts\.gstatic|rel="stylesheet")[^>]*>', '', h)
    h = re.sub(r'<script>document\.documentElement\.classList[^<]*</script>', '', h)
    h = re.sub(r'<meta name="theme-color"[^>]*>', '', h)  # se pone abajo; así no se duplica al regenerar
    h = re.sub(r'<html[^>]*>', '<html lang="es" class="nojs">', h, count=1)
    if PREVIEW:
        h = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex, nofollow">', h)
    h = h.replace('href="../assets/', 'href="/assets/')
    h = re.sub(r'\n{2,}', '\n', h)
    return (h + '<meta name="theme-color" content="#06080E">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&display=swap" rel="stylesheet">\n'
            f'<link rel="stylesheet" href="/assets/z3/z3.css?v={V}">\n<link rel="stylesheet" href="/assets/z3/casos.css?v={V}">\n'
            '<script>document.documentElement.classList.replace("nojs","js")</script>\n</head>\n<body>\n')


def menu():
    n = z3.nav().replace('href="#', f'href="{PRE}/es/#')
    return n.replace(f'href="{PRE}/es/#casos"', 'href="/es/casos.html"')


def pie(wa_txt):
    p = z3.pie().replace('href="#', f'href="{PRE}/es/#')
    return p.replace(z3.E(z3.WA_INFO), z3.E(v2.wa(wa_txt)))


COLA = ('<script>document.addEventListener("click",function(e){var t=e.target,a=t.closest?t.closest(\'a[href*="wa.me"]\'):null;if(!a)return;'
        'try{navigator.sendBeacon("https://zenia-leads-vmox.onrender.com/lead",JSON.stringify({site:"zenia",path:location.pathname+location.search,ref:document.referrer||""}))}catch(r){}},true);</script>\n'
        f'<script src="/assets/z3/z3.js?v={V}" defer></script>\n'
        '<script src="/assets/qualify.js?v=4" defer></script>\n'
        '<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "eceeed460f6d465bba3b970417d5f6b0"}\'></script>\n'
        '</body>\n</html>\n')


def cifras(nums, cls=''):
    return f'<div class="ofi-stats cs-nums {cls}" data-r="2">' + ''.join(f'<div><b>{n}</b><span>{l}</span></div>' for n, l in nums) + '</div>'


def cierre(h2, p, wa_txt, otro=None):
    seg = (f'<a class="btn b-line" href="{otro[1]}" target="_blank" rel="noopener">{otro[0]}</a>' if otro else
           f'<a class="btn b-line" href="{z3.E(v2.wa(wa_txt))}" target="_blank" rel="noopener">{WA_ICO}Escríbenos por WhatsApp</a>')
    return f'''<section class="cs-cta" aria-labelledby="h-cta"><div class="w">
<p class="cs-cta-k" data-r>Tu negocio puede ser el próximo caso.</p>
<h2 id="h-cta" data-r="2">{h2}</h2>
<p class="cs-cta-p" data-r="3">{p}</p>
<div class="btns" data-r="4"><a class="btn b-white beam" href="{DEMO}">Pide tu demo en 48 h{ARR}</a>{seg}</div>
</div></section>
'''


def navegar(sig_url, sig_h, alt_txt=None, alt_url=None):
    alt = f'<a href="{alt_url}">{alt_txt}</a><span>·</span>' if alt_url else ''
    return f'''<section class="f-black cs-next-s"><div class="w">
<a class="cs-next" href="{sig_url}"><small>Siguiente caso</small><strong>{sig_h}</strong>{ARR}</a>
<p class="cs-alt">{alt}<a href="/es/casos.html">Todos los casos</a></p>
</div></section>
'''


# los mismos logos que la portada v3 (el de GWB de build_cases.py es un aro vacío sobre fondo oscuro)
LOGOS_V3 = {'Global Watch Buyers': '/assets/z3/gwb-sello.svg', "Throwin' Salt": '/assets/z3/ts-logo.png'}


def lockup(c):
    c = c | ({'logo': LOGOS_V3[html.unescape(c['client'])]} if html.unescape(c['client']) in LOGOS_V3 else {})
    nombre = f'<span>{c["client"]}</span>' if c.get('logo_name') else ''
    return (f'<div class="cs-lock" data-r><i class="cs-z" aria-hidden="true">{MARK_SOLO}</i><em aria-hidden="true">×</em>'
            f'<img src="{c["logo"]}" alt="{z3.E(html.unescape(c["client"]))}" height="44" loading="eager">{nombre}</div>')


# ---------------------------------------------------------------- visuales de cada caso
def navegador(src, dominio, alt, carga='lazy'):
    return (f'<figure class="cs-br"><div class="cs-bar"><i></i><i></i><i></i><span>{dominio}</span></div>'
            f'<img src="{src}" alt="{z3.E(alt)}" width="1400" height="875" loading="{carga}"></figure>')


def escenario(c, t):
    s = c['stage'] | t.get('stage_txt', {})
    if s['type'] == 'devices':
        return (f'<div class="cs-dev" data-r="2">{navegador(s["desk"], s["domain"], s["alt"], "eager")}'
                f'<figure class="cs-ph"><img src="{s["mob"]}" alt="{z3.E(s["alt_mob"])}" width="640" height="1385" loading="lazy"></figure></div>')
    if s['type'] == 'videos':
        figs = ''.join(f'<figure class="cs-reel"><video controls playsinline preload="metadata" poster="{v["poster"]}" width="720" height="1280"><source src="{v["src"]}" type="video/mp4"></video>'
                       f'<figcaption><b>{v["label"]}</b>{v["note"]}</figcaption></figure>' for v in s['videos'])
        return f'<div class="cs-reels" data-r="2">{figs}</div>'
    imgs = ''.join(f'<figure><img src="{i}" alt="{z3.E(a)}" width="1080" height="1350" loading="lazy"><figcaption>{a}</figcaption></figure>' for i, a in s['imgs'])
    return f'<div class="cs-posters" data-r="2">{imgs}</div>'


def visual(v):
    t = v['type']
    if t == 'shot':
        return f'<div class="cs-vis" data-r>{navegador(v["src"], v["domain"], v["alt"])}<p class="cs-cap">{v["cap"]}</p></div>'
    if t == 'pair':
        a, b = v['items']
        return f'<div class="cs-vis" data-r><div class="cs-pair">{navegador(*a)}{navegador(*b)}</div><p class="cs-cap">{v["cap"]}</p></div>'
    if t == 'crest':
        sw = ''.join(f'<span style="background:{c};color:{fg}">{n}</span>' for c, fg, n in v['palette'])
        return (f'<div class="cs-vis" data-r><div class="cs-crest"><img src="{v["crest"]}" alt="{z3.E(v["alt"])}" width="420" height="480" loading="lazy">'
                f'<img src="{v["mark"]}" alt="" width="131" height="200" loading="lazy"></div><div class="cs-pal">{sw}</div><p class="cs-cap">{v["cap"]}</p></div>')
    if t == 'flow':
        cel = ''.join(f'<li><em>{n}</em><b>{h}</b><span>{d}</span></li>' for n, h, d in v['steps'])
        return f'<div class="cs-vis" data-r><ol class="cs-flow">{cel}</ol><p class="cs-cap">{v["cap"]}</p></div>'
    return ''


# ---------------------------------------------------------------- ficha de build_cases.py
def ficha(c):
    t = c['es']
    kick = ''.join(f'<span>{k}</span>' for k in t['kicker'])
    facts = ''.join(f'<div><dt>{bc.UI["es"][k]}</dt><dd>{v}</dd></div>' for k, v in t['facts'])
    reglas = ('<ul class="cs-rules">' + ''.join(f'<li data-r>{r}</li>' for r in t['rules']) + '</ul>') if t.get('rules') else ''
    caps = []
    for ch in t['chapters']:
        caps.append(f'<li class="cs-ch" data-r><h3>{ch["h"]}</h3><p>{ch["p"]}</p></li>')
        if ch.get('v'):
            caps.append(f'<li class="cs-ch-v">{visual(ch["v"])}</li>')
    nums2 = (f'''<section class="f-blue sec cs-n2" aria-labelledby="h-n2"><div class="w"><h2 id="h-n2" data-r>{t["nums2_cap"]}</h2>{cifras(t["nums2"])}</div></section>
''' if t.get('nums2') else '')
    qs = ('<div class="cs-qs">' + ''.join(f'<span>{q}</span>' for q in t['queries']) + '</div>') if t.get('queries') else ''
    nx = bc.CASES[c['next']]
    return (cabecera(c['url']['es']) + menu() + f'''<main id="main">
<section class="f-black cs-hero"><div class="w">
<div class="cs-hg"><div class="cs-ht"><div class="cs-k" data-r><b>Caso real</b>{kick}</div>
{lockup(c)}
<h1 data-r="2">{t['h1']}</h1>
<p class="lead soft" data-r="3">{t['lede']}</p></div>
<div class="cs-hn"><p class="cs-cap-k" data-r="3">{t['nums_cap']}</p>
{cifras(t['nums'])}</div></div>
<dl class="cs-facts" data-r="3">{facts}</dl>
{escenario(c, t)}
</div></section>
<section class="f-bone sec" aria-labelledby="h-brief"><div class="w cs-2">
<div><p class="cs-lab">{t['brief_lab']}</p><h2 id="h-brief" data-r>{t['brief_h']}</h2></div>
<div class="cs-txt" data-r="2">{''.join(f'<p>{p}</p>' for p in t['brief'])}{reglas}</div>
</div></section>
<section class="f-navy sec" aria-labelledby="h-built"><div class="w">
<div class="cs-2"><div><p class="cs-lab">{t['built_lab']}</p><h2 id="h-built" data-r>{t['built_h']}</h2></div>
<div class="cs-txt soft" data-r="2"><p>{t['built_p']}</p></div></div>
<ol class="cs-chs">{''.join(caps)}</ol>
</div></section>
{nums2}<section class="f-black sec" aria-labelledby="h-sig"><div class="w cs-2">
<div><p class="cs-lab">{t['sig_lab']}</p><h2 id="h-sig" data-r>{t['sig_h']}</h2></div>
<div class="cs-txt soft" data-r="2">{''.join(f'<p>{p}</p>' for p in t['signals'])}{qs}
<p class="cs-lab cs-lab2">{bc.UI['es']['delivered']}</p><ul class="cs-dl">{''.join(f'<li>{d}</li>' for d in t['deliverables'])}</ul></div>
</div></section>
''' + cierre(t['cta_h'], t['cta_p'], t['cta_wa']) + navegar(nx['url']['es'], nx['es']['card_h'], t['alt_txt'] + ' ' + t['alt_link'], c['url']['en'])
            + '</main>\n' + pie(t['cta_wa']) + COLA)


# ---------------------------------------------------------------- Migrafácil (textos de caso_migrafacil() en rebrand-v2)
def migrafacil():
    return (cabecera('/es/caso-migrafacil.html') + menu() + f'''<main id="main">
<section class="f-black cs-hero"><div class="w cs-mf">
<div class="cs-mf-t"><div class="cs-k" data-r><b>Caso real</b><span>Migrafácil</span><span>Estudiar y trabajar en Europa</span></div>
<h1 data-r="2">Había medio millón de euros <span class="acc">en los comentarios.</span></h1>
<p class="lead soft" data-r="3">Migrafácil acompaña a quienes quieren estudiar y trabajar en Europa. En TikTok ya tenía lo más difícil de conseguir: atención. Faltaba un sistema que respondiera a todos, al instante.</p>
<div class="btns" data-r="4"><a class="btn b-white beam" href="{DEMO}">Pide tu demo en 48 h{ARR}</a><a class="btn b-line" href="/es/casos.html">Más casos</a></div></div>
<div class="cs-mf-v" data-r="2"><video playsinline preload="none" poster="/assets/video/caso-migrafacil-poster.jpg" aria-label="Vídeo del caso Migrafácil, 41 segundos"><source src="/assets/video/caso-migrafacil.mp4" type="video/mp4"></video>
<button class="ofi-son" type="button" aria-label="Reproducir el vídeo del caso Migrafácil" onclick="var v=this.parentNode.querySelector('video');v.controls=true;v.play();this.remove()">{PLAY}Ver el caso · 41 s</button></div>
</div></section>
<section class="f-bone sec" aria-labelledby="h-mf1"><div class="w cs-2">
<div><p class="cs-lab">El punto de partida</p><h2 id="h-mf1" data-r>Un solo vídeo, 586.000 vistas.</h2></div>
<div class="cs-txt" data-r="2"><p>La comunidad ya superaba las 38.000 personas y un vídeo se había disparado. El problema no era el alcance: era lo que venía después. Cientos de personas pidiendo información, y responder a mano a ese ritmo era imposible.</p></div>
</div><div class="w">{cifras([('586.000', 'vistas en un solo vídeo'), ('5.113', 'veces compartido'), ('4.338', 'veces guardado'), ('1.000', 'comentarios')], 'cs-claro')}</div></section>
<section class="f-blue sec" aria-labelledby="h-mf2"><div class="w">
<p class="cs-lab cs-lab-w">El hallazgo</p><h2 id="h-mf2" data-r>Leímos los 941 comentarios con IA.</h2>
<p class="lead" data-r="2">En seis vídeos encontramos 175 personas con intención real de contratar un servicio que cuesta 3.000 €. Haz la multiplicación.</p>
<div class="ofi-stats cs-solo" data-r="3"><div><b>525.000 €</b><span>en demanda potencial sin atender (175 × 3.000 €). No son ventas: es lo que había sobre la mesa.</span></div></div>
</div></section>
<section class="f-navy sec" aria-labelledby="h-mf3"><div class="w">
<div class="cs-2"><div><p class="cs-lab">Lo que construimos</p><h2 id="h-mf3" data-r>El sistema que no duerme.</h2></div><div></div></div>
<ul class="pts cs-pts" data-r="2"><li><b>Un agente de IA que responde en menos de 1 minuto,</b><span>las 24 horas, con la información real del servicio.</span></li>
<li><b>Califica cada caso</b><span>(país, objetivo, plazos y presupuesto) y agenda la llamada con la asesora.</span></li>
<li><b>Un CRM a medida</b><span>que muestra de dónde llegó cada persona, qué tan lista está para contratar y cuál es el siguiente paso.</span></li>
<li><b>74 guías publicadas</b><span>para que Google y los asistentes de IA lo recomienden.</span></li></ul>
</div></section>
<section class="f-black sec" aria-labelledby="h-mf4"><div class="w">
<p class="cs-lab">Los primeros resultados</p><h2 id="h-mf4" data-r>De viral a medible.</h2>
{cifras([('+100.000', 'vistas en 5 días con los vídeos que editamos'), ('7 de 10', 'contactos llegan desde TikTok; antes no se medía ninguno'), ('&lt; 1 min', 'de respuesta, a cualquier hora'), ('ChatGPT', 'ya lo recomienda: varios contactos llegaron por ahí')])}
<p class="nota">Diego y los comentarios que aparecen en el vídeo son ejemplos ilustrativos. Las cifras son reales, de noviembre de 2026.</p>
</div></section>
''' + cierre('Tu audiencia ya existe. Falta el sistema.', 'Te enseñamos la demo con la información de tu negocio en 48 h. Sin compromiso.', 'Hola, vengo del caso Migrafácil de Zenia')
            + navegar('/es/caso-global-watch-buyers.html', bc.CASES['gwb']['es']['card_h'])
            + '</main>\n' + pie('Hola, vengo del caso Migrafácil de Zenia') + COLA)


# ---------------------------------------------------------------- despacho boutique (se lee de la página publicada)
def _txt(s):
    return sin_raya(re.sub(r'\s+', ' ', s).strip())


def despacho():
    ruta = '/es/caso-despacho-boutique.html'
    s = open(os.path.join(RAIZ, ruta.lstrip('/')), encoding='utf-8').read()
    if 'cs-hero' in s:   # ya está en v3: se relee de la copia original guardada al primer paso
        s = open(os.path.join(AQUI, 'despacho-original.html'), encoding='utf-8').read()
    else:
        shutil.copy(os.path.join(RAIZ, ruta.lstrip('/')), os.path.join(AQUI, 'despacho-original.html'))
    hero = s[s.index('<section class="hero">'):]
    h1 = _txt(re.search(r'<h1>(.*?)</h1>', hero, re.S).group(1)).replace('text-gradient', 'acc')
    lead = _txt(re.search(r'<p class="lead">(.*?)</p>', hero, re.S).group(1))
    meta = re.findall(r'<span>(.*?)</span>', re.search(r'<div class="hero-meta">(.*?)</div>', hero, re.S).group(1))
    secs = re.findall(r'<section class="section">(.*?)</section>', s, re.S)
    bloques = []
    for sec in secs:
        lab = _txt(re.search(r'<span class="section-label">(.*?)</span>', sec, re.S).group(1))
        h2 = _txt(re.search(r'<h2>(.*?)</h2>', sec, re.S).group(1)).replace('text-gradient', 'acc')
        bloques.append((lab, h2, sec))
    # reto
    lab1, h1b, s1 = bloques[0]
    ps1 = [_txt(p) for p in re.findall(r'<p>(.*?)</p>', s1, re.S)]
    li1 = [_txt(l) for l in re.findall(r'<li>(.*?)</li>', s1, re.S)]
    # solución
    lab2, h2b, s2 = bloques[1]
    ps2 = [_txt(p) for p in re.findall(r'<p>(.*?)</p>', s2, re.S)]
    li2 = [_txt(l) for l in re.findall(r'<li>(.*?)</li>', s2, re.S)]
    # resultados
    lab3, h3b, s3 = bloques[2]
    stats = [(_txt(a), _txt(b)) for a, b in re.findall(r'<div class="stat-value[^"]*">(.*?)</div>\s*<div class="stat-label">(.*?)</div>', s3, re.S)]
    antes = [_txt(l) for l in re.findall(r'<li>(.*?)</li>', re.search(r'comp-card before">(.*?)</ul>', s3, re.S).group(1), re.S)]
    desp = [_txt(l) for l in re.findall(r'<li>(.*?)</li>', re.search(r'comp-card after">(.*?)</ul>', s3, re.S).group(1), re.S)]
    bd_h = _txt(re.search(r'<div class="breakdown">\s*<h3>(.*?)</h3>', s3, re.S).group(1))
    filas = [(_txt(a), _txt(b), 'total' in cl) for cl, a, b in re.findall(r'<div class="breakdown-row([^"]*)">\s*<span class="label">(.*?)</span>\s*<span class="value">(.*?)</span>', s3, re.S)]
    fin = _txt(re.findall(r'<p>(.*?)</p>', s3[s3.index('class="breakdown"'):], re.S)[-1])
    cta = s[s.index('<section class="cta-section">'):]
    cta_h = _txt(re.search(r'<h2>(.*?)</h2>', cta, re.S).group(1)).replace('<span class="text-gradient">', '').replace('</span>', '')
    cta_p = _txt(re.search(r'<p>(.*?)</p>', cta, re.S).group(1))
    sol = ''.join('<li>' + re.sub(r'^<strong>(.*?)</strong>\s*', r'<b>\1</b><span>', l) + '</span></li>' for l in li2)
    lista = lambda xs: ''.join(f'<li data-r>{x}</li>' for x in xs)
    return (cabecera(ruta) + menu() + f'''<main id="main">
<section class="f-black cs-hero"><div class="w">
<div class="cs-k" data-r><b>Caso real</b>{''.join(f'<span>{m}</span>' for m in meta)}</div>
<h1 data-r="2">{h1}</h1>
<p class="lead soft" data-r="3">{lead}</p>
{cifras(stats)}
</div></section>
<section class="f-bone sec" aria-labelledby="h-d1"><div class="w cs-2">
<div><p class="cs-lab">{lab1}</p><h2 id="h-d1" data-r>{h1b}</h2></div>
<div class="cs-txt" data-r="2"><p>{ps1[0]}</p><ul class="cs-rules">{lista(li1)}</ul>{''.join(f'<p>{p}</p>' for p in ps1[1:])}</div>
</div></section>
<section class="f-navy sec" aria-labelledby="h-d2"><div class="w">
<div class="cs-2"><div><p class="cs-lab">{lab2}</p><h2 id="h-d2" data-r>{h2b}</h2></div><div class="cs-txt soft" data-r="2"><p>{ps2[0]}</p></div></div>
<ul class="pts cs-pts" data-r="2">{sol}</ul>
{''.join(f'<p class="lead soft">{p}</p>' for p in ps2[1:])}
</div></section>
<section class="f-black sec" aria-labelledby="h-d3"><div class="w">
<p class="cs-lab">{lab3}</p><h2 id="h-d3" data-r>{h3b}</h2>
<div class="cs-vs" data-r="2"><div class="cs-antes"><h3>Antes de ZENIA</h3><ul>{''.join(f'<li>{x}</li>' for x in antes)}</ul></div>
<div class="cs-despues"><h3>Después de ZENIA</h3><ul>{''.join(f'<li>{x}</li>' for x in desp)}</ul></div></div>
<div class="cs-bd" data-r><h3>{bd_h}</h3>{''.join(f'<div class="{"tot" if tot else ""}"><span>{a}</span><b>{b}</b></div>' for a, b, tot in filas)}</div>
<p class="lead soft">{fin}</p>
</div></section>
''' + cierre(cta_h, cta_p, 'Hola, vengo del caso del despacho boutique de Zenia', ('Agenda una llamada', v2.CALENDLY))
            + navegar('/es/caso-migrafacil.html', 'Migrafácil: había medio millón de euros en los comentarios', 'Ver este caso en inglés', '/cases/boutique-law-firm-latam.html')
            + '</main>\n' + pie('Hola, vengo del caso del despacho boutique de Zenia') + COLA)


# ---------------------------------------------------------------- índice
def indice():
    s = open(os.path.join(RAIZ, 'es/casos.html'), encoding='utf-8').read()
    if 'cs-hero' in s:
        s = open(os.path.join(AQUI, 'casos-original.html'), encoding='utf-8').read()
    else:
        shutil.copy(os.path.join(RAIZ, 'es/casos.html'), os.path.join(AQUI, 'casos-original.html'))
    b = s[s.index('<div class="cards">'):]
    tarjetas = re.findall(r'<a href="([^"]+)"[^>]*><div class="card-img"><img src="([^"]+)" alt="([^"]*)"[^>]*></div><div class="meta">(.*?)</div><h3>(.*?)</h3><p>(.*?)</p>', b, re.S)
    viejos = re.findall(r'<a href="([^"]+)"><small>(.*?)</small><strong>(.*?)</strong>', b[b.index('<div class="list">'):] if '<div class="list">' in b else '', re.S)
    h = bc.HUB['es']
    cards = ''.join(f'''<li class="{"cs-big" if i < 2 else ""}" data-r="{i % 2 + 1}"><a href="{u}"><div class="cs-ci"><img src="{img}"{' style="object-position:left center"' if "migrafacil" in img else ""} alt="{alt}" loading="{"eager" if i < 2 else "lazy"}"></div>
<p class="cs-meta">{meta}</p><h3>{h3}</h3><p>{p}</p><span class="cs-go">Leer el caso{ARR}</span></a></li>''' for i, (u, img, alt, meta, h3, p) in enumerate(tarjetas))
    rows = ''.join(f'<a href="{u}"><small>{m}</small><strong>{t}</strong>{ARR}</a>' for u, m, t in viejos)
    return (cabecera('/es/casos.html') + menu() + f'''<main id="main">
<section class="f-black cs-hero"><div class="w">
<div class="cs-k" data-r><b>{h["kick"]}</b></div>
<h1 data-r="2">{h["h1"]}</h1>
<p class="lead soft" data-r="3">{h["lede"]}</p>
<ul class="cs-cards">{cards}</ul>
<p class="cs-lab cs-lab2">{h["more"]}</p><div class="cs-list">{rows}</div>
</div></section>
''' + cierre('Tu empresa puede ser el próximo caso.', 'Te enseñamos tu demo, con la información de tu negocio, en 48 horas. Sin compromiso.', 'Hola, he visto vuestros casos y quiero hablar')
            + '</main>\n' + pie('Hola, he visto vuestros casos') + COLA)


# 6-dic-2026 (su «ok, deploya todo»):
#  - Google Analytics como en la portada: sin cookies ni datos hasta que el visitante acepte (consentimiento denegado por defecto).
#  - Ningún agente se presenta como persona («No se hace pasar por una persona» en la portada): fuera «humanizado» y el
#    «equipo digital de tres personas»; el hecho (24/7 en tres turnos) se queda.
CONSENT = ("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
           "gtag('consent','default',{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});</script>\n")
HONESTO = [('agente IA humanizado que responde', 'agente de IA que responde'), ('agente IA humanizado que califica', 'agente de IA que califica'),
           ('agente IA humanizado', 'agente de IA con trato cercano'), ('Un agente IA humanizado', 'Un agente de IA con trato cercano'),
           ('el chat lo atiende un equipo digital de tres personas con turnos de ma&ntilde;ana, tarde y madrugada',
            'el agente cubre tres turnos: ma&ntilde;ana, tarde y madrugada'),
           ('el chat lo atiende un equipo digital de tres personas con turnos de mañana, tarde y madrugada',
            'el agente cubre tres turnos: mañana, tarde y madrugada')]


def pulir(txt):
    if "gtag('consent'" not in txt and 'googletagmanager.com/gtag/js' in txt:
        i = txt.index('<script async src="https://www.googletagmanager.com/gtag/js')
        txt = txt[:i] + CONSENT + txt[i:]
    for a, b in HONESTO:
        txt = txt.replace(a, b)
    return txt


if __name__ == '__main__':
    dst = os.path.join(RAIZ, 'assets/z3')
    os.makedirs(dst, exist_ok=True)
    shutil.copy(os.path.join(AQUI, 'casos.css'), os.path.join(dst, 'casos.css'))
    base = os.path.join(RAIZ, 'v3') if PREVIEW else RAIZ
    paginas = {c['url']['es']: (lambda c=c: ficha(c)) for c in bc.CASES.values()}
    paginas['/es/caso-migrafacil.html'] = migrafacil
    paginas['/es/caso-despacho-boutique.html'] = despacho
    paginas['/es/casos.html'] = indice
    for ruta, fn in paginas.items():
        txt = pulir(fn())
        assert '—' not in re.sub(r'<script.*?</script>|<head>.*?</head>', '', txt, flags=re.S), ruta
        v2.escribir(os.path.join(base, ruta.lstrip('/')), txt)
