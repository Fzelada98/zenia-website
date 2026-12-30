#!/usr/bin/env python3
"""ZENIA v3 (dic-2026): portada en español rediseñada con «capítulos de color», primero para el móvil.

    python3 scripts/rebrand-v3/build.py .            # escribe es/index.html
    python3 scripts/rebrand-v3/build.py . --preview  # escribe v3/es/index.html con noindex (NO subir v3/)

Los datos (precios, puestos, casos, preguntas, guiones del WhatsApp y paneles del CRM) se importan de
scripts/rebrand-v2/build.py: se cambian allí y sirven a las dos. El WhatsApp que se toca, la cita que se
reproduce sola, las pestañas del CRM y el formulario siguen en /assets/z2/z2.js; lo nuevo, en /assets/z3/.
"""
import importlib.util
import json
import os
import re
import shutil
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('v2', os.path.join(AQUI, '..', 'rebrand-v2', 'build.py'))
v2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v2)

E, wa, WA_ICO, PLAY, V = v2.E, v2.wa, v2.WA_ICO, v2.PLAY, v2.V
RAIZ = v2.RAIZ
PREVIEW = v2.PREVIEW
PRE = '/v3' if PREVIEW else ''
NICHOS, NEGOCIOS, GUION, CRM_PASOS = v2.NICHOS, v2.NEGOCIOS, v2.GUION, v2.CRM_PASOS
PRECIOS, euros = v2.PRECIOS, v2.euros
MARK_SOLO = v2.MARK_SOLO
ARR = '<i class="arr" aria-hidden="true"><svg viewBox="0 0 16 16"><path d="M3 8h9M8.5 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></i>'
WA_INFO = wa('Hola, vengo de la web de Zenia y quiero más información')


def head(title=None, desc=None, canon='https://zeniapartners.com/es/', extra=None, og='og-z2-home.jpg'):
    h = v2.head(title or 'Oficina de IA: agentes para WhatsApp, agenda y CRM | Zenia',
                desc or 'Un ingeniero de Zenia se mete en tu negocio y monta tu oficina de agentes de IA: WhatsApp, agenda, seguimiento y un CRM a tu medida. Tu demo en 48 h.',
                canon, extra if extra is not None else v2.HREFLANG_HOME + f'\n<script type="application/ld+json">{org()}</script>', og=og)
    h = h.replace(f'<link rel="stylesheet" href="/assets/z2/z2.css?v={V}">', f'<link rel="stylesheet" href="/assets/z3/z3.css?v={V}">')
    h = h.replace('family=Manrope:wght@400;500;600;700;800', 'family=Manrope:wght@400;600;700;800')
    h = h.replace('<meta name="theme-color" content="#070B13">', '<meta name="theme-color" content="#06080E">')
    h = h.replace('<html lang="es">', '<html lang="es" class="nojs">')
    h = h.replace('</head>', '<link rel="preload" as="image" href="/assets/z3/zenia-logo-oscuro.png">\n<script>document.documentElement.classList.replace("nojs","js")</script>\n</head>')
    return h


def org():
    f = os.path.join(AQUI, '..', 'rebrand-v2', 'org-es.json')
    return json.dumps(json.load(open(f, encoding='utf-8')), ensure_ascii=False)


def nav(links=None):
    links = links or [('La oficina', '#oficina'), ('Tu ingeniero', '#como-trabajamos'), ('Casos', '#casos'), ('Precio', '#precio'), ('Preguntas', '#faq')]
    li = ''.join(f'<a href="{u}">{E(t)}</a>' for t, u in links)
    return f'''<header class="nav"><div class="w">
<a class="brand" href="{PRE}/es/" aria-label="Zenia, inicio"><img src="/assets/z3/zenia-logo-oscuro.png" alt="Zenia" width="480" height="130"></a>
<nav class="nav-links" aria-label="Principal">{li}</nav>
<a class="btn b-white" href="#demo">Pide tu demo</a>
<details class="menu"><summary aria-label="Abrir menú"><span></span></summary>
<div class="menu-panel">{li}<a href="{E(WA_INFO)}" target="_blank" rel="noopener">Escríbenos por WhatsApp</a></div></details>
</div></header>
'''


# ---------------------------------------------------------------- 1. cabecera
def hero():
    seg = '<div class="seg" role="group" aria-label="Prueba como cliente de">' + ''.join(
        f'<button type="button" data-k="{k}" aria-pressed="false">{E(NICHOS[k]["sector"])}</button>' for k in v2.PORTADA_NICHOS) + '</div>'
    primero = NEGOCIOS[v2.PORTADA_NICHOS[0]]
    return f'''<section class="hero f-black"><div class="w hero-grid">
<div>
<h1 class="h1w" aria-label="Montamos tu oficina de IA."><span aria-hidden="true"><span style="--i:0">Montamos</span></span> <span aria-hidden="true"><span style="--i:1">tu</span></span> <span aria-hidden="true"><span style="--i:2">oficina</span></span> <span aria-hidden="true"><span style="--i:3">de</span></span> <span aria-hidden="true"><span style="--i:4">IA.</span></span></h1>
<p class="sub" data-r="2">Con un ingeniero dentro de tu negocio.</p>
<p class="lead" data-r="3">Agentes de IA que contestan tu WhatsApp, cierran citas, hacen el seguimiento y recuerdan a cada cliente. Los monta un ingeniero de Zenia sobre lo tuyo, y se queda hasta que funcionan.</p>
<div class="btns" data-r="4"><a class="btn b-white beam" href="#demo">Pide tu demo en 48 h{ARR}</a><a class="btn b-line" href="{E(WA_INFO)}" target="_blank" rel="noopener">{WA_ICO}Escríbenos por WhatsApp</a></div>
<p class="check" data-r="4">Tu demo, con la información de tu negocio, en 48 horas. Sin compromiso.</p>
</div>
<div class="hero-phone" data-r="3">{seg}{v2.phone('live', primero['nombre'], primero['inicial'])}<p class="seg-note">Toca una pregunta como lo haría un cliente. Negocio de ejemplo.</p></div>
</div></section>
'''


