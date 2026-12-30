#!/usr/bin/env python3
"""ZENIA v3 (dic-2026): portada en INGLÉS (index.html en la raíz) con el mismo diseño que la española (build.py).

    python3 scripts/rebrand-v3/build_en.py .            # escribe index.html
    python3 scripts/rebrand-v3/build_en.py . --preview  # escribe v3/index.html con noindex (NO subir v3/)

Los datos en inglés (negocios del WhatsApp, guion, paneles del CRM, preguntas, precios) salen de
scripts/rebrand-v2/build_en.py; las piezas visuales, de build.py. Mantiene la redirección de la portada
inglesa (quien navega en español va a /es/; ?lang=en fuerza el inglés) y el bloque de datos de la
organización que ya tiene el index.html publicado. El formulario manda el sector con el valor interno en
español para que el aviso de leads lo entienda igual. Primero hay que correr build.py (escribe assets/z3/).
"""
import importlib.util
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))


def _carga(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


b3 = _carga('b3', os.path.join(AQUI, 'build.py'))                       # diseño v3 (español)
sys.path.insert(0, os.path.join(AQUI, '..', 'rebrand-v2'))
en = _carga('en2', os.path.join(AQUI, '..', 'rebrand-v2', 'build_en.py'))  # datos en inglés

E, wa, WA_ICO, PLAY, V = b3.E, b3.wa, b3.WA_ICO, b3.PLAY, b3.V
RAIZ, PREVIEW, MARK_SOLO, ARR, puntos, ICONOS_EST = b3.RAIZ, b3.PREVIEW, b3.MARK_SOLO, b3.ARR, b3.puntos, b3.ICONOS_EST
PRE = '/v3' if PREVIEW else ''
NEGOCIOS, GUION, CRM_PASOS, SECTOR_EN = en.NEGOCIOS, en.GUION, en.CRM_PASOS, en.SECTOR_EN
PRECIOS, eur = en.B.PRECIOS, en.eur
WA_INFO = wa(en.WA_INFO)


def org_publicado():
    """El bloque Organization del index.html publicado (más completo que el del generador v2)."""
    try:
        txt = open(os.path.join(RAIZ, 'index.html'), encoding='utf-8').read()
        m = re.search(r'<script type="application/ld\+json">(\{"@context": "https://schema.org", "@type": \["Organization".*?)</script>', txt)
        return m.group(1) if m else None
    except OSError:
        return None


def head():
    h = en.head()
    org = org_publicado()
    if org:
        h = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": \["Organization".*?</script>',
                   lambda _: f'<script type="application/ld+json">{org}</script>', h, count=1)
    h = h.replace(f'<link rel="stylesheet" href="/assets/z2/z2.css?v={V}">', f'<link rel="stylesheet" href="/assets/z3/z3.css?v={V}">')
    h = h.replace('family=Manrope:wght@400;500;600;700;800', 'family=Manrope:wght@400;600;700;800')
    h = h.replace('<meta name="theme-color" content="#070B13">', '<meta name="theme-color" content="#06080E">')
    h = h.replace('<html lang="en">', '<html lang="en" class="nojs">')
    h = h.replace('</head>', '<link rel="preload" as="image" href="/assets/z3/zenia-logo-oscuro.png">\n<script>document.documentElement.classList.replace("nojs","js")</script>\n</head>')
    return h


def nav():
    links = [('The office', '#office'), ('Your engineer', '#how-we-work'), ('Cases', '#cases'), ('Pricing', '#pricing'), ('FAQ', '#faq')]
    li = ''.join(f'<a href="{u}">{E(t)}</a>' for t, u in links)
    return f'''<header class="nav"><div class="w">
<a class="brand" href="{PRE}/" aria-label="Zenia, home"><img src="/assets/z3/zenia-logo-oscuro.png" alt="Zenia" width="480" height="130"></a>
<nav class="nav-links" aria-label="Main">{li}</nav>
<a class="btn b-white" href="#demo">Get your demo</a>
<details class="menu"><summary aria-label="Open menu"><span></span></summary>
<div class="menu-panel">{li}<a href="{E(WA_INFO)}" target="_blank" rel="noopener">Message us on WhatsApp</a></div></details>
</div></header>
'''


