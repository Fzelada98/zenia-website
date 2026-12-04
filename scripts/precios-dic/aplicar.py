#!/usr/bin/env python3
"""ZENIA, precios del 3-dic-2026 en el HTML ya publicado (landings, blog y páginas sueltas).

Por qué: los precios cambiaron (decisión de Fabrizzio, 3-dic-2026) y los antiguos estaban escritos
a mano en más de mil páginas: planes Starter 297 €/mes, Growth 497 €/mes y Enterprise, alta de
997 € e «implantación en 5 semanas». Los generadores ya están corregidos (capa de conversión,
entidad, sobre-zenia, seo-limpieza-dic, el guard de SEO); esto arregla lo que ya estaba publicado.

Precios nuevos (sin IVA):
  Agente de WhatsApp   390 € de puesta en marcha + 149 €/mes (una sede); 590 € + 199 €/mes con 2 o 3 sedes
  Oficina de IA        1.490 € de puesta en marcha + 349 €/mes (hasta cuatro agentes)
  Primer mes de cuota gratis, compromiso mínimo de tres meses, demo gratis con la web en 48 horas.
  Plazo: la demo en 48 horas; con el visto bueno del cliente, funcionando en pocos días.
La redacción sale de scripts/rebrand-v2/build.py (PRECIOS, faq_precio, pasos y «¿Cuánto tarda…?»).

Qué hace (es IDEMPOTENTE: cada regla busca un texto viejo que el texto nuevo ya no contiene):
  - es/crm-*.html de ciudad: respuestas de precio y plazo (cuerpo y FAQ del JSON-LD), bloque
    «Implementación en 5 semanas», descripciones y pie.
  - es/crm-*.html nacionales y de ciudad sin sector: lo mismo, y la sección de tarjetas de precio
    en línea se cambia por la marca <!-- zenia:planes -->; ahí pone los planes la capa de conversión.
  - blog: frase de los enlaces «Ponlo en marcha», tablas de ROI (coste a «-149 a -349 €/mes» y neto
    recalculado SOLO si la tabla cuadra: neto = beneficio − coste) y las frases de precio y plazo
    que siguen un patrón. Las que no siguen patrón están en FRASES (sustituciones literales).
  - Antes de escribir un archivo comprueba que todos sus bloques JSON-LD siguen siendo JSON válido.

Uso:  python3 scripts/precios-dic/aplicar.py [RAÍZ] [--ensayo]
      --ensayo no escribe nada: solo cuenta qué regla tocaría cuántas veces.
Después hay que pasar la capa de conversión y la entidad (lo hace el workflow al publicar):
      python3 scripts/capa-conversion/aplicar.py . && python3 scripts/entidad-ia/aplicar.py .
"""
import collections
import glob
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
ANCLA_PLANES = '<!-- zenia:planes -->'      # la misma que en scripts/capa-conversion/aplicar.py

# ---------------------------------------------------------------- textos nuevos (de build.py)
CUESTA = ('La demo es gratis. El agente de WhatsApp cuesta 390 € de puesta en marcha y 149 € al mes para una sede '
          '(590 € y 199 € al mes con dos o tres sedes). La «Oficina de IA», con hasta cuatro agentes conectados a lo tuyo, '
          '1.490 € y 349 € al mes. El primer mes de cuota es gratis. Precios sin IVA, con un compromiso mínimo de tres meses.')
CUESTA_CORTO = 'Desde 149 € al mes, con 390 € de puesta en marcha (sin IVA). El primer mes de cuota es gratis.'
TARDA = ('La demo, 48 horas desde que nos dejas tu web. Con tu visto bueno, lo dejamos funcionando en pocos días: lo que más '
         'puede alargarlo es la verificación del número de WhatsApp con Meta, que no depende de nosotros. En la propuesta te damos la fecha.')
TARDA_CORTO = 'La demo, 48 horas desde que nos dejas tu web. Con tu visto bueno, lo dejamos funcionando en pocos días.'
PLAZO = 'La demo con tu web, en 48 horas; con tu visto bueno, funcionando en pocos días.'
CANCELAR = 'El compromiso mínimo es de tres meses. Después, puedes cancelar cuando quieras.'
PASOS = [('Demo con tu web en 48 h', 'Nos dejas tu web y en 48 horas tienes un agente con tu información, para probarlo desde el móvil como lo haría uno de tus clientes.'),
         ('Lo montamos y lo probamos contigo', 'Lo conectamos a tu WhatsApp, tu agenda y tu CRM. Antes de activarlo, repasas con tu ingeniero todo lo que dice.'),
         ('Lo ajustamos cada semana', 'Con lo que de verdad preguntan tus clientes. Cuando el WhatsApp va solo, sumamos la agenda, el seguimiento comercial y la memoria de cada cliente.')]