# ---------------------------------------------------------------- 2. los nombres de los clientes
def nombres():
    t = [('Global Watch Buyers', '/assets/z3/gwb-sello.svg', 'Relojes de lujo · 33 países', '/es/caso-global-watch-buyers.html'),
         ('Throwin’ Salt Co.', '/assets/z3/ts-logo.png', 'Relojes de alta gama · EE. UU.', '/es/caso-throwin-salt-gaia.html'),
         ('Migrafácil', '/cases/img/migrafacil-mark.png', 'Estudiar y trabajar en Europa', '/es/caso-migrafacil.html'),
         ('Croian & Hein', '/cases/img/croian-mark.svg', 'Vinos raros · Suiza', '/es/caso-croian-hein.html'),
         ('Cicero', '/cases/img/cicero-mark.svg', 'Asuntos públicos con IA', '/es/caso-cicero.html'),
         ('28 Timepieces', '/assets/z3/28tp-logo.png', 'Relojes de lujo · Bolivia', '')]
    # sin ficha de caso todavía (u vacío) = recuadro sin enlace
    li = ''.join((f'<a class="cli" href="{u}">' if u else '<div class="cli">') + f'<img src="{src}" alt="" height="56" loading="lazy"><span><b>{E(n)}</b><em>{E(d)}</em></span>' + ('</a>' if u else '</div>') for n, src, d, u in t)
    return f'''<section class="clientes f-navy" aria-labelledby="h-cli"><div class="w">
<h2 id="h-cli" class="cli-h">Negocios que trabajan con Zenia</h2>
<div class="cli-row">{li}</div></div></section>
'''


# ---------------------------------------------------------------- 3. el problema
TD_PORTADA = '''<div class="td-h" data-r><h3>No te faltan clientes. Te faltan puestos.</h3><p>Lo que pasa hoy en casi cualquier negocio que vive del WhatsApp.</p></div>
<div class="td-t" data-r="2"><p>Un cliente escribe a las 23:47 y nadie contesta. Por la mañana ya ha comprado en otro sitio. El seguimiento se queda para luego, y luego no llega.</p>
<p>Lo que sabes de cada cliente vive en la cabeza de alguien o en un chat que nadie vuelve a leer. <strong>No es falta de ganas: son puestos que nadie cubre.</strong> Eso es lo que monta Zenia.</p></div>'''


def problema(k=None):
    if k:
        n, qs = NICHOS[k], [q['p'] for q in NEGOCIOS[k]['preguntas']][:3]
        td = (f'<div class="td-h" data-r><h3>{E(n["dolor_h2"])}.</h3></div><div class="td-t" data-r="2">'
              + ''.join(f'<p><strong>{E(a)}.</strong> {E(b)}</p>' for a, b in n['dolores']) + '</div>')
    else:
        qs = ['¿Tenéis hueco mañana para ver el Golf?', '¿Abrís el sábado por la mañana?', '¿Cuánto cuesta con financiación?']
        td = TD_PORTADA
    return problema_html(qs, td)


def problema_html(qs, td):
    q1, q2, q3 = (E(q) for q in qs)
    return f'''<section class="f-black" aria-labelledby="h-prob"><div class="tiles">
<div class="tile tile-a" data-r><video class="tv" muted loop autoplay playsinline preload="metadata" poster="/assets/z3/trabajo.webp" aria-hidden="true"><source src="/assets/z3/trabajo.mp4" type="video/mp4"></video><h2 id="h-prob">Más trabajo<br>que manos.</h2></div>
<div class="tile tile-b" data-r="2"><video class="tv" muted loop autoplay playsinline preload="metadata" poster="/assets/z3/durmiendo.webp" aria-hidden="true"><source src="/assets/z3/durmiendo.mp4" type="video/mp4"></video><b>23:47</b><span>Tú duermes. Tus clientes, no.</span></div>
<div class="tile tile-c lock" data-r="3" aria-label="Pantalla de bloqueo con tres mensajes de clientes sin contestar"><video class="tv" muted loop autoplay playsinline preload="metadata" poster="/assets/z3/ciudad-noche.webp" aria-hidden="true"><source src="/assets/z3/ciudad-noche.mp4" type="video/mp4"></video><p class="lock-t">Sin contestar</p>
<div class="noti"><i>{WA_ICO}</i><div><b>Laura G.</b><span>{q1}</span></div><time>23:47</time></div>
<div class="noti"><i>{WA_ICO}</i><div><b>Javier P.</b><span>{q2}</span></div><time>23:44</time></div>
<div class="noti"><i>{WA_ICO}</i><div><b>Marta R.</b><span>{q3}</span></div><time>23:41</time></div></div>
<div class="tile-d">{td}</div>
</div></section>
'''


# ---------------------------------------------------------------- 4. la oficina: pestañas + ficha
ICONOS_EST = '<svg viewBox="0 0 16 12"><path fill="currentColor" d="M0 9h2v3H0zM4 6h2v6H4zM8 3h2v9H8zM12 0h2v12h-2z"/></svg><svg viewBox="0 0 24 12"><rect x=".5" y=".5" width="20" height="11" rx="2.5" fill="none" stroke="currentColor"/><rect x="2" y="2" width="16" height="8" rx="1.5" fill="currentColor"/></svg>'


def puntos(xs):
    return '<ul class="pts">' + ''.join(f'<li><b>{E(a)}</b><span>{E(b)}</span></li>' for a, b in xs) + '</ul>'