# ---------------------------------------------------------------- 1. cabecera
def hero():
    seg = '<div class="seg" role="group" aria-label="Try it as a customer of">' + ''.join(
        f'<button type="button" data-k="{k}" aria-pressed="false">{E(SECTOR_EN[k])}</button>' for k in NEGOCIOS) + '</div>'
    n = NEGOCIOS['clinica']
    pal = ['We', 'build', 'your', 'AI', 'office.']
    h1 = ' '.join(f'<span aria-hidden="true"><span style="--i:{i}">{w}</span></span>' for i, w in enumerate(pal))
    return f'''<section class="hero f-black"><div class="w hero-grid">
<div>
<h1 class="h1w" aria-label="We build your AI office.">{h1}</h1>
<p class="sub" data-r="2">With an engineer inside your business.</p>
<p class="lead" data-r="3">AI agents that answer your WhatsApp, book appointments, follow up and remember every customer. A Zenia engineer builds them on what you already have, and stays until they work.</p>
<div class="btns" data-r="4"><a class="btn b-white beam" href="#demo">Get your demo in 48 h{ARR}</a><a class="btn b-line" href="{E(WA_INFO)}" target="_blank" rel="noopener">{WA_ICO}Message us on WhatsApp</a></div>
<p class="check" data-r="4">Your demo, with your business information, in 48 hours. No commitment.</p>
</div>
<div class="hero-phone" data-r="3">{seg}{en.phone('live', n['nombre'], n['inicial'])}<p class="seg-note">Tap a question like a customer would. Example business.</p></div>
</div></section>
'''


# ---------------------------------------------------------------- 2. los nombres de los clientes
CASO_EN = {'gwb': '/cases/global-watch-buyers-ai-acquisition.html', 'ts': '/cases/throwin-salt-gaia-ebay-whatsapp.html',
           'mf': '/es/caso-migrafacil.html', 'ch': '/cases/croian-hein-private-cellar-switzerland.html', 'ci': '/cases/cicero-public-affairs-spain-italy.html'}


def nombres():
    t = [('Global Watch Buyers', '/assets/z3/gwb-sello.svg', 'Luxury watches · 33 countries', CASO_EN['gwb']),
         ('Throwin’ Salt Co.', '/assets/z3/ts-logo.png', 'High-end watches · USA', CASO_EN['ts']),
         ('Migrafácil', '/cases/img/migrafacil-mark.png', 'Study and work in Europe', CASO_EN['mf']),
         ('Croian & Hein', '/cases/img/croian-mark.svg', 'Rare wines · Switzerland', CASO_EN['ch']),
         ('Cicero', '/cases/img/cicero-mark.svg', 'Public affairs with AI', CASO_EN['ci']),
         ('28 Timepieces', '/assets/z3/28tp-logo.png', 'Luxury watches · Bolivia', '')]
    # sin ficha de caso todavía (u vacío) = recuadro sin enlace
    li = ''.join((f'<a class="cli" href="{u}">' if u else '<div class="cli">') + f'<img src="{src}" alt="" height="56" loading="lazy"><span><b>{E(n)}</b><em>{E(d)}</em></span>' + ('</a>' if u else '</div>') for n, src, d, u in t)
    return f'''<section class="clientes f-navy" aria-labelledby="h-cli"><div class="w">
<h2 id="h-cli" class="cli-h">Businesses that work with Zenia</h2>
<div class="cli-row">{li}</div></div></section>
'''