# ---------------------------------------------------------------- reglas
# (nombre, patrón, sustitución). El patrón es una expresión regular; la sustitución puede ser función.
R = []


def regla(nombre, patron, sust, flags=0):
    R.append((nombre, re.compile(patron, flags), sust))


def lit(nombre, viejo, nuevo):
    R.append((nombre, re.compile(re.escape(viejo)), lambda m, n=nuevo: n))


# ---- landings de ciudad (es/crm-<sector>-<ciudad>.html) y sus generadores
regla('landing: respuesta «¿Cuánto cuesta?»',
      r'Plan Starter desde 297€/mes \+ 997€ setup único\. Plan Growth 497€/mes recomendado para (?:negocios|locales) con alto volumen\. '
      r'Plan Enterprise a medida para cadenas con múltiples localizaciones\.', CUESTA)
lit('landing: respuesta «¿En cuánto tiempo está operativo?»',
    '5 semanas desde la firma. Semana 1-2: diagnóstico y configuración. Semana 3-4: entrenamiento del agente con tu catálogo y procesos. '
    'Semana 5: lanzamiento y ajustes.', TARDA)


def _pasos_ciudad(m):
    st = m.group('st')
    lis = ''.join(f'\n      <li><strong style="{st}">{a}:</strong> {b}</li>' for a, b in PASOS)
    return f'{m.group("h3")}Tres pasos, y el primero no te cuesta nada</h3>\n    {m.group("ul")}{lis}\n    </ul>'


regla('landing: bloque «Implementación en 5 semanas»',
      r'(?P<h3><h3[^>]*>)Implementación en 5 semanas</h3>\s*(?P<ul><ul[^>]*>)\s*<li><strong style="(?P<st>[^"]*)">Semana 1-2:</strong>.*?</ul>',
      _pasos_ciudad, re.S)
# (las descripciones de 155 caracteres llegan cortadas: «… en 5 semanas. ZEN», «… en 5 semanas»)
regla('landing: descripción «Implementación en 5 semanas. ZENIA.»', r'Implementación en 5 semanas(?:\.(?: Z(?:E(?:N(?:IA?\.?)?)?)?)?)?',
      lambda m: 'Demo con tu web en 48 horas.' + (' ZENIA.' if m.group(0).endswith('ZENIA.') else ''))
lit('landing: pie «Resultados medibles en 5 semanas»', 'Resultados medibles en 5 semanas.', 'La demo con tu web, en 48 horas.')
lit('landing: «ZENIA despliega ese sistema en 5 semanas»', 'ZENIA despliega ese sistema en 5 semanas.',
    'ZENIA te lo enseña con tu web en 48 horas.')

# ---- landings nacionales y de ciudad sin sector (es/crm-<x>.html) y su generador
regla('nacional: sección de tarjetas de precio en línea → marca para la capa',
      r'<section class="section" id="precios">.*?</section>', lambda m: ANCLA_PLANES, re.S)
regla('nacional: oferta del JSON-LD (Service)',
      r'"price":\s*"297",\s*"priceSpecification":\s*\{"@type":\s*"UnitPriceSpecification",\s*"price":\s*"297",\s*"priceCurrency":\s*"EUR",\s*"unitText":\s*"mes"\},\s*'
      r'"description":\s*"Plan Starter — 1 canal \+ 1 agente IA"',
      lambda m: m.group(0).replace('"297"', '"149"').replace('"mes"', '"MONTH"')
                 .replace('Plan Starter — 1 canal + 1 agente IA', 'Agente de WhatsApp (una sede). Puesta en marcha de 390 €, sin IVA.'))
lit('nacional: línea bajo los botones', 'Implementacion completa en 5 semanas. Desde €297/mes.', 'Demo con tu web en 48 horas. Desde 149 €/mes.')
lit('nacional: «El plan Starter empieza en…»', 'El plan Starter empieza en €297/mes con un setup de €997.',
    'El agente de WhatsApp cuesta 149 € al mes, con 390 € de puesta en marcha.')