# Bandeja de seguimiento de ejemplo, por sector: (quién, qué pasó, estado, clase) ×3 y el mensaje que sale para la primera.
SEG = {
    'compraventa': ([('Marta R.', 'Preguntó por el Golf de 2019 hace 3 días', 'Mensaje enviado', 'e-sale'), ('Javier P.', 'Pidió financiación y no envió los datos', 'Hoy, 17:00', 'e-hoy'), ('Lucía G.', 'Contestó: quiere verlo el sábado', 'Al comercial', 'e-ok')],
                    'Hola, Marta. ¿Pudiste mirar el Golf? Sigue disponible y esta semana tengo hueco para verlo el jueves por la tarde o el sábado por la mañana.'),
    'clinica': ([('Marta R.', 'Pidió precio del blanqueamiento hace 3 días', 'Mensaje enviado', 'e-sale'), ('Javier P.', 'Preguntó por la ortodoncia y no reservó', 'Hoy, 17:00', 'e-hoy'), ('Lucía G.', 'Contestó: quiere la primera visita', 'A recepción', 'e-ok')],
                'Hola, Marta. ¿Pudiste pensar lo del blanqueamiento? Esta semana tengo hueco para la primera visita el jueves por la tarde o el sábado por la mañana.'),
    'taller': ([('Marta R.', 'Pidió presupuesto de frenos hace 3 días', 'Mensaje enviado', 'e-sale'), ('Javier P.', 'Tiene pendiente la revisión de los 60.000 km', 'Hoy, 17:00', 'e-hoy'), ('Lucía G.', 'Contestó: trae el coche el lunes', 'Al jefe de taller', 'e-ok')],
               'Hola, Marta. ¿Pudiste mirar el presupuesto de los frenos? Esta semana tengo hueco el jueves a primera hora o el sábado por la mañana.'),
    'autoescuela': ([('Marta R.', 'Preguntó por el carné B hace 3 días', 'Mensaje enviado', 'e-sale'), ('Javier P.', 'Pidió precio del pack y no se matriculó', 'Hoy, 17:00', 'e-hoy'), ('Lucía G.', 'Contestó: quiere matricularse', 'A secretaría', 'e-ok')],
                    'Hola, Marta. ¿Pudiste mirar los packs del carné B? El lunes empieza un grupo de teórico y todavía quedan plazas.'),
    'academia': ([('Marta R.', 'Preguntó por el curso de inglés B2 hace 3 días', 'Mensaje enviado', 'e-sale'), ('Javier P.', 'Pidió horarios de tarde y no contestó', 'Hoy, 17:00', 'e-hoy'), ('Lucía G.', 'Contestó: quiere la prueba de nivel', 'A secretaría', 'e-ok')],
                 'Hola, Marta. ¿Pudiste pensar lo del curso de B2? La prueba de nivel es gratis y esta semana tengo hueco el jueves por la tarde.'),
}
LO = {'clinica': 'tus tratamientos'}


def oficina(k='compraventa'):
    g = GUION[k]
    filas, msg = SEG[k]
    pend = ''.join(f'<div class="pend-r"><i>{E(q[0])}</i><div><b>{E(q)}</b><small>{E(t)}</small></div><em class="{c}">{E(e)}</em></div>'
                   + (f'<div class="pend-msg">{E(msg)}<time>10:02</time></div>' if i == 0 else '') for i, (q, t, e, c) in enumerate(filas))
    lo = LO.get(k) or NICHOS[k].get('lo_tuyo') or 'tu información'
    pasos = ''.join(f'<li><div><b>{E(a)}</b><span>{E(b)}</span></div></li>' for a, b in g['pasos'])
    feed = ''.join(f'<li data-paso="{n}" hidden>{E(t)}</li>' for n, t in CRM_PASOS[k])
    carpetas = [
        ('resp', 'Respuestas', 'Contesta en segundos, de día y de noche.', f'''<div class="carp-txt"><h3>Contesta a las 2:47.</h3>
<p class="soft">Con {E(lo)}, tus precios y tus horarios. Si algo no lo sabe, no se lo inventa: se lo pasa a tu equipo con la conversación entera.</p>
{puntos([('Por WhatsApp', 'Con la API oficial de Meta para empresas.'), ('En su idioma', 'El agente de Global Watch Buyers atiende a vendedores de 33 países.'), ('Con tu tono', 'Lo repasamos contigo antes de activarlo.')])}</div>
<div class="carp-stage"><div class="vphone"><div class="vp-st" aria-hidden="true"><span>2:47</span><span>{ICONOS_EST}</span></div><video muted loop playsinline preload="none" data-auto poster="/cases/img/gwb-agente-poster.webp" aria-label="Recreación: el agente de Global Watch Buyers atiende por WhatsApp a las 2:47 de la madrugada"><source src="/cases/video/gwb-agente-247am.mp4" type="video/mp4"></video><div class="vp-hb" aria-hidden="true"></div></div>
<p class="vcap">Recreación del flujo que montamos para Global Watch Buyers: un vendedor escribe a las 2:47.</p></div>'''),
        ('agenda', 'Agenda', 'Ofrece huecos reales y cierra la cita.', f'''<div class="carp-txt"><h3>Cierra la cita por ti.</h3>
<p class="soft">Una conversación entera, de principio a fin: atiende, ofrece huecos reales, reserva, recuerda y sabe cuándo pasarle el chat a una persona.</p>
<ol class="steps">{pasos}</ol></div>
<div class="carp-stage">{v2.phone('auto', g['nombre'], g['nombre'][0])}
<div class="crm-feed" aria-live="polite"><p><b>En tu CRM</b><span class="crm-dot">en directo</span></p><ul>{feed}</ul></div>
<button class="replay" type="button">Volver a reproducir</button></div>'''),
        ('seg', 'Seguimiento', 'Vuelve a escribir al que no contestó.', f'''<div class="carp-txt"><h3>Recupera al que no contestó.</h3>
<p class="soft">El que preguntó{' por un coche' if k == 'compraventa' else ''} y no volvió. La que pidió precio y se quedó pensando. El agente les escribe a tiempo, con lo que preguntaron, antes de que se enfríen.</p>
{puntos([('Con contexto', 'Cada mensaje sale de lo que esa persona preguntó.'), ('Sin pesadez', 'Uno o dos avisos, y si no quiere, se acabó.'), ('Lo caliente, a tu equipo', 'Quien contesta con ganas de comprar pasa a una persona.')])}</div>
<div class="carp-stage"><div class="pend" aria-label="Bandeja de seguimiento con datos de ejemplo"><div class="pend-h">Seguimiento de hoy<span>3 pendientes</span></div>
{pend}</div>
<p class="vcap">Datos de ejemplo.</p></div>'''),
        ('mem', 'Memoria', 'Un CRM a tu medida que se rellena solo.', f'''<div class="carp-txt"><h3>Nada se escapa.</h3>
<p class="soft">Cada conversación, cita y aviso entra solo en un CRM hecho para tu negocio, y tu equipo puede entrar en cualquier chat con el historial delante.</p>
{puntos([('A tu medida', 'Matrícula, tratamiento o pack: tus campos y tus estados, no una plantilla.'), ('Todo conectado', 'WhatsApp, agenda y seguimiento escriben en el mismo sitio.'), ('Tuyo', 'Los datos son de tu negocio.')])}</div>
<div class="carp-stage carp-crm">{v2._app(k, 0)}<p class="vcap">Panel con datos de ejemplo.</p></div>'''),
    ]
    tabs = ''.join(f'<button type="button" role="tab" id="t-{k}" aria-controls="c-{k}" aria-selected="false"><b>{E(n)}</b><span>{E(d)}</span></button>'
                   for i, (k, n, d, _) in enumerate(carpetas, 1))
    cuerpos = ''.join(f'<div class="carp" id="c-{k}" role="tabpanel" aria-labelledby="t-{k}"><div class="carp-card{" ancha" if k == "mem" else ""}">{h}</div></div>' for k, n, d, h in carpetas)
    return f'''<section class="f-black ofi-sec" id="oficina" aria-labelledby="h-ofi"><div class="w">
<div class="carp-head"><h2 id="h-ofi" data-r>No es un chat: son puestos.</h2>
<p class="lead" data-r="2">Cada puesto es un agente de IA con un trabajo concreto. Empiezas por uno, el que más se te escapa, y la oficina crece contigo.</p></div>
<div class="carp-tabs" role="tablist" aria-label="Puestos de la oficina">{tabs}</div>
{cuerpos}
</div></section>
'''