# ---------------------------------------------------------------- 3. el problema
def problema():
    q1, q2, q3 = (E(q) for q in ['Any slot tomorrow for a cleaning?', 'Are you open on Saturday morning?', 'Can I pay in installments?'])
    return f'''<section class="f-black" aria-labelledby="h-prob"><div class="tiles">
<div class="tile tile-a" data-r><video class="tv" muted loop autoplay playsinline preload="metadata" poster="/assets/z3/trabajo.webp" aria-hidden="true"><source src="/assets/z3/trabajo.mp4" type="video/mp4"></video><h2 id="h-prob">More work<br>than hands.</h2></div>
<div class="tile tile-b" data-r="2"><video class="tv" muted loop autoplay playsinline preload="metadata" poster="/assets/z3/durmiendo.webp" aria-hidden="true"><source src="/assets/z3/durmiendo.mp4" type="video/mp4"></video><b>11:47<small>pm</small></b><span>You sleep. Your customers don’t.</span></div>
<div class="tile tile-c lock" data-r="3" aria-label="Lock screen with three unanswered customer messages"><video class="tv" muted loop autoplay playsinline preload="metadata" poster="/assets/z3/ciudad-noche.webp" aria-hidden="true"><source src="/assets/z3/ciudad-noche.mp4" type="video/mp4"></video><p class="lock-t">Unanswered</p>
<div class="noti"><i>{WA_ICO}</i><div><b>Laura G.</b><span>{q1}</span></div><time>11:47 pm</time></div>
<div class="noti"><i>{WA_ICO}</i><div><b>Mark R.</b><span>{q2}</span></div><time>11:44 pm</time></div>
<div class="noti"><i>{WA_ICO}</i><div><b>Anna P.</b><span>{q3}</span></div><time>11:41 pm</time></div></div>
<div class="tile-d"><div class="td-h" data-r><h3>You are not short of customers. You are short of desks.</h3><p>What happens today in almost any business that lives on WhatsApp.</p></div>
<div class="td-t" data-r="2"><p>A customer messages at 11:47 pm and nobody answers. By morning they have bought somewhere else. The follow-up gets left for later, and later never comes.</p>
<p>What you know about each customer lives in someone’s head or in a chat nobody reads again. <strong>It is not a lack of effort: it is desks nobody covers.</strong> That is what Zenia builds.</p></div></div>
</div></section>
'''


# ---------------------------------------------------------------- 4. la oficina: pestañas + ficha
SEG_FILAS = [('Martha R.', 'Asked about teeth whitening 3 days ago', 'Message sent', 'e-sale'),
             ('James P.', 'Asked about braces and never booked', 'Today, 5:00 pm', 'e-hoy'),
             ('Lucy G.', 'Replied: wants a first visit', 'To reception', 'e-ok')]
SEG_MSG = 'Hi Martha, did you get a chance to think about the whitening? This week I have a first-visit slot on Thursday afternoon or Saturday morning.'


