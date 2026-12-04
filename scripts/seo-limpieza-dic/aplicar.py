#!/usr/bin/env python3
"""ZENIA, limpieza SEO de diciembre de 2026: fusiones de páginas que compiten entre sí y
páginas por ciudad fuera del índice.

Origen: diagnóstico del 3-dic-2026 (04 Marketing y contenido/diagnostico-seo-2026-12-03.md).
El 61 % de las impresiones humanas cae en búsquedas donde compiten 2 o más URLs nuestras, y la
matriz programática crm-{vertical}-{ciudad} tiene más de 300 páginas sin una sola impresión en
90 días (plantillas con la ciudad cambiada).

Qué hace (idempotente: se puede volver a correr y no cambia nada si ya está aplicado):

  1. FUSIONES (lista GRUPOS de abajo). En cada grupo la ganadora es la de más clics e impresiones
     humanas en 90 días y mejor posición (Search Console, 4-sep a 2-dic-2026).
     - La ganadora recibe una sección breve con lo útil y propio de las perdedoras.
     - Cada perdedora pasa a ser una página mínima: canonical a la ganadora + meta refresh 0
       (GitHub Pages no tiene 301; Google trata el refresh 0 como redirección permanente) +
       enlace visible. Sin noindex: con noindex no se traspasa la señal.
     - Las perdedoras salen del sitemap y de blog/index.html, y todos los enlaces internos que
       apuntaban a ellas pasan a apuntar a la ganadora.
  2. NOINDEX de páginas por ciudad (lista en noindex.txt, junto a este script): las que no han
     tenido ninguna impresión en 90 días y nunca trajeron un lead (~/.leads-notifier). Llevan
     <meta name="robots" content="noindex, follow"> y salen del sitemap. No se borra nada.
     La lista se recalcula con --calcular (necesita la cuenta de servicio de Search Console).
  3. Escribe seo/excluidas.txt: el registro que leen los robots (capa de conversión, seo-guard,
     bucle striking, rutina del blog) para no volver a meter estas URL en el sitemap, no
     reescribir las redirecciones y no enlazarlas.
  4. Comprueba: sitemap XML válido, ninguna URL del sitemap con noindex o refresh, ningún enlace
     interno a una perdedora, ganadoras con canonical a sí mismas.

No toca las carpetas de otros trabajos en curso (PROTEGIDAS): si alguna enlaza a una perdedora,
lo lista para corregirlo a mano.

Uso:
  python3 scripts/seo-limpieza-dic/aplicar.py [RAÍZ] [--ensayo]   # --ensayo: solo lista
  python3 scripts/seo-limpieza-dic/aplicar.py [RAÍZ] --calcular   # rehace noindex.txt (GSC + leads)
  python3 scripts/seo-limpieza-dic/aplicar.py [RAÍZ] --comprobar  # solo las comprobaciones
"""
import datetime
import glob
import html as hm
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

BASE = 'https://zeniapartners.com'
DIR = os.path.dirname(os.path.abspath(__file__))
NOINDEX_TXT = os.path.join(DIR, 'noindex.txt')
EXCLUIDAS = 'seo/excluidas.txt'
FECHA = '2026-12-03'          # lastmod de las ganadoras (solo sube, nunca baja)
MARCA_STUB = 'name="zenia-fusionada"'

# Trabajo de otros en paralelo (se comprueba y se avisa, pero no se edita).
OTRO_TRABAJO = ('es/compraventas/', 'es/academias/', 'es/autoescuelas/', 'es/talleres/', 'es/clinicas/',
                'es/index.html')
# Además, informes, borradores y páginas de outreach (noindex): ni se editan ni se comprueban.
PROTEGIDAS = OTRO_TRABAJO + ('scripts/', 'posts/', 'reports/', 'v/', 'demo/', 'backend/',
                             'node_modules/', '.git/', '.github/', '_ig-assets/', 'ts-preview/', 'ts-beta/')