regla('nacional: «Desde €297/mes con setup de €997»', r'Desde €297/mes(?: \(plan Starter\))? con setup de €997\.', CUESTA_CORTO)
regla('nacional: «… completa en 5 semanas» tras el precio o en respuestas',
      r'(?:Implementacion completa|Implementacion|Listo|Lista) en 5 semanas\.', PLAZO)
lit('nacional: gimnasios «5 semanas desde la firma. Semana 1…»',
    '5 semanas desde la firma. Semana 1: analisis de tu negocio. Semanas 2-4: configuracion y entrenamiento IA. Semana 5: lanzamiento y ajustes.', TARDA_CORTO)
lit('nacional: «En 5 semanas, tu negocio opera en piloto automatico»', 'En 5 semanas, tu negocio opera en piloto automatico.',
    'En pocos días, tu negocio opera en piloto automatico.')
lit('nacional: «5 semanas desde la firma»', '5 semanas desde la firma.', TARDA_CORTO)
lit('nacional: «5 semanas. Nosotros hacemos todo.»', '5 semanas. Nosotros hacemos todo.', TARDA_CORTO + ' Nosotros hacemos todo.')
regla('nacional: respuesta «5 semanas.» a secas', r'(?<=<p>)5 semanas\.(?=</p>)|(?<="text": ")5 semanas\.(?=")|(?<=", ")5 semanas\.(?="\))', TARDA_CORTO)
lit('nacional: «En 5 semanas tienes el sistema funcionando»', 'En 5 semanas tienes el sistema funcionando.',
    'La demo, en 48 horas; con tu visto bueno, funcionando en pocos días.')
lit('nacional: «implementamos todo en 5 semanas»', 'Nosotros implementamos todo en 5 semanas.', 'Nosotros lo montamos todo.')
lit('nacional: paso 2 (corto)', 'En 5 semanas montamos tu CRM y entrenamos tu agente IA.',
    'Un ingeniero de nuestro equipo monta tu CRM y tu agente sobre lo tuyo. La demo, en 48 horas.')
lit('nacional: paso 2 (largo)', 'En 5 semanas montamos tu CRM, entrenamos tu agente de IA personalizado y conectamos WhatsApp.',
    'Un ingeniero de nuestro equipo monta tu CRM, entrena tu agente de IA y conecta WhatsApp. La demo, en 48 horas.')
lit('nacional: «… en piloto automatico. 5 semanas.»', 'De la primera llamada a tu negocio en piloto automatico. 5 semanas.',
    'De la primera llamada a tu negocio en piloto automatico: la demo en 48 horas y, con tu visto bueno, funcionando en pocos días.')
regla('nacional: cancelar («Sin permanencia»)', r'Si\. Sin permanencia(?:, sin penalizaciones)?\.(?: Cancelas cuando quieras\.)?', CANCELAR)
lit('nacional: pymes «funcionando en 5 semanas por €297/mes»', 'tienes uno funcionando en 5 semanas por €297/mes',
    'tienes uno funcionando en pocos días desde 149 €/mes')
lit('nacional: «Solo necesitas WhatsApp y 5 semanas»', 'Solo necesitas WhatsApp y 5 semanas.', 'Solo necesitas WhatsApp.')
lit('nacional: «en 5 semanas tienes un sistema»', 'y en 5 semanas tienes un sistema que trabaja por ti', 'y en pocos días tienes un sistema que trabaja por ti')
regla('nacional: cifra «5sem»', r'(>|\(")5sem(</div><h3 class="h4-style">|", ")(?:Implementacion completa|Implementacion|Listo para usar)',
      lambda m: f'{m.group(1)}48 h{m.group(2)}Tu demo')
regla('nacional: cifra «€297 Desde/mes»', r'(>|\(")€297(</div><h3 class="h4-style">|", ")(?=Desde/mes)', lambda m: f'{m.group(1)}149 €{m.group(2)}')
regla('nacional: descripción cortada «Desde 297...»', r'Desde 297\.\.\.(?=")', 'Desde 149 €/mes.')
regla('nacional: descripción «Desde 297 €/mes, operativo en 5 semanas»', r'Desde 297 €/mes, operativo en 5 semanas\.', 'Desde 149 €/mes, demo con tu web en 48 horas.')

# ---- about.html (inglés)
lit('about: «live in 5 weeks» (descripciones)', 'AI automation for SMBs, live in 5 weeks.',
    'AI automation for SMBs: a demo on your own website in 48 hours, live within days.')