def oficina():
    pend = ''.join(f'<div class="pend-r"><i>{E(q[0])}</i><div><b>{E(q)}</b><small>{E(t)}</small></div><em class="{c}">{E(e)}</em></div>'
                   + (f'<div class="pend-msg">{E(SEG_MSG)}<time>10:02</time></div>' if i == 0 else '') for i, (q, t, e, c) in enumerate(SEG_FILAS))
    pasos = ''.join(f'<li><div><b>{E(a)}</b><span>{E(b)}</span></div></li>' for a, b in GUION['pasos'])
    feed = ''.join(f'<li data-paso="{n}" hidden>{E(t)}</li>' for n, t in CRM_PASOS)
    carpetas = [
        ('resp', 'Replies', 'Answers in seconds, day and night.', f'''<div class="carp-txt"><h3>It answers at 2:47 am.</h3>
<p class="soft">With your services, your prices and your hours. If it does not know something, it does not make it up: it passes it to your team with the whole conversation.</p>
{puntos([('On WhatsApp', 'With Meta’s official WhatsApp Business API.'), ('In their language', 'The Global Watch Buyers agent serves sellers from 33 countries.'), ('In your tone', 'We go through it with you before it goes live.')])}</div>
<div class="carp-stage"><div class="vphone"><div class="vp-st" aria-hidden="true"><span>2:47</span><span>{ICONOS_EST}</span></div><video muted loop playsinline preload="none" data-auto poster="/cases/img/gwb-agente-poster.webp" aria-label="Recreation: the Global Watch Buyers agent answering on WhatsApp at 2:47 am"><source src="/cases/video/gwb-agente-247am.mp4" type="video/mp4"></video><div class="vp-hb" aria-hidden="true"></div></div>
<p class="vcap">A recreation of the flow we built for Global Watch Buyers: a seller messages at 2:47 am.</p></div>'''),
        ('agenda', 'Calendar', 'Offers real slots and books the visit.', f'''<div class="carp-txt"><h3>It books the appointment for you.</h3>
<p class="soft">A whole conversation, start to finish: it answers, offers real slots, books, reminds and knows when to hand the chat to a person.</p>
<ol class="steps">{pasos}</ol></div>
<div class="carp-stage">{en.phone('auto', GUION['nombre'], 'C')}
<div class="crm-feed" aria-live="polite"><p><b>In your CRM</b><span class="crm-dot">live</span></p><ul>{feed}</ul></div>
<button class="replay" type="button">Play again</button></div>'''),
        ('seg', 'Follow-up', 'Writes again to whoever went quiet.', f'''<div class="carp-txt"><h3>It wins back whoever went quiet.</h3>
<p class="soft">The person who asked and never came back. The one who asked for a price and is still thinking. The agent writes to them in time, with what they asked, before they go cold.</p>
{puntos([('With context', 'Every message comes from what that person asked.'), ('Never pushy', 'One or two nudges, and if they are not interested, that is it.'), ('Hot leads to your team', 'Whoever replies ready to buy goes to a person.')])}</div>
<div class="carp-stage"><div class="pend" aria-label="Follow-up inbox with example data"><div class="pend-h">Today’s follow-up<span>3 pending</span></div>
{pend}</div>
<p class="vcap">Example data.</p></div>'''),
        ('mem', 'Memory', 'A custom CRM that fills itself in.', f'''<div class="carp-txt"><h3>Nothing slips through.</h3>
<p class="soft">Every conversation, booking and alert goes straight into a CRM built for your business, and your team can step into any chat with the full history in front of them.</p>
{puntos([('Made to measure', 'Treatment, plate or package: your fields and your statuses, not a template.'), ('All connected', 'WhatsApp, calendar and follow-up write to the same place.'), ('Yours', 'The data belongs to your business.')])}</div>
<div class="carp-stage carp-crm">{en._app('clinica', 0)}<p class="vcap">Panel with example data.</p></div>'''),
    ]
    tabs = ''.join(f'<button type="button" role="tab" id="t-{k}" aria-controls="c-{k}" aria-selected="false"><b>{E(n)}</b><span>{E(d)}</span></button>'
                   for k, n, d, _ in carpetas)
    cuerpos = ''.join(f'<div class="carp" id="c-{k}" role="tabpanel" aria-labelledby="t-{k}"><div class="carp-card{" ancha" if k == "mem" else ""}">{h}</div></div>' for k, n, d, h in carpetas)
    return f'''<section class="f-black ofi-sec" id="office" aria-labelledby="h-ofi"><div class="w">
<div class="carp-head"><h2 id="h-ofi" data-r>Not a chat. Desks.</h2>
<p class="lead" data-r="2">Each desk is an AI agent with a specific job. You start with one, the one where most slips through, and the office grows with you.</p></div>
<div class="carp-tabs" role="tablist" aria-label="Desks of the office">{tabs}</div>
{cuerpos}
</div></section>
'''


# ---------------------------------------------------------------- 5. nuestra propia oficina
LOG_EN = ['Answered an 11:47 pm message about prices.', '18 new auto shops in Valencia, added to the list.', 'Email sent to a car dealer in Seville.',
          'Video recorded for a clinic in Madrid.', 'Demo ready with a dealer’s real stock.', 'Reel scheduled for 7:37 pm.',
          'Page reviewed: three new titles.', 'Monday’s report sent at 9:05 am.', 'November invoices ready.',
          'New contact sent to the phone.', 'Daily check: everything running.']