# ---------------------------------------------------------------------------------------------
# Grupos. Datos de 90 días (clics / impresiones / posición) en el comentario de cada uno.
# ---------------------------------------------------------------------------------------------
GRUPOS = [
    {
        'id': 'fidelizacion',
        # 115/540/8,1 · 68/209/10,7 · 31/90/8,6 · 31/52/7,7 (clics casi todos con CTR anómalo)
        'ganadora': 'blog/fidelizar-clientes-whatsapp.html',
        'perdedoras': ['blog/fideliza-clientes-con-whatsapp.html',
                       'blog/programa-de-fidelizacion-whatsapp.html',
                       'blog/programas-de-fidelizacion-con-whatsapp.html'],
        'seccion': '''
    <h2>¿Cuánto cuesta y para quién no tiene sentido?</h2>
    <p>El coste de un programa de fidelización por WhatsApp tiene tres capas, y conviene sumarlas antes de contratar nada:</p>
    <ul>
      <li><strong>Software (CRM y plataforma de WhatsApp).</strong> En Zenia Partners, el agente de WhatsApp cuesta 390 € de puesta en marcha y 149 € al mes para una sede, y la Oficina de IA, con hasta cuatro agentes, 1.490 € y 349 € al mes (diciembre de 2026, sin IVA, con el primer mes de cuota gratis). Herramientas como Wati, Clientify o 360dialog van de 50 a 400 €/mes según volumen y número de usuarios (octubre de 2026).</li>
      <li><strong>Mensajes de Meta.</strong> La API cobra aparte las plantillas según su categoría (utilidad para recordatorios y confirmaciones, marketing para promociones), con precios públicos por país. Un negocio con unos 2.000 clientes y los flujos de esta guía activos suele gastar entre 60 y 180 €/mes.</li>
      <li><strong>Implantación.</strong> Lo que más tiempo come es limpiar la base de clientes y conectar el TPV o la tienda online para que cada compra sume sola en el CRM. Si cada venta hay que anotarla a mano, el programa muere en pocas semanas.</li>
    </ul>
    <p>No compensa si tus clientes compran una vez cada varios años (un coche, una reforma integral), si atiendes a menos de 30 clientes al mes o si en caja no se registra quién compra qué. Con menos de 300 clientes activos, la app gratuita de WhatsApp Business y una hoja de cálculo te llevan lejos; la API con CRM se justifica cuando varias personas contestan mensajes o ya pierdes el rastro entre canales. En sectores regulados (salud, finanzas, seguros) hace falta un consentimiento explícito antes de enviar promociones.</p>
''',
    },
    {
        'id': 'mensajes-masivos',
        # 28/676/7,6 frente al post publicado el 3-dic, sin datos todavía
        'ganadora': 'blog/mensajes-masivos-whatsapp-business.html',
        'perdedoras': ['blog/mensajes-masivos-por-whatsapp-business-api.html'],
        'seccion': '''
    <h2>¿Qué campañas masivas funcionan mejor por la API?</h2>
    <p>Las que parten de un hecho concreto y reciente del cliente:</p>
    <ul>
      <li><strong>Recordatorios y confirmaciones</strong> (categoría utilidad): citas, reservas, renovaciones. Son las más baratas y las que menos quejas generan.</li>
      <li><strong>Reactivación de clientes inactivos</strong> con un motivo claro: un servicio que caduca o una novedad que les afecta.</li>
      <li><strong>Lanzamientos a quien ya compró</strong>, segmentados por producto o historial.</li>
      <li><strong>Campañas de temporada</strong> a tu propia base, como las de Navidad en hostelería.</li>
    </ul>
    <p>Lo que peor funciona es mandar la misma plantilla a toda la base sin segmentar. Dos detalles que evitan bloqueos y se olvidan a menudo: incluir siempre una salida visible («Responde BAJA para no recibir más») y no dejar sin contestar a quien responde a la campaña. Con un agente de IA que contesta en menos de un minuto, ese riesgo baja mucho.</p>
''',
    },
    {
        'id': 'licencias-zoho',
        # 0/1.722/18,0 · 0/1.433/16,0 · 0/1.520/15,3 · 0/853/26,5 · 0/469/24,8
        'ganadora': 'blog/licencias-zoho-por-transferencia.html',
        'perdedoras': ['blog/licencias-zoho-por-transferencia-bancaria.html',
                       'blog/licencias-zoho-tarjeta-debito.html',
                       'blog/licencias-zoho-tarjeta-mercado-libre.html',
                       'blog/licencias-zoho-con-criptomonedas.html'],
        'seccion': '''
    <h2>¿Y si quiero pagar con débito, con una tarjeta de Latinoamérica o con criptomonedas?</h2>
    <ul>
      <li><strong>Tarjeta de débito.</strong> El checkout de Zoho acepta débito Visa o Mastercard si el banco tiene activada la autenticación 3-D Secure y los pagos internacionales. Donde más falla es en las renovaciones recurrentes y con tarjetas prepago o de límite bajo; para equipos que crecen, la transferencia a través de un partner evita cargos rechazados.</li>
      <li><strong>Tarjeta Mercado Libre u otros medios locales.</strong> Zoho no acepta Mercado Pago para cobrar sus propias licencias (sí permite que tú cobres a tus clientes con Mercado Pago dentro de algunas de sus apps). En México existe la entidad local, que factura en pesos con RFC y CFDI; en el resto de países la vía práctica es PayPal o un partner que facture en moneda local.</li>
      <li><strong>Criptomonedas.</strong> Zoho no acepta cripto de forma directa. Un partner autorizado puede cobrarte en stablecoins (USDT o USDC, mejor que BTC o ETH por la volatilidad) y pagar él a Zoho por la vía tradicional, con factura con IVA. Comprueba siempre la red (ERC20 o TRC20) y confirma la dirección por un segundo canal antes de enviar.</li>
    </ul>
    <p>Si ya pagas con tarjeta y quieres pasar a transferencia, Zoho permite traspasar la facturación a un partner sin perder datos ni licencias: el partner abre la solicitud y el superadministrador de tu organización la confirma por correo.</p>
''',
    },
    {
        'id': 'postventa-automocion',
        # 1/212/9,7 · 0/42/17,1 · 1/104/28,5 · 0/215/12,8 · 0/79/15,9
        'ganadora': 'blog/agente-ia-talleres-automocion-postventa.html',
        'perdedoras': ['blog/agente-ia-postventa-automocion.html',
                       'blog/agente-ia-para-talleres-de-coches.html',
                       'blog/agente-ia-para-talleres-mecanicos.html',
                       'blog/automatizar-postventa-concesionario-coches.html'],
        'seccion': '''
    <h2>Qué automatizar primero en la postventa (y qué no)</h2>
    <p>En talleres y concesionarios, el orden que más rinde suele ser este:</p>
    <ol>
      <li><strong>Recordatorio de mantenimiento e ITV.</strong> El agente consulta en el DMS la última visita y la fecha de la ITV y propone dos huecos concretos por WhatsApp; si el cliente elige uno, la cita queda abierta.</li>
      <li><strong>Citas en lenguaje natural.</strong> «Me hace un ruido al frenar, ¿lo podéis mirar esta semana?»: el agente clasifica la intervención, propone hora y avisa a recepción.</li>
      <li><strong>Aprobación de presupuestos adicionales</strong> durante la reparación, con la explicación del mecánico.</li>
      <li><strong>Encuesta tras la entrega y petición de reseña.</strong></li>
      <li><strong>Campañas de revisión y llamadas a taller</strong> a la base de clientes.</li>
    </ol>
    <p>Lo que no conviene automatizar: el diagnóstico técnico y el presupuesto detallado (los redacta siempre el asesor o el jefe de taller; el agente solo los lleva y recoge el sí), los siniestros con la aseguradora y la conversación de recompra o retoma, que debe llevar un comercial aunque la IA detecte el momento.</p>
    <p>Para medir el resultado, apunta la línea base la primera semana: tiempo de primera respuesta, citas que se cumplen, clientes que vuelven antes de 14 meses, presupuestos adicionales aprobados y horas del asesor dedicadas a dar citas. Si tienes un taller y quieres verlo con tu propio caso, mira <a href="/es/talleres/">el agente de IA para talleres</a>.</p>
''',
    },
    {
        'id': 'restaurantes-agente',
        # «chatbot / agente de IA para restaurantes»: 2/1.942/15,2 frente a 0/157/12,1 · 0/157/6,4 · 0/13/6,5
        'ganadora': 'blog/chatbot-whatsapp-restaurantes.html',
        'perdedoras': ['blog/chatbot-para-restaurantes.html',
                       'blog/inteligencia-artificial-para-restaurantes-whatsapp.html',
                       'blog/agente-ia-para-restaurantes.html'],
        'seccion': '''
    <h2>Integraciones y cómo elegir proveedor</h2>
    <p>El agente de IA es la capa que conversa; la rentabilidad sale de lo que tiene conectado detrás. Si no puede consultar la disponibilidad ni anotar la reserva, es un formulario con otra cara.</p>
    <ul>
      <li><strong>Sistema de reservas</strong> (CoverManager, TheFork u otro): la consulta de huecos debe hacerse en tiempo real por API. Si depende de sincronizaciones cada 15 minutos, habrá dobles reservas. Si tu volumen llega por TheFork, el agente lo respeta; si quieres pagar menos comisión, empuja las reservas directas a tu WhatsApp.</li>
      <li><strong>TPV</strong>: permite saber quién vino, qué consumió y cuánto gastó, para personalizar campañas y medir el retorno.</li>
      <li><strong>CRM</strong>: sin ficha por cliente no hay reactivación de inactivos, ni personalización por historial, ni forma de saber cuánto vale un cliente a lo largo del tiempo.</li>
      <li><strong>Otros</strong>: Google Business Profile para pedir la reseña en el momento justo, y una pasarela de pago (Stripe o Redsys) para cobrar señal en grupos grandes o menús degustación.</li>
    </ul>
    <p>Antes de firmar, comprueba seis cosas: que responda rápido en hora punta (un viernes a las 21:00 atiende decenas de chats a la vez, y si tarda más de unos segundos el cliente se cansa); que sepa cuándo no sabe algo y pase la conversación al equipo, sobre todo en alérgenos, precios y disponibilidad; que consulte tu sistema de reservas en tiempo real; que hable con el tono de tu casa, entrenado con tus propios textos; que los datos de tus clientes sean tuyos y se puedan exportar en CSV cuando quieras; y quién responde si hay una incidencia un sábado por la noche.</p>
''',
    },
    {
        'id': 'restaurantes-crm',
        # «crm para restaurantes» (blog): 13/134/13,8 (clics con CTR anómalo) frente a 0/7/5,3 y sin impresiones.
        # Las páginas por ciudad y la landing /es/crm-restaurantes.html se quedan (tienen leads).
        'ganadora': 'blog/crm-para-restaurantes-con-whatsapp.html',
        'perdedoras': ['blog/crm-restaurantes-guia-completa.html',
                       'blog/crm-para-restaurantes-espana-2026.html'],
        'seccion': '''
    <h2>¿Qué CRM según tu tipo de restaurante, y qué medir?</h2>
    <ul>
      <li><strong>Casual y bistró de barrio (40-90 cubiertos)</strong>: reservas desde varios canales, recordatorios, lista de espera y reseñas de Google. No necesitas IA avanzada, sino algo robusto y a buen precio.</li>
      <li><strong>Restaurante premium</strong>: ficha de cliente completa con histórico, tarjeta de garantía para reducir no-shows, programa VIP y un agente de IA que resuelva dudas complejas en varios idiomas.</li>
      <li><strong>Alto volumen y rotación</strong> (cervecerías, brasseries): lista de espera con avisos por WhatsApp, ocupación por turno en tiempo real y tiempos de rotación.</li>
    </ul>
    <p>Los indicadores que deberías ver en el panel desde la primera semana: tasa de no-shows, ticket medio por comensal, frecuencia de visita por cliente, ocupación por turno, porcentaje de consultas de WhatsApp o Instagram que acaban en reserva, cancelaciones recolocadas desde la lista de espera y NPS tras la visita. Y dos errores que vemos a menudo: comprar un CRM genérico que no entiende de cubiertos, turnos ni temporadas, y esperar resultados el primer mes (los primeros 30 días son de alimentar datos; el efecto llega a partir del segundo).</p>
''',
    },
    {
        'id': 'clinicas-estetica',
        # 5/768/26,5 · 1/212/11,5 · 0/289/17,3 · 0/146/15,5. Medicina estética y centros de estética
        # se quedan: en agosto se les dio un ángulo propio (consolidar_canibalizacion.py).
        'ganadora': 'blog/agente-ia-para-clinicas-esteticas.html',
        'perdedoras': ['blog/agente-ia-para-clinicas-de-estetica.html',
                       'blog/desarrollo-agente-ia-clinicas-de-estetica.html',
                       'blog/asistente-ia-para-clinicas-de-estetica.html'],
        'seccion': '''
    <h2>Integraciones y precio de un agente de IA para clínicas de estética</h2>
    <p>La mayor parte del trabajo de un proyecto así está en las integraciones, no en el modelo de IA. Tres reglas que marcan la diferencia:</p>
    <ul>
      <li><strong>Software de gestión de la clínica</strong> (Flowww, Zenoti, GoCoco, Nubimed o uno propio): el agente lee y escribe por API o webhook sin duplicar leads ni citas. Si el programa no tiene API, se monta una sincronización controlada.</li>
      <li><strong>Agenda</strong>: el agente nunca es el único que reserva. Los profesionales mantienen su calendario y el agente escribe sobre él sin pisar huecos.</li>
      <li><strong>Fechas y precios, siempre desde la base de datos</strong>: el agente redacta, pero no inventa un precio ni una hora.</li>
    </ul>
    <p>Precios de Zenia Partners (diciembre de 2026, sin IVA): el agente de WhatsApp cuesta 390 € de puesta en marcha y 149 € al mes para una sede (590 € y 199 € al mes con dos o tres sedes). La Oficina de IA, con hasta cuatro agentes conectados a la clínica (WhatsApp, agenda, seguimiento comercial y memoria de cada paciente), 1.490 € y 349 € al mes. El primer mes de cuota es gratis y el compromiso mínimo es de tres meses.</p>
''',
    },
    {
        'id': 'carta-digital',
        # 1/1.695/19,9 · 0/57/42,9 · 0/40/64,3
        'ganadora': 'blog/carta-digital-qr-restaurante.html',
        'perdedoras': ['blog/carta-digital-para-restaurantes.html',
                       'blog/carta-digital-restaurante-formatos-coste.html'],
        'seccion': '''
    <h2>Qué tiene que cumplir una carta digital en España</h2>
    <ul>
      <li><strong>Alérgenos</strong>: el Real Decreto 126/2015 y el Reglamento (UE) 1169/2011 obligan a informar de los catorce alérgenos de cada plato. En digital, con un icono por plato y un panel que se pueda ampliar, nunca escondido al pie.</li>
      <li><strong>Precio final</strong> con IVA incluido, y cualquier suplemento (por ejemplo, el de terraza) visible antes de pedir.</li>
      <li><strong>Idioma</strong>: en Cataluña la carta debe estar al menos en catalán; en zonas turísticas, el inglés es casi obligatorio en la práctica.</li>
      <li><strong>Datos personales</strong>: si la carta pide teléfono o correo (para enviar el ticket o para fidelizar), hay que informar y recoger el consentimiento según el RGPD.</li>
    </ul>
''',
    },
    {
        'id': 'whatsapp-business-restaurantes',
        # 0/77/12,7 frente a 0/69/6,1 (esta última por una consulta ajena: «mejores bsp ... méxico»)
        'ganadora': 'blog/guia-whatsapp-business-restaurantes.html',
        'perdedoras': ['blog/whatsapp-business-para-restaurantes-guia.html'],
        'seccion': '''
    <h2>Checklist antes de pasar a la API de WhatsApp Business</h2>
    <ul>
      <li>Número de teléfono dedicado, o decisión clara de migrar el actual (durante la migración pierdes el uso en la app).</li>
      <li>Acceso a Meta Business Manager con un administrador verificado del restaurante.</li>
      <li>Documentación mercantil al día (CIF y modelo 036 o 037 en España) para verificar el negocio.</li>
      <li>Inventario del sistema de reservas y del TPV, con la documentación de su API si la tienen.</li>
      <li>Consentimiento de tu base de clientes, aunque sea básico, para poder enviar plantillas de marketing.</li>
    </ul>
    <p>Y un aviso: no uses las listas de difusión de la app para mandar promociones a contactos que no te han dado permiso. Basta con que varios lo marquen como spam para que Meta restrinja el número durante días.</p>
''',
    },
    {
        'id': 'software-restaurantes',
        # 0/218/13,7 frente a 0/31/11,3 (publicado el 19-nov, misma búsqueda)
        'ganadora': 'blog/software-para-restaurantes-2026.html',
        'perdedoras': ['blog/software-gestion-restaurante-hosteleria-2026.html'],
        'seccion': '''
    <h2>Señales de que tu software se te ha quedado corto</h2>
    <ul>
      <li>El WhatsApp del local acumula más de 20 mensajes al día sin responder, o se contestan al día siguiente.</li>
      <li>Los no-shows pasan del 10 % y no hay recordatorios ni depósito.</li>
      <li>La base de clientes está «en la cabeza del encargado»: sin ficha, sin historial, sin segmentar.</li>
      <li>Dependes por completo de Google y de una plataforma de reservas para captar, sin un canal propio que fidelice.</li>
      <li>No sabes qué parte de las reservas llega por Instagram, WhatsApp, teléfono o web.</li>
    </ul>
    <p>Si te reconoces en varias, no hace falta cambiar de TPV: suele bastar con añadir una capa de cliente (CRM) y un agente de IA conectados al software que ya tienes.</p>
''',
    },
]