# ---------------------------------------------------------------- 5. nuestra propia oficina
# Dibujo de cada puesto (trazo fino, se dibuja al entrar y cuando el puesto trabaja) y una línea de ejemplo para la memoria.
DIBUJOS = {
    'Respuestas': ('<rect x="6" y="6" width="66" height="24" rx="10"/><path d="M14 30l-4 8 12-8"/><rect x="46" y="30" width="68" height="22" rx="10"/><path d="M22 18h.01M32 18h.01M42 18h.01" stroke-width="5"/><path d="M58 41h44"/>',
                   'Contestado un mensaje de las 23:47 sobre precios.'),
    'Prospección': ('<path d="M10 48c18-4 26-30 48-26s34 18 52 6" stroke-dasharray="2 5"/><path d="M22 34c-6-7-9-11-9-16a9 9 0 0 1 18 0c0 5-3 9-9 16z"/><path d="M60 24c-6-7-9-11-9-16a9 9 0 0 1 18 0c0 5-3 9-9 16z"/><path d="M98 38c-6-7-9-11-9-16a9 9 0 0 1 18 0c0 5-3 9-9 16z"/>',
                    '18 talleres nuevos en Valencia, a la lista.'),
    'Correo': ('<rect x="30" y="4" width="62" height="38" rx="4"/><rect x="22" y="12" width="62" height="38" rx="4"/><rect x="14" y="20" width="62" height="38" rx="4"/><path d="M14 24l31 20 31-20"/>',
               'Correo enviado a un concesionario de Sevilla.'),
    'Vídeo': ('<rect x="14" y="4" width="92" height="40" rx="6"/><path d="M53 15v18l15-9z"/><path d="M14 54h92"/><path d="M14 54h38" stroke-width="4"/>',
              'Vídeo grabado para una clínica de Madrid.'),
    'Demos': ('<rect x="40" y="2" width="40" height="56" rx="8"/><path d="M54 7h12"/><rect x="45" y="16" width="22" height="9" rx="4"/><rect x="53" y="29" width="22" height="9" rx="4"/><rect x="45" y="42" width="16" height="9" rx="4"/>',
              'Demo lista con el stock real de un concesionario.'),
    'Contenido': ('<rect x="22" y="4" width="24" height="24" rx="4"/><rect x="50" y="4" width="24" height="24" rx="4"/><rect x="78" y="4" width="24" height="24" rx="4"/><rect x="22" y="32" width="24" height="24" rx="4"/><rect x="50" y="32" width="24" height="24" rx="4"/><path d="M85 38v12l10-6z"/><rect x="78" y="32" width="24" height="24" rx="4"/>',
                  'Reel programado para las 19:37.'),
    'SEO': ('<rect x="6" y="4" width="108" height="20" rx="10"/><circle cx="20" cy="14" r="5"/><path d="M24 18l4 4M36 14h46"/><path d="M6 36h70M6 46h96M6 56h54"/>',
            'Página revisada: tres títulos nuevos.'),
    'Informes': ('<rect x="20" y="2" width="80" height="56" rx="6"/><path d="M30 12h30"/><path d="M30 48l14-12 12 6 18-18 14 6"/><circle cx="88" cy="30" r="2.5"/>',
                 'Informe del lunes enviado a las 9:05.'),
    'Facturas': ('<path d="M34 2h52v56l-6-4-7 4-6-4-7 4-6-4-7 4-6-4-7 4z"/><path d="M44 14h32M44 24h32M44 34h18"/><path d="M66 44h10"/>',
                 'Facturas de noviembre preparadas.'),
    'Avisos': ('<path d="M42 44V28a18 18 0 0 1 36 0v16l6 6H36z"/><path d="M54 54a6 6 0 0 0 12 0"/><circle cx="78" cy="14" r="7"/><path d="M60 4v4"/>',
               'Contacto nuevo avisado al móvil.'),
    'Vigilancia': ('<path d="M4 32h26l6-16 10 30 8-22 6 8h16"/><circle cx="96" cy="30" r="16"/><path d="M88 30l6 6 11-12"/>',
                   'Comprobación diaria: todo funcionando.'),
}