lit('about: «Live in 5 weeks, not 5 months»', 'Live in 5 weeks, not 5 months.', 'A demo on your own website in 48 hours; live within days, not months.')
lit('about: «in under 5 weeks»', 'From first call to live system in under 5 weeks.',
    'A demo on your own website in 48 hours and, once you approve it, live within days.')
lit('about: título del proceso', 'Live System in 5 Weeks</span>', 'Live System in Days</span>')
regla('about: etiquetas «Week N» del proceso', r'(<div class="step-num">(\d)</div>\s*<span class="week">)Week [\d-]+(</span>)',
      lambda m: f'{m.group(1)}Step {m.group(2)}{m.group(3)}')

# ---- blog
regla('blog: enlaces «Ponlo en marcha» (los inyecta el guard de SEO)',
      r'Implementaci(?:ó|&oacute;)n completa,? desde (?:€297|297 ?€|297 &euro;|297 EUR|297 euros)/mes\.', 'Demo con tu web en 48 h. Desde 149 €/mes.')
lit('blog: enlace «Ponlo en marcha» a la portada', 'Agente de IA por WhatsApp 24/7 + CRM. Desde €297/mes.',
    'Agente de IA por WhatsApp 24/7 + CRM. Demo con tu web en 48 h. Desde 149 €/mes.')
# fusiones de dic-2026 (scripts/seo-limpieza-dic/aplicar.py escribió estos dos párrafos)
lit('blog: sección fusionada (fidelización)',
    'En Zenia Partners, plan Starter (997 € de alta + 297 €/mes) o Growth (497 €/mes), con el agente de IA personalizado incluido. Herramientas como',
    'En Zenia Partners, el agente de WhatsApp cuesta 390 € de puesta en marcha y 149 € al mes para una sede, y la Oficina de IA, con hasta cuatro agentes, '
    '1.490 € y 349 € al mes (diciembre de 2026, sin IVA, con el primer mes de cuota gratis). Herramientas como')
lit('blog: sección fusionada (clínicas de estética)',
    'Precios de Zenia Partners (octubre de 2026): alta única de 997 € (diagnóstico, conexión con WhatsApp Business API, integración con agenda y CRM y '
    'entrenamiento con tu catálogo y tu tono), plan Starter a 297 €/mes (agente en WhatsApp y web, agenda, recordatorios y CRM básico) y plan Growth a '
    '497 €/mes (añade Instagram, campañas de reactivación, atribución por canal y conexión con el software de la clínica). Para varios centros o varios '
    'idiomas, plan Enterprise a medida.',
    'Precios de Zenia Partners (diciembre de 2026, sin IVA): el agente de WhatsApp cuesta 390 € de puesta en marcha y 149 € al mes para una sede '
    '(590 € y 199 € al mes con dos o tres sedes). La Oficina de IA, con hasta cuatro agentes conectados a la clínica (WhatsApp, agenda, seguimiento '
    'comercial y memoria de cada paciente), 1.490 € y 349 € al mes. El primer mes de cuota es gratis y el compromiso mínimo es de tres meses.')

# plazo: «en 5 semanas» → la demo en 48 horas; con el visto bueno, en marcha en pocos días
SEM = r'(?:4-5|4 a 5|5|cinco)'
regla('blog: título «Cómo lo implementa ZENIA en 5 semanas»',
      rf'((?:C[óo]mo|C&oacute;mo) [^<."]{{0,40}}?(?:implementa|implanta|despliega|monta)\w*\b[^<."(]{{0,90}}?)(?: en {SEM} semanas| \({SEM} semanas\))',
      lambda m: m.group(1) + ': demo en 48 horas y en marcha en pocos días')
# retoques del título anterior: «…: proceso: demo…» y la coletilla que quedaba detrás («… en pocos días para una discoteca»)
lit('blog: título de implantación, sin «proceso:» repetido', ': proceso: demo en 48 horas y en marcha en pocos días', ': demo en 48 horas y en marcha en pocos días')
regla('blog: título de implantación, la coletilla va delante de los dos puntos',
      r'(C[óo]mo lo (?:implementa|implanta) (?:ZENIA|Zenia(?: Partners)?)): demo en 48 horas y en marcha en pocos días ((?:para|en|dentro de|sin parar) [^<"(.:]{3,45})(?=[<"])',
      r'\1 \2: demo en 48 horas y en marcha en pocos días')