# Párrafos de las ganadoras que solo existían para mandar al lector a una perdedora: se reescriben
# a mano (texto exacto -> texto nuevo). El resto de enlaces de una ganadora a sus perdedoras se
# resuelve solo (ver reescribir_enlaces).
EDICIONES_GANADORAS = {
    'blog/fidelizar-clientes-whatsapp.html': [(
        '<p class="pillar-callout"><strong>Lee también:</strong> La fidelización por WhatsApp es solo una pieza del sistema de retención. Si quieres pasar a las jugadas tácticas, lee <a href="/blog/fideliza-clientes-con-whatsapp.html">fideliza clientes con WhatsApp</a>, nuestro playbook con las cuatro automatizaciones concretas. También están disponibles <a href="/blog/programas-de-fidelizacion-con-whatsapp.html">programas de fidelización con WhatsApp</a> (comparativa de los cuatro formatos: puntos, niveles, VIP y referidos), <a href="/blog/programa-de-fidelizacion-whatsapp.html">programa de fidelización por WhatsApp</a>, <a href="/blog/retencion-socios-gimnasio-estrategias.html">',
        '<p class="pillar-callout"><strong>Lee también:</strong> La fidelización por WhatsApp es solo una pieza del sistema de retención. Para llevarla al día a día, mira las <a href="/blog/retencion-socios-gimnasio-estrategias.html">',
    )],
    'blog/mensajes-masivos-whatsapp-business.html': [(
        '    <p>Si buscas el detalle técnico del envío, los costes por plantilla y los errores de la Cloud API, lo tienes en nuestra guía de <a href="/blog/mensajes-masivos-por-whatsapp-business-api.html">mensajes masivos por WhatsApp Business API</a>.</p>\n\n',
        '',
    )],
    'blog/agente-ia-talleres-automocion-postventa.html': [(
        '<p class="pillar-callout"><strong>Lee también:</strong> Si quieres la visión general del taller (no solo postventa), lee la <a href="/blog/agente-ia-para-talleres-mecanicos.html">guía del agente IA para talleres mecánicos</a> y la <a href="/blog/agente-ia-para-talleres-de-coches.html">guía del agente IA para talleres de coches</a>.</p>',
        '<p class="pillar-callout"><strong>Lee también:</strong> Si tienes un taller de motos, la guía específica es la del <a href="/blog/agente-ia-para-talleres-de-motos.html">agente de IA para talleres de motos</a>; si eres concesionario, la del <a href="/blog/agente-ia-para-concesionarios.html">agente de IA para concesionarios</a>.</p>',
    )],
    'blog/chatbot-whatsapp-restaurantes.html': [(
        'revisa nuestra <a href="/blog/crm-para-restaurantes-espana-2026.html">guía pillar CRM para restaurantes España 2026</a>.</p>',
        'revisa nuestra <a href="/blog/crm-para-restaurantes-con-whatsapp.html">guía de CRM para restaurantes con WhatsApp</a>.</p>',
    ), (
        '<p><strong>Sigue leyendo:</strong> guía práctica de <a href="/blog/inteligencia-artificial-para-restaurantes-whatsapp.html">inteligencia artificial restaurante WhatsApp</a> con los cinco casos de uso que hoy generan retorno medible en el sector.</p>',
        '',
    )],
    'blog/agente-ia-para-clinicas-esteticas.html': [(
        '</a>. Y si buscas específicamente cómo funciona el <a href="/blog/asistente-ia-para-clinicas-de-estetica.html">asistente IA clínicas de estética</a> como capa conversacional del sistema, tienes la guía dedicada.</p>',
        '</a>.</p>',
    )],
    'blog/carta-digital-qr-restaurante.html': [(
        'Lee la <a href="/blog/crm-para-restaurantes-espana-2026.html">guía pillar CRM para restaurantes España 2026</a>, o compara los cuatro formatos (QR, tablet, app y WhatsApp integrado) en la guía general de <a href="/blog/carta-digital-restaurante-formatos-coste.html">carta digital restaurante: formatos, coste y legalidad 2026</a>.</p>',
        'Lee la <a href="/blog/crm-para-restaurantes-con-whatsapp.html">guía de CRM para restaurantes con WhatsApp</a>.</p>',
    )],
}