def nuestra_oficina():
    cartas = ''.join(
        f'<li data-log="{E(DIBUJOS[a][1])}" style="--d:{i * 70}ms"><svg class="pz-svg" viewBox="0 0 120 60" aria-hidden="true">{DIBUJOS[a][0]}</svg>'
        f'<i class="pz-dot" aria-hidden="true"></i><b>{E(a)}</b><span>{E(b)}</span>{f"<em>{E(c)}</em>" if c else ""}</li>'
        for i, (a, b, c) in enumerate(v2.PUESTOS))
    inicio = list(v2.PUESTOS)[:4][::-1]
    feed = ''.join(f'<li><b>{E(a)}</b><span>{E(DIBUJOS[a][1])}</span><time></time></li>' for a, b, c in inicio)
    hub = (f'<li class="pz-hub"><div class="hub-h"><i class="hub-z" aria-hidden="true">{MARK_SOLO}</i><div><b>Memoria</b>'
           f'<span>El centro de la oficina. Cada puesto apunta aquí lo que hace, y todos leen de aquí.</span></div></div>'
           f'<ul class="hub-feed" aria-label="Ejemplos de lo que queda apuntado en la memoria">{feed}</ul>'
           f'<p class="hub-n">Ejemplos de lo que queda apuntado.</p></li>')
    tuyo = f'<li class="pz-tuyo"><b>Y el que tu negocio necesite.</b><span>Tu oficina se monta con los puestos que te hacen falta, empezando por uno.</span><a href="#demo">Pide tu demo{ARR}</a></li>'
    cartas = hub + cartas + tuyo
    return f'''<section class="f-navy sec" aria-labelledby="h-nuestra"><div class="w">
<div class="ofi2">
<div class="ofi2-t"><h2 id="h-nuestra" data-r>La nuestra ya funciona así.</h2>
<p class="lead" data-r="2">Zenia trabaja con su propia oficina de IA: once puestos y una memoria común en el centro. La montamos metiéndonos en el negocio hasta que funcionó. Así montamos la tuya.</p>
<div class="ofi-stats" data-r="3"><div><b>11</b><span>puestos trabajando a la vez</span></div><div><b>1.420</b><span>correos personalizados en 30 días</span></div><div><b>355</b><span>vídeos en una semana</span></div></div>
<p class="nota" data-r="3">Cifras de nuestra operación, del 3 de noviembre al 3 de diciembre de 2026.</p></div>
<div class="ofi-v" data-r="2"><video muted loop autoplay playsinline preload="metadata" poster="/assets/video/oficina-zenia-poster.jpg" aria-label="La oficina de Zenia en 3D: cada puesto de trabajo con su agente de IA"><source src="/assets/video/oficina-zenia-loop.mp4" type="video/mp4"></video>
<button class="ofi-son" type="button" data-full="/assets/video/oficina-zenia.mp4" onclick="var v=this.parentNode.querySelector('video');v.loop=false;v.muted=false;v.controls=true;v.src=this.dataset.full;v.play();this.remove()">{PLAY}Verla con sonido · 77 s</button></div>
</div>
<h3 class="pz-h" data-r>Once puestos. <span>Una sola memoria.</span></h3>
<ul class="pz" data-r="2">{cartas}</ul>
</div></section>
'''


# ---------------------------------------------------------------- 6. el ingeniero
def ingeniero(donde='tu negocio'):
    et = [('48 h', 'Tu demo', 'Nos dejas tu web y en 48 horas pruebas desde el móvil un agente con tu información.'),
          ('Semana 1', 'Lo monta contigo', 'Entiende cómo atiendes hoy y lo conecta a tu WhatsApp, tu agenda y tu CRM. Antes de activarlo, repasáis juntos lo que dice.'),
          ('Cada semana', 'Lo ajusta', 'Con lo que de verdad preguntan tus clientes: lo que falla se corrige y lo que falta se añade.'),
          ('Después', 'Suma puestos', 'Cuando el WhatsApp va solo: la agenda, el seguimiento comercial y la memoria de cada cliente.')]
    t = ''.join(f'<li data-r="{i}"><b class="et-k">{E(a)}</b><h3>{E(b)}</h3><p>{E(d)}</p></li>' for i, (a, b, d) in enumerate(et, 1))
    return f'''<section class="f-bone sec" id="como-trabajamos" aria-labelledby="h-ing"><div class="w">
<div class="ing-h"><h2 id="h-ing" data-r>Un ingeniero dentro de {E(donde)}.</h2>
<p class="lead" data-r="2">No te dejamos una herramienta y nos vamos. Tu ingeniero de Zenia trabaja como uno más de tu equipo: se mete en tu negocio, monta tu oficina sobre lo que ya tienes y se queda hasta que funciona.</p></div>
<ol class="etapas">{t}</ol>
<div class="cargo2" data-r><div class="cg-t"><h3>Se hace cargo de que funcione.</h3>
<p>Si algo falla, lo arregla él, no tú. Y es tu contacto directo: le escribes por WhatsApp y te contesta alguien que conoce tu negocio.</p></div>
<div class="cg-chat" role="img" aria-label="Ejemplo de conversación por WhatsApp con tu ingeniero de Zenia"><div class="cg-h"><i>{MARK_SOLO}</i><div><b>Tu ingeniero de Zenia</b><span>en línea</span></div></div>
<div class="cg-b"><p class="cg-o">Desde el lunes abrimos también los sábados por la mañana.<time>9:12</time></p>
<p class="cg-i">Hecho. El agente ya ofrece citas el sábado de 10:00 a 14:00. Te paso dos conversaciones de prueba para que lo veas.<time>9:20</time></p>
<p class="cg-o">Perfecto, gracias.<time>9:21</time></p></div></div>
</div>
<p class="nota cg-nota">Conversación de ejemplo.</p>
</div></section>
'''


# ---------------------------------------------------------------- 7. casos: índice con vista previa
CASOS = [
    ('ts', '2 M$', 'Throwin’ Salt', 'de inventario de relojes de lujo publicado en eBay desde un WhatsApp. 54 relojes en 4 semanas.', '/cases/img/ts-gaia-chat.webp', '/es/caso-throwin-salt-gaia.html', 'Gaia, el agente de Throwin’ Salt, en WhatsApp'),
    ('mf', '525.000 €', 'Migrafácil', 'de demanda sin atender: 175 personas con intención real, encontradas al leer 941 comentarios con IA. No son ventas.', '/assets/video/caso-migrafacil-poster.jpg', '/es/caso-migrafacil.html', 'El caso Migrafácil, en vídeo'),
    ('gwb', '33 países', 'Global Watch Buyers', 'desde los que escriben vendedores de relojes de lujo: 831 conversaciones y 2.900 páginas en 13 idiomas.', '/cases/img/gwb-agente-poster.webp', '/es/caso-global-watch-buyers.html', 'El agente de Global Watch Buyers atendiendo de madrugada'),
    ('ch', '1.000+', 'Croian & Hein', 'vinos raros catalogados, de 1815 a 2024, para el mercado suizo.', '/cases/img/croian-cellar.webp', '/es/caso-croian-hein.html', 'La bodega de Croian & Hein'),
    ('zen', '1.420', 'Nuestra oficina', 'correos personalizados en 30 días, y 355 vídeos en una semana.', '/assets/video/oficina-zenia-poster.jpg', '#oficina', 'La oficina de Zenia'),
]