regla('blog: «Sistema operativo en 5 semanas»', rf'Sistema operativo en {SEM} semanas', 'Demo en 48 horas y sistema en marcha en pocos días')
regla('blog: «En 5 semanas el sistema está operativo…»',
      rf'(?:En|A las) {SEM} semanas (el sistema|el agente(?: de IA| IA)?) (?:est[áa]|est&aacute;) (?:operativo|en producci(?:ó|o|&oacute;)n|vivo)\b[^.<"]*',
      lambda m: f'La demo con tu web está lista en 48 horas y, con tu visto bueno, {m.group(1)} queda en marcha en pocos días')
regla('blog: «Estas son las cinco semanas»', rf'Estas son las {SEM} semanas( tipo)?', lambda m: 'Estos son los cinco pasos' + (m.group(1) or ''))
regla('blog: «línea base de la semana 1»', r'(l[íi]nea base) (?:medida en|de) la semana 1\b', lambda m: m.group(1) + ' inicial')


def pasos_blog(h, cont):
    """En la sección «Cómo lo implementa ZENIA…» los H3 «Semana N:» pasan a «Paso N:» (ya no se promete un plazo por semanas)."""
    def seccion(m):
        sec, n = re.subn(r'(<h3[^>]*>\s*)Semana (\d)\b', r'\1Paso \2', m.group(2))
        sec, n2 = re.subn(r'(<h3[^>]*>\s*)Semanas (\d) y (\d)\b', r'\1Pasos \2 y \3', sec)
        if n + n2:
            cont['blog: «Semana N» → «Paso N» en la sección de implementación'] += n + n2
        return m.group(1) + sec
    return re.sub(r'(<h2[^>]*>(?:(?!</h2>).)*?demo en 48 horas y en marcha en pocos días(?:(?!</h2>).)*?</h2>)(.*?)(?=<h2\b|\Z)', seccion, h, flags=re.S)


# ---- genéricas: solo se aplican si la frase (el nodo de texto) queda sin ningún precio viejo.
# Si en la misma frase hay más cosas viejas (el alta de 997 €, «plan Starter»…), no se toca aquí:
# esas frases se reescriben enteras en frases/*.json.
G = [
    ('genérica: «desde 297 €/mes» → 149', re.compile(r'\b((?:[Dd]esde|[Aa] partir de|[Ff]rom|[Ss]tarting at)\s(?:€\s?|\$)?)297(?=\s?(?:€|&euro;|EUR|euros)?\s?(?:/\s?mes| al mes| mensuales|/mo\b|/month| per month| a month))'),
     lambda m: m.group(1).replace('$', '€') + '149'),
    ('genérica: rango «297 a 497» → «149 a 349»', re.compile(r'(?<![-−–\d.,$])((?:€\s?)?)297(\s?(?:€|&euro;|EUR|euros)?\s?(?:-|–|a|y|hasta)\s?(?:€\s?)?)497(?![\d]|[.,]\d)'),
     lambda m: f'{m.group(1)}149{m.group(2)}349'),
]
VIEJO = re.compile(r'(?<![\d.,])(?:297|497|897|997)(?![\d]|[.,]\d)|\b(?:Starter|Growth)\b|\bEnterprise a medida\b')
BORDE = re.compile(r'"|<(?:/?)(?:p|li|td|th|tr|h[1-6]|div|span|title|summary|ul|ol|table|section|article|header|blockquote|figcaption|script|meta|link|br|a)\b[^>]*>')


def genericas(h, cont):
    spans = []
    for _, pat, _ in G:
        for m in pat.finditer(h):
            izq = None
            for b in BORDE.finditer(h, max(0, m.start() - 2500), m.start()):
                izq = b
            a = izq.end() if izq else max(0, m.start() - 2500)
            der = BORDE.search(h, m.end(), min(len(h), m.end() + 2500))
            b = der.start() if der else min(len(h), m.end() + 2500)
            spans.append((a, b))
    for a, b in sorted(set(spans), reverse=True):
        nodo = h[a:b]
        nuevo = nodo
        usados = []
        for nombre, pat, sust in G:
            nuevo, n = pat.subn(sust, nuevo)
            if n:
                usados.append((nombre, n))
        if nuevo != nodo and not VIEJO.search(nuevo):
            h = h[:a] + nuevo + h[b:]
            for nombre, n in usados:
                cont[nombre] += n
    return h


# ---------------------------------------------------------------- tablas de ROI del blog
# Coste viejo → coste nuevo. La cuota baja 148 € en los dos extremos (297→149, 497→349).
COSTES = {(297, 497): (149, 349), (497, 997): (149, 349), (497,): (349,), (297,): (149,)}
N = r'\d{1,3}(?:[.,]\d{3})+|\d+'
MENOS = '-−–'