# Páginas por ciudad candidatas a noindex (--calcular)
CIUDADES = ('a-coruna|alicante|barcelona|bilbao|bogota|buenos-aires|cali|cartagena|cdmx|granada|guadalajara|'
            'guayaquil|las-palmas|lima|madrid|malaga|medellin|miami|monterrey|montevideo|murcia|palma|'
            'panama-city|quito|san-jose-cr|san-sebastian|santiago|sevilla|valencia|vigo|zaragoza')
PATRONES_CIUDAD = [
    rf'^es/crm-[a-z-]+-({CIUDADES})\.html$',            # matriz crm-{vertical}-{ciudad}
    rf'^es/crm-({CIUDADES})\.html$',                    # hubs de ciudad
    r'^es/contabilidad-ia-importadora-[a-z-]+\.html$',  # contabilidad por ciudad
    r'^en/ai-bookkeeping-importer-[a-z-]+\.html$',      # bookkeeping por ciudad (EN)
    rf'^blog/mejor-crm-para-[a-z-]+-en-({CIUDADES})\.html$',
    rf'^blog/automatizacion-para-[a-z-]+-(en-)?({CIUDADES})\.html$',
]
DIAS_MIN_EDAD = 45   # una página más nueva aún no ha tenido tiempo de imprimir: no se toca