def nuestra_oficina():
    dib = [d[0] for d in b3.DIBUJOS.values()]
    assert len(dib) == len(en.PUESTOS) == len(LOG_EN)
    cartas = ''.join(
        f'<li data-log="{E(LOG_EN[i])}" style="--d:{i * 70}ms"><svg class="pz-svg" viewBox="0 0 120 60" aria-hidden="true">{dib[i]}</svg>'
        f'<i class="pz-dot" aria-hidden="true"></i><b>{E(a)}</b><span>{E(b)}</span>{f"<em>{E(c)}</em>" if c else ""}</li>'
        for i, (a, b, c) in enumerate(en.PUESTOS))
    feed = ''.join(f'<li><b>{E(en.PUESTOS[i][0])}</b><span>{E(LOG_EN[i])}</span><time></time></li>' for i in (3, 2, 1, 0))
    hub = (f'<li class="pz-hub"><div class="hub-h"><i class="hub-z" aria-hidden="true">{MARK_SOLO}</i><div><b>Memory</b>'
           f'<span>The centre of the office. Every desk writes down here what it does, and every desk reads from here.</span></div></div>'
           f'<ul class="hub-feed" aria-label="Examples of what gets written to the memory">{feed}</ul>'
           f'<p class="hub-n">Examples of what gets written down.</p></li>')
    tuyo = f'<li class="pz-tuyo"><b>And whichever one your business needs.</b><span>Your office is built with the desks you need, starting with one.</span><a href="#demo">Get your demo{ARR}</a></li>'
    return f'''<section class="f-navy sec" aria-labelledby="h-nuestra"><div class="w">
<div class="ofi2">
<div class="ofi2-t"><h2 id="h-nuestra" data-r>Ours already works this way.</h2>
<p class="lead" data-r="2">Zenia runs on its own AI office: eleven desks and one shared memory at the centre. We built it by working inside the business until it ran. That is how we build yours.</p>
<div class="ofi-stats" data-r="3"><div><b>11</b><span>desks working at once</span></div><div><b>1,420</b><span>personalised emails in 30 days</span></div><div><b>355</b><span>videos in one week</span></div></div>
<p class="nota" data-r="3">Figures from our operation, 3 November to 3 December 2026.</p></div>
<div class="ofi-v" data-r="2"><video muted loop autoplay playsinline preload="metadata" poster="/assets/video/oficina-zenia-poster.jpg" aria-label="Zenia’s office in 3D: each desk with its AI agent"><source src="/assets/video/oficina-zenia-loop.mp4" type="video/mp4"></video>
<button class="ofi-son" type="button" data-full="/assets/video/oficina-zenia.mp4" onclick="var v=this.parentNode.querySelector('video');v.loop=false;v.muted=false;v.controls=true;v.src=this.dataset.full;v.play();this.remove()">{PLAY}Watch with sound, in Spanish · 77 s</button></div>
</div>
<h3 class="pz-h" data-r>Eleven desks. <span>One memory.</span></h3>
<ul class="pz" data-r="2">{hub + cartas + tuyo}</ul>
</div></section>
'''


# ---------------------------------------------------------------- 6. el ingeniero
def ingeniero():
    et = [('48 h', 'Your demo', 'You send us your website and in 48 hours you try an agent with your information on your phone.'),
          ('Week 1', 'Builds it with you', 'Learns how you serve customers today and connects it to your WhatsApp, calendar and CRM. Before it goes live, you go through what it says together.'),
          ('Every week', 'Tunes it', 'With what your customers actually ask: what fails gets fixed and what is missing gets added.'),
          ('After that', 'Adds desks', 'Once WhatsApp runs on its own: the calendar, sales follow-up and the memory of each customer.')]
    t = ''.join(f'<li data-r="{i}"><b class="et-k">{E(a)}</b><h3>{E(b)}</h3><p>{E(d)}</p></li>' for i, (a, b, d) in enumerate(et, 1))
    return f'''<section class="f-bone sec" id="how-we-work" aria-labelledby="h-ing"><div class="w">
<div class="ing-h"><h2 id="h-ing" data-r>An engineer inside your business.</h2>
<p class="lead" data-r="2">We do not hand you a tool and leave. Your Zenia engineer works as one more member of your team: gets to know your business, builds your office on what you already have and stays until it works.</p></div>
<ol class="etapas">{t}</ol>
<div class="cargo2" data-r><div class="cg-t"><h3>Takes responsibility for it working.</h3>
<p>If something fails, the engineer fixes it, not you. And the engineer is your direct contact: you write on WhatsApp and someone who knows your business answers.</p></div>
<div class="cg-chat" role="img" aria-label="Example WhatsApp conversation with your Zenia engineer"><div class="cg-h"><i>{MARK_SOLO}</i><div><b>Your Zenia engineer</b><span>online</span></div></div>
<div class="cg-b"><p class="cg-o">From Monday we are also open on Saturday mornings.<time>9:12</time></p>
<p class="cg-i">Done. The agent now offers appointments on Saturdays from 10 am to 2 pm. I’m sending you two test conversations so you can see it.<time>9:20</time></p>
<p class="cg-o">Perfect, thanks.<time>9:21</time></p></div></div>
</div>
<p class="nota cg-nota">Example conversation.</p>
</div></section>
'''