def _n(s):
    return int(re.sub(r'\D', '', s))


def _f(n, modelo):
    """n con el separador de miles que usa «modelo» (punto en español, coma en inglés)."""
    sep = ',' if re.search(r'\d,\d{3}', modelo) else '.'
    return f'{n:,}'.replace(',', sep)


def _celdas(fila):
    return list(re.finditer(r'<t[dh][^>]*>(.*?)</t[dh]>', fila, re.S))


def _txt(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s)).strip()


def tabla_roi(t, cont, notas, ruta):
    """Devuelve la tabla con el coste nuevo y el neto recalculado, o la misma si no cuadra."""
    filas = list(re.finditer(r'<tr[^>]*>(.*?)</tr>', t, re.S))
    for i, f in enumerate(filas):
        cs = _celdas(f.group(1))
        if len(cs) != 2:
            continue
        coste = _txt(cs[-1].group(1))
        m = re.fullmatch(rf'[{MENOS}]\s?\$?({N})(?:\s?(?:a|to)\s?[{MENOS}]\s?\$?({N}))?\s?(?:&euro;|€|EUR|euros)?\s?(?:/mes|/mo|/month| al mes)?', coste)
        if not m:
            continue
        viejo = tuple(_n(x) for x in m.groups() if x)
        if viejo not in COSTES:
            continue
        # a partir de aquí es una fila de coste con precios viejos: o se arregla o se apunta
        def no(porque):
            cont['tabla ROI sin tocar: ' + porque] += 1
            notas.append(f'{ruta}: tabla de ROI sin tocar ({porque}): coste «{coste}»')
            return t
        if i + 1 >= len(filas):
            return no('no hay fila de neto')
        cn = _celdas(filas[i + 1].group(1))
        neto = _txt(cn[-1].group(1)) if len(cn) == 2 else ''
        mn = re.fullmatch(rf'\+\s?\$?({N})(?:\s?(?:a|to)\s?\+\s?\$?({N}))?\s?(?:&euro;|€|EUR|euros)?\s?(?:/mes|/mo|/month| al mes)?', neto)
        if not mn or not re.search(r'neto|net', _txt(cn[0].group(1)), re.I):
            return no('la fila siguiente no es un neto simple')
        vn = tuple(_n(x) for x in mn.groups() if x)
        # beneficio total: la fila «Total…» anterior o, si no la hay, la suma de las filas con «+»
        total = None
        sumas = []
        for g in filas[:i]:
            c2 = _celdas(g.group(1))
            if len(c2) != 2:
                continue
            v = re.fullmatch(rf'\+\s?\$?({N})\s?(?:&euro;|€|EUR|euros)?\s?(?:/mes|/mo|/month| al mes)?', _txt(c2[-1].group(1)))
            if v and re.search(r'total', _txt(c2[0].group(1)), re.I):
                total = _n(v.group(1))
            elif v:
                sumas.append(_n(v.group(1)))
        if total is None and sumas and len(sumas) == i - 1:
            total = sum(sumas)
        if total is None:
            return no('no se encuentra el beneficio total')
        nuevo = COSTES[viejo]
        lo, hi = min(viejo), max(viejo)
        red = lambda x: int(round(x / 100.0)) * 100
        if len(vn) == 2 and len(viejo) == 2:
            if vn == (total - hi, total - lo):
                como = 'exacto'
            elif vn == (total - red(hi), total - red(lo)):
                como = 'con el coste redondeado a centenas'
            else:
                return no('el neto no es beneficio − coste')
            nn = (total - max(nuevo), total - min(nuevo))
        elif len(vn) == 1 and len(viejo) == 1:
            if vn[0] == total - lo:
                como = 'exacto'
            elif vn[0] == total - red(lo):
                como = 'con el coste redondeado a centenas'
            else:
                return no('el neto no es beneficio − coste')
            nn = (total - nuevo[0],)
        else:
            return no('coste y neto no tienen la misma forma')
        # reescritura: solo los números de las dos celdas
        def cambia(celda, nums):
            it = iter(nums)
            return re.sub(N, lambda mm: _f(next(it), mm.group(0) if re.search(r'[.,]', mm.group(0)) else neto), celda, count=len(nums))
        a, b = cs[-1], cn[-1]
        fila_c = f.group(0).replace(a.group(1), cambia(a.group(1), sorted(nuevo)), 1) if a.group(1) else f.group(0)
        g = filas[i + 1]
        fila_n = g.group(0).replace(b.group(1), cambia(b.group(1), nn), 1)
        t = t[:f.start()] + fila_c + t[f.end():g.start()] + fila_n + t[g.end():]
        cont[f'tabla ROI: coste y neto recalculados ({como})'] += 1
        cont['__netos__'] = cont.get('__netos__', 0)   # marca interna
        notas.append(('NETO', ruta, [_f(x, neto) for x in vn], [_f(x, neto) for x in nn]))
        return t
    return t