# ---------------------------------------------------------------------------------------------
def protegida(rel):
    return rel.startswith(PROTEGIDAS)


def leer(f):
    with open(f, encoding='utf-8') as fh:
        return fh.read()


def texto(frag):
    return re.sub(r'\s+', ' ', hm.unescape(re.sub(r'<[^>]+>', ' ', frag))).strip()


def url(rel):
    return f'{BASE}/{rel}'


def cargar_noindex():
    if not os.path.exists(NOINDEX_TXT):
        return []
    return [l.split()[0] for l in open(NOINDEX_TXT, encoding='utf-8')
            if l.strip() and not l.startswith('#')]


def perdedoras_map():
    return {p: g['ganadora'] for g in GRUPOS for p in g['perdedoras']}


# ------------------------------------------------------------------------------- fusiones
def stub(perdedora, ganadora, h_ganadora, h_perdedora):
    m = re.search(r'<html[^>]*\blang="([a-zA-Z-]+)"', h_perdedora)
    lang = m.group(1) if m else 'es'
    t = re.search(r'<title>(.*?)</title>', h_ganadora, re.S)
    titulo = re.sub(r'\s*\|\s*ZENIA\s*$', '', texto(t.group(1))) if t else ganadora
    destino = url(ganadora)
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="zenia-fusionada" content="/{ganadora}">
<title>{hm.escape(titulo)} | ZENIA</title>
<link rel="canonical" href="{destino}">
<meta http-equiv="refresh" content="0; url={destino}">
<script>location.replace("/{ganadora}" + location.hash);</script>
</head>
<body style="font-family:system-ui,sans-serif;max-width:640px;margin:15vh auto;padding:0 20px;line-height:1.6">
<!-- Fusionada el {FECHA} con /{ganadora} (scripts/seo-limpieza-dic/aplicar.py). El contenido anterior está en el historial de git. -->
<p>Esta guía se ha unido a otra más completa: <a href="/{ganadora}">{hm.escape(titulo)}</a>.</p>
</body>
</html>
'''


def insertar_seccion(h, gid, seccion):
    marca = f'<!--fusion:{gid}-->'
    if marca in h:
        return h
    c = h.find('class="blog-content"')
    fin = h.find('class="blog-cta"', c if c != -1 else 0)
    if c == -1 or fin == -1:
        raise SystemExit(f'sin blog-content o blog-cta en la ganadora del grupo {gid}')
    h2s = [m for m in re.finditer(r'<h2\b[^>]*>(.*?)</h2>', h[c:fin], re.S)]
    faq = [m for m in h2s if re.search(r'preguntas frecuentes|faq', texto(m.group(1)), re.I)]
    if faq:
        pos = c + faq[0].start()
    elif len(h2s) >= 3:
        pos = c + h2s[-1].start()   # antes del cierre («El futuro...», «El coste de...»)
    else:
        pos = h.rfind('<div', 0, fin)
    pos = h.rfind('\n', 0, pos) + 1
    bloque = f'{marca}{seccion.rstrip()}\n<!--/fusion:{gid}-->\n'
    return h[:pos] + bloque + h[pos:]


# ------------------------------------------------------------------------------- noindex
def poner_noindex(h):
    nuevo = '<meta name="robots" content="noindex, follow">'
    if nuevo in h:
        return h
    if re.search(r'<meta\s+name="robots"[^>]*>', h):
        return re.sub(r'<meta\s+name="robots"[^>]*>', nuevo, h, count=1)
    return re.sub(r'(<meta charset="[^"]*">)', r'\1\n' + nuevo, h, count=1)


# ------------------------------------------------------------------------------- enlaces
def reescribir_enlaces(rel, h, mapa):
    """Enlaces a perdedoras -> ganadora. En la propia ganadora, el enlace se quita (queda el texto)."""
    o = h
    for viejo, nuevo in EDICIONES_GANADORAS.get(rel, []):
        h = h.replace(viejo, nuevo)
    if rel == 'blog/index.html':
        for p in mapa:
            h = re.sub(r'\n?[ \t]*<a href="/' + re.escape(p) + r'" class="blog-card"[^>]*>.*?</a>[ \t]*\n?', '\n', h, flags=re.S)
    for p, g in mapa.items():
        rp = re.escape(p)
        # hreflang hacia una redirección: fuera
        h = re.sub(r'[ \t]*<link rel="alternate" hreflang="[^"]*" href="' + re.escape(url(p)) + r'"\s*/?>\n?', '', h)
        if rel == g:
            # en la ganadora, un enlace a su perdedora sería un enlace a sí misma: en las tarjetas de
            # «relacionados» se quita entero; en el texto se deja solo el texto
            href = r'href="(?:' + re.escape(BASE) + r')?/' + rp + r'(?:#[^"]*)?"'
            h = re.sub(r'<div class="blog-related"[^>]*>.*?</div>',
                       lambda m: re.sub(r'\s*<a\b[^>]*' + href + r'[^>]*>.*?</a>', '', m.group(0), flags=re.S),
                       h, flags=re.S)
            # botones tipo «Taller mecánico →» (llevan estilo propio): fuera enteros
            h = re.sub(r'\n?[ \t]*<a\b[^>]*' + href + r'[^>]*\bstyle="[^"]*"[^>]*>.*?</a>', '', h, flags=re.S)
            h = re.sub(r'<a\b[^>]*' + href + r'[^>]*>(.*?)</a>', r'\1', h, flags=re.S)
        h = re.sub(r'(["\'])/' + rp + r'(?=[#"\'?])', lambda m: m.group(1) + '/' + g, h)
        h = h.replace(url(p), url(g))
    if h != o:
        # bloques de «relacionados»: sin enlaces repetidos tras la sustitución
        def dedupe(m):
            vistos = set()
            partes = re.split(r'(\s*<a href="[^"]+"[^>]*>.*?</a>)', m.group(0), flags=re.S)
            res = []
            for parte in partes:
                mm = re.match(r'\s*<a href="([^"]+)"', parte)
                if mm:
                    if mm.group(1) in vistos or mm.group(1) == '/' + rel:
                        continue
                    vistos.add(mm.group(1))
                res.append(parte)
            return ''.join(res)
        h = re.sub(r'<div class="blog-related"[^>]*>.*?</div>', dedupe, h, flags=re.S)
    return h


def archivos_sitio(raiz):
    out = []
    for f in glob.glob(os.path.join(raiz, '**', '*.html'), recursive=True) + \
            [os.path.join(raiz, 'llms.txt'), os.path.join(raiz, 'llms-full.txt')]:
        rel = os.path.relpath(f, raiz).replace(os.sep, '/')
        if os.path.exists(f):
            out.append(rel)
    return sorted(set(out))


# ------------------------------------------------------------------------------- sitemap
def limpiar_sitemap(s, fuera, ganadoras):
    vistos = set()

    def bloque(m):
        loc = re.search(r'<loc>([^<]+)</loc>', m.group(0)).group(1).strip()
        if loc in fuera or loc in vistos:      # excluidas y entradas repetidas
            return ''
        vistos.add(loc)
        return m.group(0)
    s = re.sub(r'[ \t]*<url>\s*<loc>[^<]*</loc>.*?</url>[ \t]*\n?', bloque, s, flags=re.S)
    # hreflang de otras URL hacia una excluida (p. ej. la versión EN de una perdedora): fuera
    s = re.sub(r'[ \t]*<xhtml:link\b[^>]*href="([^"]+)"[^>]*/>[ \t]*\n?',
               lambda m: '' if m.group(1) in fuera else m.group(0), s)
    for g in ganadoras:
        s = re.sub(r'(<loc>' + re.escape(url(g)) + r'</loc>\s*<lastmod>)([^<]*)(</lastmod>)',
                   lambda m: m.group(1) + max(m.group(2), FECHA) + m.group(3), s)
    return s


def escribir_excluidas(mapa, noindex):
    lineas = [
        '# Páginas de zeniapartners.com que NO van en el sitemap ni se enlazan (limpieza SEO, 3-dic-2026).',
        '# Lo genera scripts/seo-limpieza-dic/aplicar.py: no lo edites a mano, cambia el script y vuelve a correrlo.',
        '# Lo leen los robots: capa de conversión, seo-guard (inject_ctas, gsc_striking) y la rutina del blog.',
        '#   fusionada  la página es una redirección a la ganadora (3.ª columna): no se reescribe ni se enlaza;',
        '#              para esa búsqueda se mejora la ganadora, no se crea otra página.',
        '#   noindex    página por ciudad sin impresiones en 90 días ni leads: fuera del sitemap.',
        '# Formato: ruta<TAB>tipo<TAB>destino',
    ]
    for p, g in sorted(mapa.items()):
        lineas.append(f'/{p}\tfusionada\t/{g}')
    for p in sorted(noindex):
        lineas.append(f'/{p}\tnoindex')
    return '\n'.join(lineas) + '\n'


# ------------------------------------------------------------------------------- comprobar
def comprobar(raiz):
    os.chdir(raiz)
    mapa = perdedoras_map()
    noindex = set(cargar_noindex())
    errores = []
    try:
        arbol = ET.parse('sitemap.xml')
    except ET.ParseError as e:
        return [f'sitemap.xml no es XML válido: {e}']
    ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    locs = [x.text.strip() for x in arbol.getroot().findall('s:url/s:loc', ns)]
    for loc in locs:
        rel = loc.replace(BASE + '/', '', 1)
        f = rel + 'index.html' if (rel.endswith('/') or rel == '') else rel
        if not os.path.exists(f):
            continue
        h = leer(f)
        if re.search(r'<meta\s+name="robots"[^>]*noindex', h, re.I):
            errores.append(f'sitemap con noindex: {loc}')
        if 'http-equiv="refresh"' in h:
            errores.append(f'sitemap con refresh: {loc}')
    sm = leer('sitemap.xml')
    for p in list(mapa) + list(noindex):
        if f'"{url(p)}"' in sm or f'>{url(p)}<' in sm:
            errores.append(f'excluida aún en el sitemap: {p}')
    protegidas_con_enlace = []
    for rel in archivos_sitio('.'):
        if rel in mapa or (protegida(rel) and not rel.startswith(OTRO_TRABAJO)):
            continue
        h = leer(rel)
        for p in mapa:
            if re.search(r'(["\'])/' + re.escape(p) + r'(?=[#"\'?])', h) or url(p) in h:
                (protegidas_con_enlace if protegida(rel) else errores).append(f'enlace a perdedora {p} en {rel}')
    for g in {g['ganadora'] for g in GRUPOS}:
        h = leer(g)
        can = re.search(r'<link rel="canonical" href="([^"]+)"', h)
        if not can or can.group(1) != url(g):
            errores.append(f'ganadora sin canonical propio: {g}')
        if re.search(r'<meta\s+name="robots"[^>]*noindex', h):
            errores.append(f'ganadora con noindex: {g}')
        if url(g) not in locs:
            errores.append(f'ganadora fuera del sitemap: {g}')
    for p in mapa:
        h = leer(p)
        if MARCA_STUB not in h or 'http-equiv="refresh"' not in h or 'noindex' in h:
            errores.append(f'perdedora sin redirección limpia: {p}')
    for p in noindex:
        if '<meta name="robots" content="noindex, follow">' not in leer(p):
            errores.append(f'sin noindex: {p}')
    print(f'sitemap: {len(locs)} URL, XML válido')
    if protegidas_con_enlace:
        print(f'enlaces a perdedoras en carpetas protegidas (corregir a mano, {len(protegidas_con_enlace)}):')
        for x in protegidas_con_enlace:
            print('  ', x)
    return errores


# ------------------------------------------------------------------------------- calcular
def calcular(raiz):
    """Rehace noindex.txt: páginas por ciudad con 0 impresiones en 90 días y 0 leads."""
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession
    sa = os.environ.get('ZENIA_GSC_SA', os.path.expanduser(
        '~/Documents/Proyectos/01 Activos/Zenia/04 Marketing y contenido/Marketing y outreach/zenia-seo-7b5e3c88751e.json'))
    s = AuthorizedSession(service_account.Credentials.from_service_account_file(
        sa, scopes=['https://www.googleapis.com/auth/webmasters.readonly']))
    hoy = datetime.date.today()
    fin, ini = hoy - datetime.timedelta(days=1), hoy - datetime.timedelta(days=90)
    api = 'https://searchconsole.googleapis.com/webmasters/v3/sites/sc-domain%3Azeniapartners.com/searchAnalytics/query'
    impr, start = {}, 0
    while True:
        r = s.post(api, json={'startDate': str(ini), 'endDate': str(fin), 'dimensions': ['page'],
                              'rowLimit': 25000, 'startRow': start, 'dataState': 'all'})
        r.raise_for_status()
        rows = r.json().get('rows', [])
        for x in rows:
            impr['/' + x['keys'][0].replace(BASE + '/', '', 1).split('#')[0]] = x['impressions']
        if len(rows) < 25000:
            break
        start += 25000
    leads = set()
    for l in open(os.path.expanduser('~/.leads-notifier/archivo-leads.jsonl'), encoding='utf-8'):
        try:
            d = json.loads(l)
        except ValueError:
            continue
        if d.get('site') == 'zenia':
            leads.add((d.get('path') or '').split('?')[0].split('#')[0])
    os.chdir(raiz)
    log = subprocess.run(['git', 'log', '--diff-filter=A', '--format=@%as', '--name-only', '--', 'es', 'en', 'blog'],
                         capture_output=True, text=True).stdout
    alta, cur = {}, None
    for l in log.splitlines():
        if l.startswith('@'):
            cur = l[1:]
        elif l.strip():
            alta[l.strip()] = cur       # el log va de nuevo a viejo: queda la fecha más antigua
    limite = str(hoy - datetime.timedelta(days=DIAS_MIN_EDAD))
    pats = [re.compile(p) for p in PATRONES_CIUDAD]
    cand = sorted(f'{d}/{x}' for d in ('es', 'en', 'blog') for x in os.listdir(d) if x.endswith('.html'))
    sel, resumen = [], {'candidatas': 0, 'con_impresiones': 0, 'con_lead': 0, 'recientes': 0}
    for rel in cand:
        if protegida(rel) or not any(p.match(rel) for p in pats):
            continue
        resumen['candidatas'] += 1
        if impr.get('/' + rel, 0) > 0:
            resumen['con_impresiones'] += 1
            continue
        if '/' + rel in leads:
            resumen['con_lead'] += 1
            continue
        if (alta.get(rel) or '9999') > limite:
            resumen['recientes'] += 1
            continue
        sel.append(rel)
    with open(NOINDEX_TXT, 'w', encoding='utf-8') as fh:
        fh.write(f'# Páginas por ciudad sin impresiones ({ini} a {fin}, Search Console, dataState all) y sin leads\n')
        fh.write(f'# (~/.leads-notifier/archivo-leads.jsonl, site zenia). Generado {hoy} con --calcular.\n')
        fh.write(f'# {resumen}\n')
        for rel in sel:
            fh.write(rel + '\n')
    print(f'noindex.txt: {len(sel)} páginas · {resumen}')


# ------------------------------------------------------------------------------- main
def main():
    args = [a for a in sys.argv[1:]]
    raiz = next((a for a in args if not a.startswith('--')), '.')
    raiz = os.path.abspath(raiz)
    if '--calcular' in args:
        calcular(raiz)
        return
    if '--comprobar' in args:
        errores = comprobar(raiz)
        print('\n'.join(errores) if errores else 'comprobaciones OK')
        sys.exit(1 if errores else 0)
    ensayo = '--ensayo' in args
    os.chdir(raiz)
    mapa = perdedoras_map()
    noindex = cargar_noindex()
    cambios = {}

    def guardar(f, nuevo):
        if os.path.exists(f) and leer(f) == nuevo:
            return
        cambios[f] = nuevo

    # 1. fusiones
    for g in GRUPOS:
        gan = g['ganadora']
        if not os.path.exists(gan):
            raise SystemExit(f'no existe la ganadora {gan}')
        hg = leer(gan)
        guardar(gan, insertar_seccion(hg, g['id'], g['seccion']))
        for p in g['perdedoras']:
            if not os.path.exists(p):
                print(f'aviso: no existe {p}')
                continue
            hp = leer(p)
            if MARCA_STUB not in hp:
                guardar(p, stub(p, gan, hg, hp))

    # 2. noindex
    for p in noindex:
        if protegida(p) or p in mapa or not os.path.exists(p):
            continue
        guardar(p, poner_noindex(leer(p)))

    # 3. enlaces internos
    for rel in archivos_sitio('.'):
        if rel in mapa or protegida(rel):
            continue
        base = cambios.get(rel, leer(rel))
        nuevo = reescribir_enlaces(rel, base, mapa)
        if nuevo != base:
            guardar(rel, nuevo)

    # 4. sitemap y registro de excluidas
    fuera = {url(p) for p in list(mapa) + noindex}
    guardar('sitemap.xml', limpiar_sitemap(leer('sitemap.xml'), fuera, {g['ganadora'] for g in GRUPOS}))
    guardar(EXCLUIDAS, escribir_excluidas(mapa, noindex))

    # resumen
    tipos = {'ganadora': 0, 'perdedora': 0, 'noindex': 0, 'enlaces': 0}
    gan = {g['ganadora'] for g in GRUPOS}
    for f in cambios:
        if f in gan:
            tipos['ganadora'] += 1
        elif f in mapa:
            tipos['perdedora'] += 1
        elif f in noindex:
            tipos['noindex'] += 1
        elif f not in ('sitemap.xml', EXCLUIDAS):
            tipos['enlaces'] += 1
    print(('ENSAYO (no se escribe nada). ' if ensayo else '') + f'archivos a cambiar: {len(cambios)} {tipos}')
    print(f'grupos: {len(GRUPOS)} · perdedoras: {len(mapa)} · noindex en lista: {len(noindex)}')
    if ensayo:
        for f in sorted(cambios):
            print('  ', f)
        return
    for f, s in cambios.items():
        os.makedirs(os.path.dirname(f) or '.', exist_ok=True)
        with open(f, 'w', encoding='utf-8') as fh:
            fh.write(s)
    errores = comprobar(raiz)
    print('\n'.join(errores) if errores else 'comprobaciones OK')
    sys.exit(1 if errores else 0)


if __name__ == '__main__':
    main()