# ---------------------------------------------------------------- 7. casos: índice con vista previa
CASOS = [
    ('ts', '$2M', 'Throwin’ Salt', 'of luxury watch inventory listed on eBay from a WhatsApp chat. 54 watches in 4 weeks.', '/cases/img/ts-gaia-chat.webp', CASO_EN['ts'], 'Gaia, the Throwin’ Salt agent, on WhatsApp'),
    ('mf', '€525,000', 'Migrafácil', 'of demand nobody was answering: 175 people with real intent, found by reading 941 comments with AI. Not sales. Case in Spanish.', '/assets/video/caso-migrafacil-poster.jpg', CASO_EN['mf'], 'The Migrafácil case, on video'),
    ('gwb', '33 countries', 'Global Watch Buyers', 'luxury watch sellers write from: 831 conversations and 2,900 pages in 13 languages.', '/cases/img/gwb-agente-poster.webp', CASO_EN['gwb'], 'The Global Watch Buyers agent answering at night'),
    ('ch', '1,000+', 'Croian & Hein', 'rare wines catalogued, from 1815 to 2024, for the Swiss market.', '/cases/img/croian-cellar.webp', CASO_EN['ch'], 'The Croian & Hein cellar'),
    ('zen', '1,420', 'Our own office', 'personalised emails in 30 days, and 355 videos in one week.', '/assets/video/oficina-zenia-poster.jpg', '#office', 'Zenia’s office'),
]


def casos():
    filas = ''.join(f'''<li class="idx-row" data-k="{k}" data-cap="{E(cap)}" data-r><a href="{u}"><strong>{E(n)}</strong><b class="lbl">{E(q)} →</b><span>{E(d)}</span><img src="{img}" alt="{E(cap)}" loading="lazy" width="800" height="500"></a></li>'''
                    for k, n, q, d, img, u, cap in CASOS)
    frame = ''.join(f'<img src="{img}" alt="" data-k="{k}" loading="lazy">' for k, n, q, d, img, u, cap in CASOS)
    return f'''<section class="f-black sec" id="cases" aria-labelledby="h-casos"><div class="w">
<h2 id="h-casos" data-r>What they already move.</h2>
<p class="lead soft" data-r="2">Figures from the cases published on this site, each one on its case page, and from our own office.</p>
<div class="idx" style="margin-top:clamp(36px,5vw,64px)"><ul class="idx-list">{filas}</ul>
<div class="idx-frame" aria-hidden="true">{frame}<p></p></div></div>
<p class="nota">Our office: 3 November to 3 December 2026.</p>
</div></section>
'''


# ---------------------------------------------------------------- 8. sectores
def sectores():
    li = ''.join(f'<li><a href="#demo">{E(t)}</a></li>' for t in ('Dental and aesthetic clinics', 'Auto repair and tire shops', 'Driving schools', 'Car dealers', 'Language schools and academies'))
    return f'''<section class="f-blue sec" id="solutions" aria-labelledby="h-sect"><div class="w">
<h2 id="h-sect" data-r>Built for your sector.</h2>
<p class="lead" data-r="2">Every sector asks different things, and your office arrives knowing yours.</p>
<ul class="sect" data-r="3">{li}<li><a href="{E(wa('Hi, I would like to know if Zenia fits my sector'))}" target="_blank" rel="noopener">Another sector? Message us</a></li></ul>
</div></section>
'''


# ---------------------------------------------------------------- 9. precio: dos campos
def precio():
    a, o = PRECIOS['agente'], PRECIOS['oficina']
    return f'''<section class="f-black" id="pricing" aria-labelledby="h-precio">
<div class="w pr-h"><h2 id="h-precio" data-r>What it costs, up front.</h2>
<p class="lead" data-r="2">Building agents like these usually costs thousands. We do it for less because we build them on what you already have, in days, not months. And before you pay anything, you see your demo.</p></div>
<div class="pr">
<div class="plan plan-a" data-r><h3>WhatsApp agent</h3><p class="para-p">To start with the desk where most slips through.</p>
<p class="incl">Replies in seconds with your information, books the appointment or visit and logs everything in your CRM. For one location; with two or three, {eur(a['alta_sedes'])} set-up and {eur(a['mes_sedes'])} a month.</p>
<div class="plan-px"><b>{eur(a['mes'])}<small>/month</small></b><span>+ {eur(a['alta'])} set-up</span></div></div>
<div class="plan plan-b" data-r="2"><h3>AI office</h3><p class="para-p">Up to four desks working together on what is yours.</p>
<p class="incl">WhatsApp, calendar, sales follow-up and the memory of each customer, connected to each other. With your engineer tuning them every week.</p>
<div class="plan-px"><b>{eur(o['mes'])}<small>/month</small></b><span>+ {eur(o['alta'])} set-up</span></div></div>
</div>
<div class="w pr-n"><div><p>Prices exclude VAT. The first month’s fee is free and the minimum commitment is three months.</p>
<p>More desks, like inventory, content, reports or invoicing? A custom office, with a fixed proposal after the demo.</p></div>
<a class="btn b-white" href="#demo">Get your demo in 48 h{ARR}</a></div>
</section>
'''