def casos():
    filas = ''.join(f'''<li class="idx-row" data-k="{k}" data-cap="{E(cap)}" data-r><a href="{u}"><strong>{E(n)}</strong><b class="lbl">{E(q)} →</b><span>{E(d)}</span><img src="{img}" alt="{E(cap)}" loading="lazy" width="800" height="500"></a></li>'''
                    for k, n, q, d, img, u, cap in CASOS)
    frame = ''.join(f'<img src="{img}" alt="" data-k="{k}" loading="lazy">' for k, n, q, d, img, u, cap in CASOS)
    return f'''<section class="f-black sec" id="casos" aria-labelledby="h-casos"><div class="w">
<h2 id="h-casos" data-r>Lo que ya mueven.</h2>
<p class="lead soft" data-r="2">Cifras de los casos publicados en esta web, cada una en la página de su caso, y de nuestra propia oficina.</p>
<div class="idx" style="margin-top:clamp(36px,5vw,64px)"><ul class="idx-list">{filas}</ul>
<div class="idx-frame" aria-hidden="true">{frame}<p></p></div></div>
<p class="nota">Nuestra oficina: del 3 de noviembre al 3 de diciembre de 2026.</p>
</div></section>
'''


# ---------------------------------------------------------------- 8. sectores, como un párrafo
def sectores(menos=None):
    li = ''.join(f'<li><a href="{PRE}/es/{NICHOS[k]["slug"]}/">{E(NICHOS[k]["menu"])}</a></li>' for k in v2.ORDEN_TARJETAS if k != menos)
    if menos:
        li = f'<li><a href="{PRE}/es/">Todos los sectores</a></li>' + li
    return f'''<section class="f-blue sec" id="soluciones" aria-labelledby="h-sect"><div class="w">
<h2 id="h-sect" data-r>{'También para estos sectores.' if menos else 'Hecho para tu sector.'}</h2>
<p class="lead" data-r="2">Cada sector pregunta cosas distintas, y tu oficina llega sabiendo las del tuyo.</p>
<ul class="sect" data-r="3">{li}<li><a href="{E(wa('Hola, quiero ver si Zenia encaja en mi sector'))}" target="_blank" rel="noopener">¿Otro sector? Escríbenos</a></li></ul>
</div></section>
'''


# ---------------------------------------------------------------- 9. precio: dos campos
def precio():
    a, o = PRECIOS['agente'], PRECIOS['oficina']
    return f'''<section class="f-black" id="precio" aria-labelledby="h-precio">
<div class="w pr-h"><h2 id="h-precio" data-r>Lo que cuesta, a la vista.</h2>
<p class="lead" data-r="2">Montar agentes así suele costar miles de euros. Lo hacemos por menos porque los construimos sobre lo que ya tienes, en días y no en meses. Y antes de pagar nada, ves tu demo.</p></div>
<div class="pr">
<div class="plan plan-a" data-r><h3>Agente de WhatsApp</h3><p class="para-p">Para empezar por el puesto que más se te escapa.</p>
<p class="incl">Contesta en segundos con tu información, cierra la cita o la visita y lo deja todo en tu CRM. Para una sede; con dos o tres, {E(euros(a['alta_sedes']))} y {E(euros(a['mes_sedes']))} al mes.</p>
<div class="plan-px"><b>{a['mes']} €<small>/mes</small></b><span>+ {E(euros(a['alta']))} de puesta en marcha</span></div></div>
<div class="plan plan-b" data-r="2"><h3>Oficina de IA</h3><p class="para-p">Hasta cuatro puestos trabajando juntos sobre lo tuyo.</p>
<p class="incl">WhatsApp, agenda, seguimiento comercial y la memoria de cada cliente, conectados entre sí. Con tu ingeniero ajustándolos cada semana.</p>
<div class="plan-px"><b>{o['mes']} €<small>/mes</small></b><span>+ {E(euros(o['alta']))} de puesta en marcha</span></div></div>
</div>
<div class="w pr-n"><div><p>Precios sin IVA. El primer mes de cuota es gratis y el compromiso mínimo es de tres meses.</p>
<p>¿Más puestos, como inventario, contenido, informes o facturación? Oficina a medida, con propuesta cerrada después de la demo.</p></div>
<a class="btn b-white" href="#demo">Pide tu demo en 48 h{ARR}</a></div>
</section>
'''


# ---------------------------------------------------------------- 10. lo que controlas tú
def control():
    pts = [('Nada sale sin tu visto bueno', 'Repasamos contigo todo lo que va a decir: precios, horarios y normas. Sin tu ok, no habla con nadie.'),
           ('Lo que no sabe, no lo inventa', 'Lo pasa a una persona de tu equipo, con la conversación entera delante.'),
           ('No se hace pasar por una persona', 'Si alguien lo pregunta, dice que es el asistente del negocio y ofrece hablar con alguien del equipo.'),
           ('Tus datos son tuyos', 'Las conversaciones y las fichas son de tu negocio. Trabajamos con la API oficial de WhatsApp Business.')]
    c = ''.join(f'<div data-r="{i % 2 + 1}"><b>{E(a)}</b><p>{E(b)}</p></div>' for i, (a, b) in enumerate(pts))
    return f'''<section class="f-bone sec" id="confianza" aria-labelledby="h-ctl"><div class="w">
<h2 id="h-ctl" data-r>Tú decides qué dice.</h2>
<div class="ctl">{c}</div>
</div></section>
'''


# ---------------------------------------------------------------- 11. la demo
def demo(sel=None):
    opts = ''.join(f'<option{" selected" if k == sel else ""}>{E(NICHOS[k]["sector"])}</option>' for k in v2.ORDEN_TARJETAS) + '<option>Otro</option>'
    return f'''<section class="f-blue sec" id="demo" aria-labelledby="h-demo"><div class="w demo">
<div><h2 id="h-demo" data-r>Pruébalo con tu negocio.</h2>
<p class="lead" data-r="2">Déjanos tu web y tu contacto. Preparamos el agente con la información pública de tu negocio y te mandamos un enlace para probarlo como lo haría un cliente.</p>
<ol data-r="3"><li><i>1</i><span><b>Nos dejas tu web</b>Un minuto, sin llamadas.</span></li>
<li><i>2</i><span><b>Montamos tu demo</b>Con tus servicios, horarios y sedes. Solo datos públicos.</span></li>
<li><i>3</i><span><b>La pruebas desde el móvil</b>Y si te encaja, lo vemos 30 minutos con tus preguntas reales.</span></li></ol></div>
<form class="form" novalidate data-r="2"><div class="fi">
<label>Web de tu negocio<input name="web" type="text" inputmode="url" autocomplete="url" placeholder="www.tunegocio.es" required></label>
<label>Tu nombre<input name="nombre" type="text" autocomplete="given-name" placeholder="Nombre"></label>
<label>WhatsApp o email<input name="contacto" type="text" autocomplete="tel" placeholder="+34 600 000 000" required></label>
<label>Sector<select name="sector">{opts}</select></label>
<button class="btn b-blue" type="submit">Quiero mi demo{ARR}</button>
<small>Solo usamos estos datos para enviarte la demo. Ver la <a href="/privacy/">política de privacidad</a>.</small></div>
<div class="ok" role="status"><b>Recibido.</b> Te escribimos en menos de 24 h con el enlace de tu demo. Si prefieres adelantarlo, <a href="{E(wa('Hola, acabo de pedir mi demo en la web de Zenia'))}" target="_blank" rel="noopener">escríbenos por WhatsApp</a>.</div>
</form></div></section>
'''