# ---------------------------------------------------------------- frases sueltas (frases/*.json)
# Lo que no sigue ningún patrón: [{"archivo": "blog/x.html", "viejo": "…", "nuevo": "…"}, …].
# Se sustituyen todas las apariciones (la misma frase suele estar en el cuerpo, en la descripción y en el JSON-LD).
ENT = {'€': '&euro;', 'á': '&aacute;', 'é': '&eacute;', 'í': '&iacute;', 'ó': '&oacute;', 'ú': '&uacute;', 'ñ': '&ntilde;', 'ü': '&uuml;',
       'Á': '&Aacute;', 'É': '&Eacute;', 'Í': '&Iacute;', 'Ó': '&Oacute;', 'Ú': '&Uacute;', 'Ñ': '&Ntilde;', '¿': '&iquest;', '¡': '&iexcl;',
       '«': '&laquo;', '»': '&raquo;', '\u00a0': '&nbsp;'}
_PATRONES = {}


def _patron(texto):
    """El texto como expresión regular: cualquier tramo de espacios vale por otro, y «€» o «ó» valen también como &euro; u &oacute;."""
    if texto not in _PATRONES:
        out = []
        for parte in re.split(r'(\s+)', texto):
            if not parte:
                continue
            if parte.isspace():
                out.append(r'\s+')
            else:
                out.append(''.join('(?:%s|%s)' % (re.escape(c), ENT[c]) if c in ENT else re.escape(c) for c in parte))
        _PATRONES[texto] = re.compile(''.join(out))
    return _PATRONES[texto]


def sustituye(h, viejo, nuevo):
    """Cambia todas las apariciones de «viejo» por «nuevo». Si el trozo de página escribe con entidades (&euro;, &oacute;), «nuevo» también."""
    if not viejo:
        return h, 0

    def pon(m):
        # manda cómo está escrito el propio trozo; si no da pistas, lo que lo rodea
        for trozo in (m.group(0), h[max(0, m.start() - 400):m.end() + 400]):
            con = sum(trozo.count(e) for e in ENT.values() if e != '&nbsp;')
            sin = sum(trozo.count(c) for c in ENT if c != '\u00a0')
            if con != sin:
                break
        return ''.join(ENT.get(c, c) for c in nuevo) if con > sin else nuevo
    return _patron(viejo).subn(pon, h)


def ya_esta(h, nuevo):
    return bool(_patron(nuevo).search(h)) if nuevo else True


def cargar_frases():
    por = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(AQUI, 'frases', '*.json'))):
        for x in json.load(open(f, encoding='utf-8')):
            if x['viejo'] and x['viejo'] != x['nuevo'] and not _patron(x['viejo']).search(x['nuevo']):
                por[x['archivo']].append((x['viejo'], x['nuevo']))
    return por


FRASES = cargar_frases()


def indice_blog(h, netos, cont):
    """Las tarjetas de blog/index.html repiten el ROI neto de cada artículo: se cambia por el recalculado."""
    def tarjeta(m):
        blk = m.group(0)
        for viejo, nuevo in netos.get(m.group(1), []):
            blk, n = re.subn(r'(?<![\d.,])' + re.escape(viejo) + r'(?![\d]|[.,]\d)', nuevo, blk)
            if n:
                cont['índice del blog: ROI neto de la tarjeta, igual que la tabla recalculada'] += n
        return blk
    return re.sub(r'<a href="/blog/([^"]+)" class="blog-card".*?</a>', tarjeta, h, flags=re.S)


# ---------------------------------------------------------------- motor
LD = re.compile(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)


def ld_validos(h):
    ok = 0
    for m in LD.finditer(h):
        try:
            json.loads(m.group(2)); ok += 1
        except Exception:
            pass
    return ok


def es_redireccion(h):
    return bool(re.search(r'<meta[^>]+http-equiv=["\']?refresh', h, re.I)) or 'name="zenia-fusionada"' in h