# ---------------------------------------------------------------- 10. lo que controlas tú
def control():
    pts = [('Nothing goes out without your ok', 'We go through everything it will say with you: prices, hours and rules. Without your ok, it talks to no one.'),
           ('What it does not know, it does not make up', 'It passes it to a person on your team, with the whole conversation in front of them.'),
           ('It does not pretend to be a person', 'If someone asks, it says it is the business’s assistant and offers to put them through to someone on the team.'),
           ('Your data is yours', 'Conversations and records belong to your business. We work with the official WhatsApp Business API.')]
    c = ''.join(f'<div data-r="{i % 2 + 1}"><b>{E(a)}</b><p>{E(b)}</p></div>' for i, (a, b) in enumerate(pts))
    return f'''<section class="f-bone sec" id="trust" aria-labelledby="h-ctl"><div class="w">
<h2 id="h-ctl" data-r>You decide what it says.</h2>
<div class="ctl">{c}</div>
</div></section>
'''


# ---------------------------------------------------------------- 11. la demo
def demo():
    opts = ''.join(f'<option value="{v}">{t}</option>' for v, t in [('Clínica', 'Clinic'), ('Taller', 'Auto shop'), ('Autoescuela', 'Driving school'), ('Otro', 'Other')])
    return f'''<section class="f-blue sec" id="demo" aria-labelledby="h-demo"><div class="w demo">
<div><h2 id="h-demo" data-r>Try it with your business.</h2>
<p class="lead" data-r="2">Leave us your website and your contact. We set up the agent with your business’s public information and send you a link to try it the way a customer would.</p>
<ol data-r="3"><li><i>1</i><span><b>You send us your website</b>One minute, no calls.</span></li>
<li><i>2</i><span><b>We build your demo</b>With your services, hours and locations. Public data only.</span></li>
<li><i>3</i><span><b>You try it on your phone</b>And if it fits, we spend 30 minutes on your real questions.</span></li></ol></div>
<form class="form" novalidate data-r="2"><div class="fi">
<label>Your business website<input name="web" type="text" inputmode="url" autocomplete="url" placeholder="www.yourbusiness.com" required></label>
<label>Your name<input name="nombre" type="text" autocomplete="given-name" placeholder="Name"></label>
<label>WhatsApp or email<input name="contacto" type="text" autocomplete="tel" placeholder="+1 555 000 0000" required></label>
<label>Sector<select name="sector">{opts}</select></label>
<button class="btn b-blue" type="submit">Get my demo{ARR}</button>
<small>We only use this to send you the demo. See our <a href="/privacy/">privacy policy</a>.</small></div>
<div class="ok" role="status"><b>Received.</b> We will message you within 24 hours with your demo link. If you prefer, <a href="{E(wa('Hi, I just asked for my demo on the Zenia website'))}" target="_blank" rel="noopener">message us on WhatsApp</a>.</div>
</form></div></section>
'''


# ---------------------------------------------------------------- 12. preguntas
def preguntas():
    html = b3.preguntas(list(en.FAQ))
    html = html.replace('<h2 id="h-faq">Preguntas frecuentes</h2>', '<h2 id="h-faq">Common questions</h2>')
    html = html.replace('¿Te queda otra duda? ', 'Anything else? ').replace(E(wa('Hola, tengo una duda sobre Zenia')), E(wa('Hi, I have a question about Zenia')))
    html = html.replace('>Escríbenos por WhatsApp</a>', '>Message us on WhatsApp</a>').replace('<h3>Más preguntas</h3>', '<h3>More questions</h3>')
    return html