# ---------------------------------------------------------------- 12. preguntas
def preguntas(items=None):
    items = items or (v2.FAQ_OFICINA + v2.FAQ_GENERAL[:4] + [v2.faq_precio()] + v2.FAQ_NICHO + v2.FAQ_GENERAL[5:])
    vistos = set()
    items = [x for x in items if not (x[0] in vistos or vistos.add(x[0]))]
    vis, mas = items[:6], items[6:]
    bandas = ''.join(f'<div class="fq"><div class="w"><h3>{E(q)}</h3><p>{E(a)}</p></div></div>' for q, a in vis)
    det = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in mas)
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}, ensure_ascii=False)
    return f'''<section class="f-black" id="faq" aria-labelledby="h-faq">
<div class="fq-h"><div class="w"><h2 id="h-faq">Preguntas frecuentes</h2><p>¿Te queda otra duda? <a href="{E(wa('Hola, tengo una duda sobre Zenia'))}" target="_blank" rel="noopener">Escríbenos por WhatsApp</a>.</p></div></div>
{bandas}
<div class="w fq-mas"><h3>Más preguntas</h3><div class="fq-d">{det}</div></div>
</section>
<script type="application/ld+json">{ld}</script>
'''


# ---------------------------------------------------------------- 13. cierre
def cierre(k=None):
    q = NEGOCIOS[k]['preguntas'][0]['p'] if k else '¿Tenéis hueco mañana para ver el Golf?'
    la = f'la de tu {NICHOS[k]["sector"].lower()}?' if k else 'la tuya?'
    return f'''<section class="cierre" aria-labelledby="h-cierre"><div class="w cierre-g">
<div class="cierre-t"><p class="cierre-k" data-r>Son las <time data-reloj>23:47</time>. Si un cliente te escribe ahora, ¿quién le contesta?</p>
<h2 id="h-cierre" data-r="2">¿Montamos <span>{E(la)}</span></h2>
<p class="cierre-p" data-r="3">Te enseñamos tu demo, con la información de tu negocio, en 48 horas. Sin compromiso.</p>
<div class="btns" data-r="4"><a class="btn b-white beam" href="#demo">Pide tu demo en 48 h{ARR}</a><a class="btn b-line" href="{E(WA_INFO)}" target="_blank" rel="noopener">{WA_ICO}Escríbenos por WhatsApp</a></div></div>
<div class="cierre-lock" data-r="2" role="img" aria-label="Pantalla de bloqueo: un cliente escribe y tu oficina de IA le contesta y cierra la cita al momento">
<video class="tv" muted loop autoplay playsinline preload="metadata" poster="/assets/z3/ciudad-noche.webp" aria-hidden="true"><source src="/assets/z3/ciudad-noche.mp4" type="video/mp4"></video>
<div class="cl-top"><span data-fecha>viernes, 5 de diciembre</span><b data-reloj>23:47</b></div>
<div class="cl-n"><div class="noti"><i>{WA_ICO}</i><div><b>Laura G.</b><span>{E(q)}</span></div><time data-reloj>23:47</time></div>
<div class="noti noti-ok"><i class="z">{MARK_SOLO}</i><div><b>Contestado en 8 segundos</b><span>Cita cerrada: Laura G., mañana a las 10:30. Ya está en tu CRM.</span></div><time>ahora</time></div></div>
</div></div></section>
'''


def mas_sectores():
    cols = ''.join(f'<div><b>{E(t)}</b><p>' + ''.join(f'<a href="{u}">{E(n)}</a>' for u, n in ls) + '</p></div>' for t, ls in v2.MAS)
    return f'<section class="f-black mas" aria-labelledby="h-mas"><div class="w"><h2 id="h-mas">Más sectores y ciudades</h2><div class="mas-cols">{cols}</div></div></section>\n'


def pie(base=''):
    nich = ''.join(f'<a href="{PRE}/es/{n["slug"]}/">{E(n["menu"])}</a>' for n in NICHOS.values())
    return f'''<footer class="f-black pie"><div class="w">
<div class="pie-cols">
<div><b>Soluciones</b>{nich}<a href="/es/cobertura.html">Todos los sectores</a></div>
<div><b>Zenia</b><a href="{base}#oficina">La oficina</a><a href="{base}#como-trabajamos">Tu ingeniero</a><a href="/es/casos.html">Casos</a><a href="/blog/">Blog</a><a href="/about.html">Sobre Zenia</a></div>
<div><b>Precio</b><a href="{base}#precio">Agente de WhatsApp</a><a href="{base}#precio">Oficina de IA</a><a href="{base}#demo">Demo en 48 h</a></div>
<div><b>Legal</b><a href="/privacy/">Privacidad</a><a href="/?lang=en" data-lang="en">English</a></div>
<div class="ct"><b>Contacto</b><a href="mailto:fabrizzio.zelada@zeniapartners.com">fabrizzio.zelada@zeniapartners.com</a><a href="{E(WA_INFO)}" target="_blank" rel="noopener">WhatsApp +34 677 612 799</a><a href="{v2.CALENDLY}" target="_blank" rel="noopener">Agenda una llamada</a></div>
</div>
<div class="pie-mark"><img src="/assets/z3/zenia-logo-oscuro-grande.png" alt="Zenia" width="1100" height="297" loading="lazy"></div>
<div class="pie-fin"><span>© 2026 Zenia Partners · Madrid</span><span>Madrid · España y Latinoamérica</span></div>
</div></footer>
<a class="wa-float" href="{E(WA_INFO)}" target="_blank" rel="noopener" aria-label="Escríbenos por WhatsApp" data-directo>{WA_ICO}</a>
'''