def transformar(ruta, h, cont=None, notas=None):
    """HTML (o fuente de un generador) con los precios nuevos. Devuelve (html, contador)."""
    cont = collections.Counter() if cont is None else cont
    notas = [] if notas is None else notas
    if ruta.endswith('.html') and es_redireccion(h):
        return h, cont
    # los bloques de la capa (<!--zx:…-->) se rehacen solos: aquí no se tocan
    trozos = re.split(r'(<!--zx:([a-z0-9-]+)-->.*?<!--/zx:\2-->)', h, flags=re.S)
    out = []
    k = 0
    while k < len(trozos):
        frag = trozos[k]
        for nombre, pat, sust in R:
            frag, n = pat.subn(sust, frag)
            if n:
                cont[nombre] += n
        blog = ruta.startswith('blog/') or '/blog/' in ruta
        if blog:
            c1 = collections.Counter(); n1 = []
            frag = re.sub(r'<table\b.*?</table>', lambda m: tabla_roi(m.group(0), c1, n1, ruta), frag, flags=re.S)
            cont.update({a: b for a, b in c1.items() if not a.startswith('tabla ROI sin tocar')})
            notas.extend(x for x in n1 if not isinstance(x, str))
            frag = pasos_blog(frag, cont)
        frag = genericas(frag, cont)
        for viejo, nuevo in FRASES.get(ruta, ()):
            frag, n = sustituye(frag, viejo, nuevo)
            if n:
                cont['frases sueltas (frases/*.json)'] += n
        if blog:
            # las tablas que el patrón no cuadra y que tampoco arregla una frase suelta: esas sí se quedan como estaban
            c2 = collections.Counter(); n2 = []
            for m in re.finditer(r'<table\b.*?</table>', frag, re.S):
                tabla_roi(m.group(0), c2, n2, ruta)
            cont.update({a: b for a, b in c2.items() if a.startswith('tabla ROI sin tocar')})
            notas.extend(x for x in n2 if isinstance(x, str))
        out.append(frag)
        if k + 1 < len(trozos):
            out.append(trozos[k + 1])       # el bloque zx, tal cual
        k += 3
    return ''.join(out), cont


def archivos(raiz):
    pats = ('*.html', 'es/*.html', 'en/*.html', 'blog/*.html', 'cases/*.html')
    return sorted(set(sum((glob.glob(os.path.join(raiz, p)) for p in pats), [])))


def main(args):
    raiz = args[0] if args and not args[0].startswith('--') else '.'
    ensayo = '--ensayo' in args
    cont = collections.Counter(); notas = []; tocados = []; rotos = []
    lista = archivos(raiz)
    lista.sort(key=lambda f: f.replace(os.sep, '/').endswith('blog/index.html'))     # el índice del blog, el último
    for f in lista:
        rel = os.path.relpath(f, raiz).replace(os.sep, '/')
        with open(f, encoding='utf-8') as fh:
            h = fh.read()
        n, _ = transformar(rel, h, cont, notas)
        if rel == 'blog/index.html':
            netos = collections.defaultdict(list)
            for x in notas:
                if isinstance(x, tuple):
                    netos[os.path.basename(x[1])] += list(zip(x[2], x[3]))
            n = indice_blog(n, netos, cont)
        if n == h:
            continue
        if ld_validos(n) < ld_validos(h):
            rotos.append(rel)       # una sustitución rompería un JSON-LD: el archivo se deja como estaba
            continue
        tocados.append(rel)
        if not ensayo:
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(n)
    cont.pop('__netos__', None)
    print(('ENSAYO, no se ha escrito nada. ' if ensayo else '') + f'archivos {"que cambiarían" if ensayo else "cambiados"}: {len(tocados)}')
    por = collections.Counter(t.split('/')[0] if '/' in t else '(raíz)' for t in tocados)
    print('  por carpeta:', ', '.join(f'{k} {v}' for k, v in sorted(por.items())))
    for k, v in sorted(cont.items(), key=lambda x: (-x[1], x[0])):
        print(f'  {v:6d}  {k}')
    sin = [x for x in notas if isinstance(x, str)]
    if sin:
        print(f'tablas de ROI que no cuadran y se quedan como estaban ({len(sin)}):')
        for x in sin:
            print('  ' + x)
    if rotos:
        print('NO ESCRITOS porque el cambio rompía un JSON-LD:', ', '.join(rotos))
    return 1 if rotos else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