# ---------------------------------------------------------------- 13. cierre
def cierre():
    return f'''<section class="cierre" aria-labelledby="h-cierre"><div class="w cierre-g">
<div class="cierre-t"><p class="cierre-k" data-r>It’s <time data-reloj>11:47 pm</time>. If a customer messages you now, who answers?</p>
<h2 id="h-cierre" data-r="2">Shall we build <span>yours?</span></h2>
<p class="cierre-p" data-r="3">We show you your demo, with your business information, in 48 hours. No commitment.</p>
<div class="btns" data-r="4"><a class="btn b-white beam" href="#demo">Get your demo in 48 h{ARR}</a><a class="btn b-line" href="{E(WA_INFO)}" target="_blank" rel="noopener">{WA_ICO}Message us on WhatsApp</a></div></div>
<div class="cierre-lock" data-r="2" role="img" aria-label="Lock screen: a customer messages and your AI office answers and books the appointment on the spot">
<video class="tv" muted loop autoplay playsinline preload="metadata" poster="/assets/z3/ciudad-noche.webp" aria-hidden="true"><source src="/assets/z3/ciudad-noche.mp4" type="video/mp4"></video>
<div class="cl-top"><span data-fecha>Friday 5 December</span><b data-reloj>11:47 pm</b></div>
<div class="cl-n"><div class="noti"><i>{WA_ICO}</i><div><b>Laura G.</b><span>Any slot tomorrow for a cleaning?</span></div><time data-reloj>11:47 pm</time></div>
<div class="noti noti-ok"><i class="z">{MARK_SOLO}</i><div><b>Answered in 8 seconds</b><span>Appointment booked: Laura G., tomorrow at 10:30 am. Already in your CRM.</span></div><time>now</time></div></div>
</div></div></section>
'''


def mas():
    DL = ' data-lang="es"'
    cols = ''.join(f'<div><b>{E(t)}</b><p>' + ''.join(f'<a href="{u}"{DL if u.startswith("/es/") else ""}>{E(n)}</a>' for u, n in ls) + '</p></div>' for t, ls in en.MAS)
    return f'<section class="f-black mas" aria-labelledby="h-mas"><div class="w"><h2 id="h-mas">More from Zenia</h2><div class="mas-cols">{cols}</div></div></section>\n'


def pie():
    return f'''<footer class="f-black pie"><div class="w">
<div class="pie-cols">
<div><b>Product</b><a href="#office">The AI office</a><a href="#how-we-work">Your engineer</a><a href="#solutions">Sectors</a><a href="#faq">FAQ</a></div>
<div><b>Zenia</b><a href="/cases/">Cases</a><a href="/blog/">Blog</a><a href="/about.html">About Zenia</a></div>
<div><b>Pricing</b><a href="#pricing">WhatsApp agent</a><a href="#pricing">AI office</a><a href="#demo">Demo in 48 h</a></div>
<div><b>Legal</b><a href="/privacy/">Privacy</a><a href="/es/" data-lang="es">Español</a></div>
<div class="ct"><b>Contact</b><a href="mailto:fabrizzio.zelada@zeniapartners.com">fabrizzio.zelada@zeniapartners.com</a><a href="{E(WA_INFO)}" target="_blank" rel="noopener">WhatsApp +34 677 612 799</a><a href="{en.CALENDLY}" target="_blank" rel="noopener">Book a call</a></div>
</div>
<div class="pie-mark"><img src="/assets/z3/zenia-logo-oscuro-grande.png" alt="Zenia" width="1100" height="297" loading="lazy"></div>
<div class="pie-fin"><span>© 2026 Zenia Partners · Madrid</span><span>Madrid · Spain, Europe and Latin America</span></div>
</div></footer>
<a class="wa-float" href="{E(WA_INFO)}" target="_blank" rel="noopener" aria-label="Message us on WhatsApp" data-directo>{WA_ICO}</a>
'''


def scripts():
    s = en.scripts()
    return s.replace('<script src="/assets/z2/z2.js', f'<script src="/assets/z3/z3.js?v={V}" defer></script>\n<script src="/assets/z2/z2.js', 1)


def portada():
    main = ('<main id="main">' + hero() + nombres() + problema() + oficina() + nuestra_oficina() + ingeniero()
            + casos() + sectores() + precio() + control() + demo() + preguntas() + cierre() + mas() + '</main>')
    return head() + nav() + main + pie() + scripts()


if __name__ == '__main__':
    destino = os.path.join(RAIZ, 'v3', 'index.html') if PREVIEW else os.path.join(RAIZ, 'index.html')
    b3.v2.escribir(destino, portada())