def scripts(datos=None):
    datos = datos or {'negocios': {k: NEGOCIOS[k] for k in v2.PORTADA_NICHOS}, 'guion': GUION['compraventa']}
    s = v2.scripts(datos)
    return s.replace('<script src="/assets/z2/z2.js', f'<script src="/assets/z3/z3.js?v={V}" defer></script>\n<script src="/assets/z2/z2.js', 1)


def componentes_css():
    """Los estilos del teléfono, del chat y del CRM, copiados de z2.css (líneas de .phone a .app-note)."""
    z2 = open(os.path.join(AQUI, '..', 'rebrand-v2', 'z2.css'), encoding='utf-8').read().split('\n')
    def rango(a, b):
        i = next(n for n, l in enumerate(z2) if l.startswith(a))
        j = next(n for n, l in enumerate(z2) if n > i and l.startswith(b))
        return z2[i:j + 1]
    out = rango('.phone{', '@media (max-width:560px){.chat{')
    out += rango('.steps{', '.replay{')[:-1]
    out += rango('.tabs{', '.app-note{')
    out += [l for l in z2 if l.startswith('.state')]
    out += [l for l in z2 if '@keyframes' in l]
    # nada por debajo de 13 px dentro del producto
    txt = '\n'.join(out)
    txt = re.sub(r'font-size:1[0-2](\.\d+)?px', 'font-size:13px', txt)
    return '\n/* ---------------- COMPONENTES (copiados de rebrand-v2/z2.css al construir) */\n' + txt + '\n'


def portada():
    main = ('<main id="main">' + hero() + nombres() + problema() + oficina() + nuestra_oficina() + ingeniero()
            + casos() + sectores() + precio() + control() + demo() + preguntas() + cierre() + mas_sectores() + '</main>')
    return head() + nav() + main + pie() + scripts()


# ---------------------------------------------------------------- páginas de sector (/es/<slug>/)
def hero_nicho(k):
    n, neg = NICHOS[k], NEGOCIOS[k]
    pal = (n['h1'][0] + '.').split()
    h1 = ' '.join(f'<span aria-hidden="true"><span style="--i:{i}">{E(w)}</span></span>' for i, w in enumerate(pal))
    sub = n['h1'][1][0].upper() + n['h1'][1][1:] + '.'
    return f'''<section class="hero f-black"><div class="w hero-grid">
<div>
<p class="hero-k" data-r>{E(n['label'])}</p>
<h1 class="h1w h1-nicho" aria-label="{E(n['h1'][0])}.">{h1}</h1>
<p class="sub" data-r="2">{E(sub)}</p>
<p class="lead" data-r="3">{E(n['lead'])}</p>
<div class="btns" data-r="4"><a class="btn b-white beam" href="#demo">Pide tu demo en 48 h{ARR}</a><a class="btn b-line" href="{E(wa(f'Hola, tengo {"una" if n["sector"].endswith("a") else "un"} {n["sector"].lower()} y quiero más información sobre Zenia'))}" target="_blank" rel="noopener">{WA_ICO}Escríbenos por WhatsApp</a></div>
<p class="check" data-r="4">Tu demo, con la información de tu {E(n['sector'].lower())}, en 48 horas. Sin compromiso.</p>
</div>
<div class="hero-phone" data-r="3">{v2.phone('live', neg['nombre'], neg['inicial'])}<p class="seg-note">Toca una pregunta como lo haría un {E(n['persona'])}. Negocio de ejemplo.</p></div>
</div></section>
'''


def que_hace(k):
    n = NICHOS[k]
    return f'''<section class="f-navy sec" id="que-hace" aria-labelledby="h-feat"><div class="w">
<h2 id="h-feat" data-r>{E(n['feats_h2'])}.</h2>
<ul class="pts feats3" data-r="2">{''.join(f'<li><b>{E(a)}</b><span>{E(b)}</span></li>' for a, b in n['feats'])}</ul>
</div></section>
'''


def nicho(k):
    n = NICHOS[k]
    canon = f'https://zeniapartners.com/es/{n["slug"]}/'
    con_precio = bool(n.get('precio'))
    links = [('La oficina', '#oficina'), ('Tu ingeniero', '#como-trabajamos'), ('Casos', '#casos')] + ([('Precio', '#precio')] if con_precio else []) + [('Preguntas', '#faq')]
    faqs = n['faqs'] + [v2.faq_precio(n)] + v2.FAQ_NICHO + v2.FAQ_OFICINA + v2.FAQ_GENERAL[:4] + v2.FAQ_GENERAL[5:]
    donde = f'tu {n["sector"].lower()}'
    main = ('<main id="main">' + hero_nicho(k) + nombres() + problema(k) + oficina(k) + que_hace(k) + ingeniero(donde)
            + casos() + (precio() if con_precio else '') + control() + demo(k) + preguntas(faqs) + sectores(k) + cierre(k) + '</main>')
    datos = {'negocios': {k: NEGOCIOS[k]}, 'guion': GUION[k]}
    h = head(n['title'], n['desc'], canon, v2.service_ld(n, canon), og=f'og-z2-{n["slug"]}.jpg')
    return h + nav(links) + main + pie('' if con_precio else f'{PRE}/es/') + scripts(datos)


if __name__ == '__main__':
    dst = os.path.join(RAIZ, 'assets/z3')
    os.makedirs(dst, exist_ok=True)
    css = componentes_css() + open(os.path.join(AQUI, 'z3.css'), encoding='utf-8').read()  # z3 manda sobre los componentes de z2
    open(os.path.join(dst, 'z3.css'), 'w', encoding='utf-8').write(css)
    shutil.copy(os.path.join(AQUI, 'z3.js'), os.path.join(dst, 'z3.js'))
    base = os.path.join(RAIZ, 'v3') if PREVIEW else RAIZ
    v2.escribir(os.path.join(base, 'es/index.html'), portada())
    for k in NICHOS:
        v2.escribir(os.path.join(base, 'es', NICHOS[k]['slug'], 'index.html'), nicho(k))
