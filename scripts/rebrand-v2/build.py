#!/usr/bin/env python3
"""ZENIA v2 (rebrand nov-2026, estilo producto): portada ES y páginas por nicho.

Uso: python3 scripts/rebrand-v2/build.py <raíz_del_sitio> [--preview]
  --preview  escribe en <raíz>/v2/es/... con noindex (para revisar antes de publicar)
  sin flag   escribe la portada en <raíz>/es/index.html y los nichos en <raíz>/es/<nicho>/index.html
Siempre copia z2.css y z2.js a <raíz>/assets/z2/ con ?v=<epoch>.
Contenido: solo cifras de casos reales (GWB, Throwin' Salt); las conversaciones y el panel son de un
negocio de EJEMPLO y lo dicen."""
import html
import json
import os
import re
import shutil
import sys
import time
import urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(sys.argv[1])
PREVIEW = '--preview' in sys.argv
V = str(int(time.time()))
PRE = '/v2' if PREVIEW else ''
E = lambda s: html.escape(str(s), quote=True)
WA_NUM = '34677612799'
CALENDLY = 'https://calendly.com/zeladauriartef/30min'
CF = 'eceeed460f6d465bba3b970417d5f6b0'
# Precio público en las páginas de nicho (bloque «Precio», pregunta «¿Cuánto cuesta?» y oferta del
# JSON-LD). Pendiente de que Fabrizzio confirme si quiere el precio a la vista: con False desaparece
# de las cuatro páginas a la vez y vuelve la respuesta genérica de «precio a medida».
MOSTRAR_PRECIO = True
# Precios (sin IVA), iguales para todos los nichos. Decisión de Fabrizzio del 3-dic-2026.
PRECIOS = {
    'agente': {'nombre': 'Agente de WhatsApp', 'alta': 390, 'mes': 149, 'alta_sedes': 590, 'mes_sedes': 199},
    'oficina': {'nombre': 'Oficina de IA', 'alta': 1490, 'mes': 349},
}
# Sectores del WhatsApp de ejemplo y del CRM de la portada (los que Zenia vende hoy), y orden de las
# tarjetas de sectores.
PORTADA_NICHOS = ['compraventa', 'autoescuela', 'academia', 'taller']
ORDEN_TARJETAS = ['compraventa', 'autoescuela', 'academia', 'taller', 'clinica']
# Casos de la portada sin nombre del cliente (confirmados por Fabrizzio).
# Solo clientes reales y ya publicados en la web (nunca leads ni demos como si fueran clientes).
CASOS_SIN_NOMBRE = 'Global Watch Buyers, Throwin’ Salt, Migrafácil, Croian & Hein y Cicero ya trabajan con sistemas montados por Zenia. Sus cifras están en esta página.'


def wa(texto):
    return f'https://wa.me/{WA_NUM}?text=' + urllib.parse.quote(texto)


MARK = ('<svg viewBox="0 0 140 140" aria-hidden="true"><defs><linearGradient id="zb" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#2563EB"/><stop offset="1" stop-color="#3B82F6"/></linearGradient>'
        '<linearGradient id="zv" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6366F1"/>'
        '<stop offset="1" stop-color="#7C3AED"/></linearGradient></defs>'
        '<rect width="140" height="140" rx="30" fill="#111A2E"/>'
        '<path d="M70 18Q18 18 18 38v19q0 6 6 6h64Z" fill="url(#zb)"/>'
        '<path d="M70 122q52 0 52-20V83q0-6-6-6H52Z" fill="url(#zv)"/></svg>')
MARK_SOLO = MARK.replace('<rect width="140" height="140" rx="30" fill="#111A2E"/>', '').replace('id="zb"', 'id="zb2"').replace('id="zv"', 'id="zv2"').replace('url(#zb)', 'url(#zb2)').replace('url(#zv)', 'url(#zv2)')
WA_ICO = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.8.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.07c.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.18-1.41-.08-.13-.27-.2-.57-.35M12.05 21.79h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88 2.64 0 5.12 1.03 6.99 2.9a9.83 9.83 0 0 1 2.89 6.99c0 5.45-4.44 9.88-9.88 9.88M20.46 3.49A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.17-3.48-8.42"/></svg>')
PLAY = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="m10 8 6 4-6 4z" fill="currentColor"/></svg>'
ICO = {
    'clinica': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 3c-2 0-3.5 1.6-3.5 4 0 3 1.4 4.6 2.3 8.3.5 2 1 5.7 2.4 5.7 1.6 0 1.3-5 3.8-5s2.2 5 3.8 5c1.4 0 1.9-3.7 2.4-5.7.9-3.7 2.3-5.3 2.3-8.3 0-2.4-1.5-4-3.5-4-1.9 0-2.9 1-5 1S8.9 3 7 3z"/></svg>',
    'taller': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94z"/></svg>',
    'autoescuela': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2"/><path d="M12 14v7M10 11.5 3.5 9.5M14 11.5l6.5-2"/></svg>',
    'compraventa': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 17H3v-5l2-5h11l3 5h2v5h-2"/><circle cx="7.5" cy="17" r="2"/><circle cx="16.5" cy="17" r="2"/><path d="M9.5 17h5M5 12h14"/></svg>',
    'academia': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 9 12 4 2 9l10 5 10-5z"/><path d="M6 11v5c0 1.7 2.7 3 6 3s6-1.3 6-3v-5"/><path d="M22 9v6"/></svg>',
}
INTEG = json.load(open(os.path.join(AQUI, 'iconos-integraciones.json'), encoding='utf-8'))

# ---------------------------------------------------------------- datos de ejemplo (WhatsApp vivo)
NEGOCIOS = {
    'clinica': {
        'nombre': 'Clínica dental · ejemplo', 'inicial': 'C', 'vertical': 'clinica',
        'saludo': '¡Hola! Soy el asistente de la clínica. Te ayudo con citas, precios y horarios. ¿Qué necesitas?',
        'cita': {'chip': 'Pedir cita', 'p': 'Hola, quería pedir cita para una limpieza dental',
                 'intro': '¡Claro! Te busco hueco para la limpieza. Tengo estos:', 'servicio': 'limpieza dental'},
        'preguntas': [
            {'p': '¿La primera visita tiene coste?', 'r': 'La primera visita es gratis: te revisa el dentista y sales con el presupuesto por escrito. ¿Te busco hueco?'},
            {'p': '¿Abrís los sábados?', 'r': 'Sí, los sábados de 10:00 a 14:00. Entre semana, de 9:30 a 20:30 sin cerrar a mediodía.'},
            {'p': '¿Se puede pagar la ortodoncia a plazos?', 'r': 'Sí, puedes pagarla en cuotas. Te lo detallamos en la primera visita, con el presupuesto delante.'},
            {'p': 'Me duele mucho una muela', 'r': 'Siento que estés así. Aviso ahora a recepción para que te llamen y te den la primera hora libre de hoy.'},
        ]},
    'taller': {
        'nombre': 'Taller mecánico · ejemplo', 'inicial': 'T', 'vertical': 'taller',
        'saludo': '¡Hola! Soy el asistente del taller. Te doy precios, citas y te digo cómo va tu coche. ¿En qué te ayudo?',
        'cita': {'chip': 'Pedir cita en el taller', 'p': 'Quiero llevar el coche a revisión esta semana',
                 'intro': 'Perfecto, te busco hueco para la revisión. Tengo estos:', 'servicio': 'revisión del coche'},
        'preguntas': [
            {'p': '¿Cuánto cuesta cambiar el aceite?', 'r': 'Depende del motor y del aceite que lleve. Pásame marca, modelo y año y te digo el precio exacto.'},
            {'p': '¿Tenéis coche de sustitución?', 'r': 'Sí, para reparaciones de más de un día y según disponibilidad. Te lo reservo junto con la cita si lo necesitas.'},
            {'p': '¿Hacéis pre-ITV?', 'r': 'Sí: lo revisamos antes de que pases la ITV y te decimos qué hay que arreglar. ¿Te reservo hueco?'},
            {'p': '¿Está listo mi coche? Es el 1234 KLM', 'r': 'Le paso tu matrícula al jefe de taller para que te confirme cómo va. En cuanto me conteste, te escribo por aquí.'},
        ]},
    'autoescuela': {
        'nombre': 'Autoescuela · ejemplo', 'inicial': 'A', 'vertical': 'autoescuela',
        'saludo': '¡Hola! Soy el asistente de la autoescuela. Te cuento precios, packs y cómo matricularte. ¿Qué necesitas?',
        'cita': {'chip': 'Quiero apuntarme', 'p': 'Hola, quiero sacarme el carné B',
                 'intro': '¡Genial! Te reservo una visita para hacer la matrícula. Tengo estos huecos:', 'servicio': 'visita para la matrícula del carné B'},
        'preguntas': [
            {'p': '¿Cuánto cuesta el carné B?', 'r': 'Tenemos packs con teórico y prácticas. Te mando el precio de cada uno y lo que incluye, para que elijas el tuyo.'},
            {'p': '¿El teórico se puede hacer online?', 'r': 'Sí: tests desde el móvil y, si quieres, clases en la autoescuela por la tarde.'},
            {'p': '¿Cuántas prácticas voy a necesitar?', 'r': 'Depende de cada alumno. Lo vemos en la primera práctica y te decimos cuántas te recomendamos.'},
            {'p': 'Quiero cambiar mi examen de fecha', 'r': 'Eso lo gestiona secretaría con la DGT. Les paso tu nombre y te llaman hoy para ver la nueva fecha.'},
        ]},
    'compraventa': {
        'nombre': 'Compraventa de coches · ejemplo', 'inicial': 'C', 'vertical': 'compraventa',
        'saludo': '¡Hola! Soy el asistente de la compraventa. Te cuento qué coches y motos tenemos, sus precios y cuándo puedes venir a verlos. ¿Qué buscas?',
        'cita': {'chip': 'Quiero ver un coche', 'p': 'Hola, me interesa el Golf blanco de 2019 que tenéis en la web. ¿Puedo ir a verlo?',
                 'intro': 'Sigue disponible. Te reservo la visita para verlo y probarlo. Tengo estos huecos:', 'servicio': 'visita para ver y probar el Golf'},
        'preguntas': [
            {'p': '¿Tenéis algún SUV por menos de 15.000 €?', 'r': 'Ahora mismo hay tres en el stock: un Kia Sportage, un Nissan Qashqai y un Peugeot 3008. Te paso el enlace de cada uno con fotos, año y kilómetros.'},
            {'p': '¿Se puede financiar?', 'r': 'Sí, trabajamos con financiación. La cuota depende de la entrada y del plazo: le paso tus datos al comercial para que te haga el cálculo.'},
            {'p': '¿Os quedáis mi coche como parte del pago?', 'r': 'Sí, lo tasamos. Pásame marca, modelo, año, kilómetros y un par de fotos, y el tasador te da una cifra orientativa antes de que vengas.'},
            {'p': '¿Tenéis motos para el carné A2?', 'r': 'Sí, ahora hay cuatro motos limitables para A2. Te mando las fichas con precio y kilómetros, y si quieres te reservo hueco para verlas.'},
        ]},
    'academia': {
        'nombre': 'Academia · ejemplo', 'inicial': 'A', 'vertical': 'academia',
        'saludo': '¡Hola! Soy el asistente de la academia. Te cuento cursos, precios, horarios y cómo matricularte. ¿Qué te interesa?',
        'cita': {'chip': 'Hacer la prueba de nivel', 'p': 'Hola, quiero apuntarme a inglés. ¿Cómo hago la prueba de nivel?',
                 'intro': 'La prueba de nivel es gratis y dura unos 30 minutos. Tengo estos huecos:', 'servicio': 'prueba de nivel de inglés'},
        'preguntas': [
            {'p': '¿Cuánto cuesta el curso de inglés B2?', 'r': 'El B2 es en grupo, 4 horas a la semana. Te paso la cuota al mes, la matrícula y lo que incluye, para que lo veas con calma.'},
            {'p': '¿Qué horarios tenéis por la tarde?', 'r': 'Lunes y miércoles de 18:00 a 20:00, o martes y jueves de 19:00 a 21:00. ¿Cuál te va mejor?'},
            {'p': '¿Preparáis las oposiciones de Policía Nacional?', 'r': 'Sí, con temario, test semanales y clases de repaso. Te cuento el precio y cuándo empieza el próximo grupo.'},
            {'p': '¿Se puede pagar por meses?', 'r': 'Sí: la matrícula al apuntarte y después una cuota al mes. Si necesitas otra forma de pago, se lo paso a secretaría.'},
        ]},
}

GUION = {
    'clinica': {'nombre': 'Clínica dental · ejemplo', 'pasos': [
        ('El paciente escribe por WhatsApp', 'A cualquier hora. También a las 23:40, cuando ya has cerrado.'),
        ('El agente contesta con tu información', 'Tratamientos, precios, horarios y sedes de tu web, con tu tono.'),
        ('Ofrece huecos reales de tu agenda', 'Lee tu calendario y propone solo horas libres.'),
        ('Reserva y lo apunta en tu CRM', 'La cita queda en la agenda y en la ficha del paciente, sin teclear nada.'),
        ('Recuerda la cita el día antes', 'Y si el paciente no puede venir, la cambia por el mismo chat.'),
        ('Lo clínico pasa a tu equipo', 'Dolor, urgencias o dudas médicas: aviso a recepción con la conversación entera.')],
        'mensajes': [
            {'dir': 'tag', 't': 'Lunes · 23:40', 'paso': 0},
            {'dir': 'in', 't': 'Hola, ¿tenéis cita para una limpieza esta semana?', 'paso': 0},
            {'dir': 'out', 't': '¡Hola! Sí. La limpieza dura unos 30 minutos y la primera visita es gratis. ¿Mejor por la mañana o por la tarde?', 'paso': 1},
            {'dir': 'in', 't': 'Por la tarde', 'paso': 1},
            {'dir': 'out', 't': 'Tengo estos huecos en Chamberí:', 'botones': ['Jueves 17:00', 'Jueves 18:30', 'Viernes 17:30'], 'elegido': 0, 'paso': 2},
            {'dir': 'in', 't': 'Jueves 17:00. Laura Gómez', 'paso': 2},
            {'dir': 'out', 't': 'Hecho, Laura: limpieza el jueves a las 17:00 en Chamberí. Ya está en la agenda.', 'paso': 3},
            {'dir': 'tag', 't': 'Miércoles · 18:00', 'paso': 4},
            {'dir': 'out', 't': 'Hola, Laura: te recuerdo tu cita de mañana a las 17:00. Contesta «sí» para confirmarla o dime si necesitas cambiarla.', 'paso': 4},
            {'dir': 'in', 't': 'Sí. Por cierto, me sangran un poco las encías, ¿es normal?', 'paso': 5},
            {'dir': 'out', 't': 'Mejor que lo vea la higienista mañana. Le paso tu mensaje para que lo tenga en cuenta en la visita.', 'paso': 5},
        ]},
    'taller': {'nombre': 'Taller mecánico · ejemplo', 'pasos': [
        ('El cliente escribe por WhatsApp', 'Mientras tú estás debajo de un coche.'),
        ('El agente pide lo que necesita', 'Marca, modelo, año y matrícula, antes de dar un precio.'),
        ('Ofrece huecos reales del taller', 'Por centro y por tipo de trabajo.'),
        ('Reserva y lo apunta en tu CRM', 'La cita y el coche quedan en la ficha del cliente.'),
        ('Avisa cuando el coche está listo', 'Tu equipo lo marca como terminado y el cliente recibe el aviso.'),
        ('Lo complicado pasa al jefe de taller', 'Averías raras, quejas o garantías, con la conversación entera.')],
        'mensajes': [
            {'dir': 'tag', 't': 'Martes · 8:05', 'paso': 0},
            {'dir': 'in', 't': 'Buenas, ¿cuánto me cobráis por cambiar las pastillas de freno?', 'paso': 0},
            {'dir': 'out', 't': '¡Buenas! Para darte el precio exacto, ¿me dices marca, modelo y año del coche?', 'paso': 1},
            {'dir': 'in', 't': 'Seat León de 2019', 'paso': 1},
            {'dir': 'out', 't': 'Gracias. Te paso el presupuesto con las pastillas delanteras y la mano de obra. ¿Quieres que te reserve hueco?', 'paso': 2},
            {'dir': 'out', 't': 'Tengo estos huecos:', 'botones': ['Miércoles 9:00', 'Miércoles 16:30', 'Jueves 11:00'], 'elegido': 0, 'paso': 2},
            {'dir': 'in', 't': 'Miércoles a las 9. Matrícula 1234 KLM', 'paso': 3},
            {'dir': 'out', 't': 'Reservado: miércoles a las 9:00, Seat León 1234 KLM, cambio de pastillas.', 'paso': 3},
            {'dir': 'tag', 't': 'Miércoles · 12:40', 'paso': 4},
            {'dir': 'out', 't': 'Tu Seat León ya está listo para recoger. Abrimos hasta las 19:00.', 'paso': 4},
            {'dir': 'in', 't': 'Genial. Oye, ¿podéis mirar también un ruido raro en la dirección?', 'paso': 5},
            {'dir': 'out', 't': 'Se lo comento al jefe de taller ahora para que le eche un vistazo cuando vengas.', 'paso': 5},
        ]},
    'autoescuela': {'nombre': 'Autoescuela · ejemplo', 'pasos': [
        ('El futuro alumno escribe', 'A las once de la noche, después de mirar tres autoescuelas.'),
        ('El agente contesta precios y packs', 'Los de tu web, con lo que incluye cada uno.'),
        ('Le reserva la matrícula', 'Con huecos reales de secretaría.'),
        ('Lo apunta en tu CRM', 'Con el pack que le interesa y cómo te encontró.'),
        ('Hace seguimiento', 'Si no se matricula, le escribe a los días con lo que preguntó.'),
        ('Lo de la DGT pasa a secretaría', 'Exámenes, tasas y casos especiales, con la conversación entera.')],
        'mensajes': [
            {'dir': 'tag', 't': 'Jueves · 22:55', 'paso': 0},
            {'dir': 'in', 't': 'Hola! Cuánto cuesta sacarse el B con vosotros?', 'paso': 0},
            {'dir': 'out', 't': '¡Hola! Tenemos tres packs con teórico y prácticas. Te mando el precio de cada uno y lo que incluye 👇', 'paso': 1},
            {'dir': 'in', 't': 'Me interesa el de 15 prácticas', 'paso': 1},
            {'dir': 'out', 't': 'Buena elección. Para matricularte, pásate por la oficina con el DNI. Tengo estos huecos:', 'botones': ['Viernes 18:00', 'Lunes 11:00', 'Lunes 19:00'], 'elegido': 0, 'paso': 2},
            {'dir': 'in', 't': 'Viernes a las 6. Soy Marta Ruiz', 'paso': 3},
            {'dir': 'out', 't': 'Apuntada, Marta: viernes a las 18:00 en secretaría, pack de 15 prácticas.', 'paso': 3},
            {'dir': 'tag', 't': 'Viernes · 10:00', 'paso': 4},
            {'dir': 'out', 't': 'Hola, Marta: te esperamos hoy a las 18:00. Recuerda traer el DNI.', 'paso': 4},
            {'dir': 'in', 't': 'Vale. Y si ya suspendí el teórico en otra autoescuela, ¿cambia algo?', 'paso': 5},
            {'dir': 'out', 't': 'Eso te lo explica secretaría con tu caso delante. Les paso tu pregunta para que lo tengan listo esta tarde.', 'paso': 5},
        ]},
    'compraventa': {'nombre': 'Compraventa de coches · ejemplo', 'pasos': [
        ('El comprador escribe desde el anuncio', 'Un domingo a las 22:30, con la exposición cerrada.'),
        ('El agente contesta con tu stock', 'Precio, año y kilómetros del coche por el que pregunta, sacados de tu web.'),
        ('Le cita para verlo y probarlo', 'Con huecos reales de la exposición.'),
        ('Lo apunta en tu CRM', 'Con el coche que le interesa, si financia y si entrega el suyo.'),
        ('Recuerda la visita', 'Esa misma mañana. Si ya no puede venir, la cambia por el mismo chat.'),
        ('Financiación y tasación, al comercial', 'El agente recoge los datos; la cifra la da una persona.')],
        'mensajes': [
            {'dir': 'tag', 't': 'Domingo · 22:30', 'paso': 0},
            {'dir': 'in', 't': 'Hola, ¿sigue disponible el Golf blanco de 2019?', 'paso': 0},
            {'dir': 'out', 't': '¡Hola! Sí, sigue disponible: Volkswagen Golf 1.5 TSI de 2019, 68.000 km, 16.900 €. Revisado y con un año de garantía.', 'paso': 1},
            {'dir': 'in', 't': '¿Se puede ver mañana por la tarde?', 'paso': 1},
            {'dir': 'out', 't': 'Claro. Tengo estos huecos para verlo y probarlo:', 'botones': ['Lunes 17:00', 'Lunes 18:30', 'Martes 17:30'], 'elegido': 0, 'paso': 2},
            {'dir': 'in', 't': 'Lunes a las 17. Soy Javier Gómez', 'paso': 2},
            {'dir': 'out', 't': 'Hecho, Javier: lunes a las 17:00 para ver el Golf blanco. Te esperamos en la exposición.', 'paso': 3},
            {'dir': 'tag', 't': 'Lunes · 10:00', 'paso': 4},
            {'dir': 'out', 't': 'Hola, Javier: te recuerdo la visita de hoy a las 17:00 para ver el Golf. Contesta «sí» para confirmarla.', 'paso': 4},
            {'dir': 'in', 't': 'Sí. ¿Os quedáis mi Ibiza de 2012 como parte del pago? Y el resto, ¿se puede financiar?', 'paso': 5},
            {'dir': 'out', 't': 'Sí a las dos cosas. Le paso tus datos al comercial para que tenga la tasación y la cuota preparadas esta tarde.', 'paso': 5},
        ]},
    'academia': {'nombre': 'Academia · ejemplo', 'pasos': [
        ('El futuro alumno escribe', 'Un domingo por la noche, comparando academias.'),
        ('El agente contesta con tus cursos', 'Precios, horarios, niveles y fechas de inicio de tu web.'),
        ('Le reserva la prueba de nivel', 'O la clase de prueba, con huecos reales.'),
        ('Lo apunta en tu CRM', 'Con el curso que le interesa, su nivel y cómo te encontró.'),
        ('Recuerda la prueba', 'El mismo día. Si no puede venir, la cambia por el chat.'),
        ('Lo especial pasa a secretaría', 'Descuentos, becas o convalidaciones, con la conversación entera.')],
        'mensajes': [
            {'dir': 'tag', 't': 'Domingo · 21:50', 'paso': 0},
            {'dir': 'in', 't': 'Hola, ¿cuánto cuesta el inglés para sacarme el B2?', 'paso': 0},
            {'dir': 'out', 't': '¡Hola! El B2 es en grupo, 4 horas a la semana. Te paso la cuota al mes, la matrícula y lo que incluye. ¿Sabes qué nivel tienes ahora?', 'paso': 1},
            {'dir': 'in', 't': 'Creo que un B1, pero hace años que no estudio', 'paso': 1},
            {'dir': 'out', 't': 'Lo mejor es hacer la prueba de nivel: es gratis y dura unos 30 minutos. Tengo estos huecos:', 'botones': ['Martes 18:00', 'Miércoles 17:00', 'Jueves 19:30'], 'elegido': 0, 'paso': 2},
            {'dir': 'in', 't': 'Martes a las 6. Me llamo Lucía Ferrer', 'paso': 3},
            {'dir': 'out', 't': 'Apuntada, Lucía: prueba de nivel el martes a las 18:00. Con el resultado te decimos en qué grupo encajas.', 'paso': 3},
            {'dir': 'tag', 't': 'Martes · 10:00', 'paso': 4},
            {'dir': 'out', 't': 'Hola, Lucía: te esperamos hoy a las 18:00 para la prueba de nivel. Si no puedes venir, dímelo y la cambiamos.', 'paso': 4},
            {'dir': 'in', 't': 'Allí estaré. ¿Hay descuento si me apunto con mi hermana?', 'paso': 5},
            {'dir': 'out', 't': 'Eso lo decide secretaría. Les paso tu pregunta para que te lo digan esta tarde, cuando vengas.', 'paso': 5},
        ]},
}

NICHOS = {
    'clinica': {
        'slug': 'clinicas', 'menu': 'Clínicas', 'sector': 'Clínica', 'quien': 'pacientes', 'persona': 'paciente',
        'title': 'Agente de IA para clínicas: WhatsApp, citas y CRM | Zenia',
        'desc': 'Un agente de IA en el WhatsApp de tu clínica: responde al momento, reserva por sede y especialidad, recuerda la cita y pasa lo clínico a tu equipo.',
        'label': 'Para clínicas dentales y estéticas',
        'h1': ('Tu clínica contesta, cita y recuerda', 'sin dejar a nadie en visto'),
        'lead': 'Un agente de IA en el WhatsApp de tu clínica que responde al momento con tus tratamientos, precios y horarios, reserva en tu agenda por sede y te pasa lo clínico. Tu recepción deja de vivir pegada al móvil.',
        'tarjeta': ('Clínicas dentales y estéticas', 'Citas, primeras visitas, presupuestos y recordatorios, sin dejar pacientes en visto.',
                    ['Reserva por sede y especialidad', 'Recordatorio el día antes', 'Lo clínico, siempre a tu equipo'],
                    '¿Tenéis cita para una limpieza esta semana?', 'Sí, el jueves a las 17:00 en Chamberí. ¿Te la reservo?'),
        'dolor_h2': 'Lo que pasa hoy en el WhatsApp de una clínica',
        'dolores': [('Horas punta', 'El teléfono suena mientras atiendes en el mostrador, y el WhatsApp se acumula.'),
                    ('Fuera de horario', 'Los mensajes de la noche y del fin de semana se contestan el lunes, cuando el paciente ya ha pedido cita en otra clínica.'),
                    ('Varias sedes', 'Cada clínica con su número y sus horarios: el paciente pregunta en la que no es y nadie le contesta.')],
        'feats_h2': 'Lo que hace el agente en tu clínica',
        'feats': [('Reserva por sede y especialidad', 'Propone huecos libres de la clínica y del profesional que toca.'),
                  ('Primera visita y presupuesto', 'Explica cómo es la primera visita y qué incluye, con tu información.'),
                  ('Recordatorios y cambios de cita', 'Recuerda la cita el día antes y la cambia por el mismo chat.'),
                  ('Lo clínico, a tu equipo', 'Nunca diagnostica: dolor, urgencias y dudas médicas pasan a recepción.'),
                  ('Ficha del paciente en el CRM', 'Cada conversación, cita y tratamiento de interés, en su ficha.'),
                  ('Reseñas después de la visita', 'Si quieres, pide la reseña de Google cuando el paciente sale contento.')],
        'faqs': [('¿El agente da diagnósticos o consejos médicos?', 'No. Contesta lo administrativo (citas, precios, horarios, sedes, financiación) y todo lo clínico pasa a tu equipo con la conversación entera.'),
                 ('¿Se conecta con mi programa de gestión de la clínica?', 'Depende del programa. Si permite conectarse, lo conectamos; si no, el agente trabaja con un calendario compartido y tu equipo confirma. Lo vemos en la demo con tu caso.'),
                 ('¿Y si tengo varias clínicas?', 'El agente sabe qué sede le queda mejor a cada paciente y reserva en la agenda de esa sede. Puede ser un solo número para todas o uno por clínica.')]},
    'taller': {
        'slug': 'talleres', 'menu': 'Talleres', 'sector': 'Taller', 'quien': 'clientes', 'persona': 'cliente',
        'lo_tuyo': 'tus tarifas',
        'precio': {'caso': None},
        'title': 'Agente de IA para talleres: WhatsApp, citas y CRM | Zenia',
        'desc': 'Un agente de IA en el WhatsApp de tu taller: pide marca y modelo, da presupuestos con tus precios, reserva hueco y avisa cuando el coche está listo.',
        'label': 'Para talleres y centros de neumáticos',
        'h1': ('Tu taller da presupuestos y citas por WhatsApp', 'mientras tú estás con el coche'),
        'lead': 'Un ingeniero de nuestro equipo se mete en tu taller (tus tarifas, tu web, cómo atiendes hoy y tus horarios) y monta un agente de IA conectado a todo eso. Empieza por el WhatsApp: pide marca y modelo, da el presupuesto con tus precios y reserva hueco. Después crece hacia los avisos de «coche listo», las ITV y la memoria de cada cliente.',
        'tarjeta': ('Talleres y neumáticos', 'Presupuestos, citas de taller y avisos de «tu coche está listo».',
                    ['Pide marca, modelo y matrícula', 'Huecos de taller por centro', 'Aviso cuando el coche está listo'],
                    '¿Cuánto me cobráis por las pastillas de freno?', '¿Me dices marca, modelo y año? Te paso el precio exacto.'),
        'dolor_h2': 'Lo que pasa hoy en el WhatsApp de un taller',
        'dolores': [('Manos ocupadas', 'No se puede contestar el móvil con las manos en el motor, y el cliente que pregunta precio no espera.'),
                    ('Presupuestos a medias', 'Preguntan cuánto cuesta sin decir el coche, y el ida y vuelta se queda a mitad.'),
                    ('¿Está listo mi coche?', 'Llamadas y mensajes que interrumpen el trabajo para preguntar lo mismo.')],
        'feats_h2': 'Lo que hace el agente en tu taller',
        'feats': [('Pide los datos del coche', 'Marca, modelo, año y matrícula antes de dar un precio.'),
                  ('Precios y ofertas de tu web', 'Contesta con tus tarifas y tus promociones vigentes, nada inventado.'),
                  ('Huecos de taller por centro', 'Reserva según el tipo de trabajo y el centro que le queda cerca.'),
                  ('Aviso de «tu coche está listo»', 'Tu equipo lo marca como terminado y el cliente recibe el aviso.'),
                  ('Recordatorios de ITV y revisiones', 'Le escribe cuando le toca, con hueco para reservar.'),
                  ('Lo complicado, al jefe de taller', 'Averías raras, garantías o quejas pasan a una persona.')],
        'faqs': [('¿Da precios aunque cada coche sea distinto?', 'Da los precios que publicas y, para el resto, pide los datos del coche y prepara el presupuesto con tus tarifas. Lo que no sabe, lo pasa a tu equipo en vez de inventarlo.'),
                 ('¿Puede avisar cuando el coche está listo?', 'Sí. Tu equipo marca el trabajo como terminado en el CRM (o en tu programa, si se puede conectar) y el agente avisa al cliente por WhatsApp.'),
                 ('¿Sirve para varios talleres?', 'Sí: sabe qué centro hace cada trabajo y reserva en la agenda de ese centro.')]},
    'autoescuela': {
        'slug': 'autoescuelas', 'menu': 'Autoescuelas', 'sector': 'Autoescuela', 'quien': 'alumnos', 'persona': 'alumno',
        'lo_tuyo': 'tus packs',
        'precio': {'caso': None},
        'title': 'Agente de IA para autoescuelas: WhatsApp y CRM | Zenia',
        'desc': 'Un agente de IA en el WhatsApp de tu autoescuela: contesta precios y packs, reserva matrícula y prácticas y vuelve a escribir a quien no se apuntó.',
        'label': 'Para autoescuelas',
        'h1': ('Tu autoescuela matricula por WhatsApp', 'también a las once de la noche'),
        'lead': 'Un ingeniero de nuestro equipo se mete en tu autoescuela (tus packs, tu web, cómo atiendes hoy y los horarios de cada oficina) y monta un agente de IA conectado a todo eso. Empieza por el WhatsApp: contesta precios y packs en segundos y reserva la matrícula. Después crece hacia las prácticas, el seguimiento y la memoria de cada alumno.',
        'tarjeta': ('Autoescuelas', 'Matrículas, precios de carné y prácticas, contestados al momento.',
                    ['Precios y packs de tu web', 'Reserva de matrícula y prácticas', 'Seguimiento a quien no se apuntó'],
                    'Hola! Cuánto cuesta sacarse el B?', 'Tenemos tres packs. Te mando el precio de cada uno 👇'),
        'dolor_h2': 'Lo que pasa hoy en el WhatsApp de una autoescuela',
        'dolores': [('Las mismas preguntas', 'Precio del carné, packs, horarios del teórico: lo mismo, cien veces al mes.'),
                    ('Preguntan y no vuelven', 'Quien escribe a las once de la noche compara tres autoescuelas y se queda con la primera que contesta.'),
                    ('Prácticas a mano', 'Cambios de práctica y avisos que se gestionan uno a uno por WhatsApp.')],
        'feats_h2': 'Lo que hace el agente en tu autoescuela',
        'feats': [('Precios y packs', 'Contesta con los packs de tu web y lo que incluye cada uno.'),
                  ('Matrícula y documentación', 'Explica qué traer y reserva la visita a secretaría.'),
                  ('Reserva y cambio de prácticas', 'Con los huecos de tus profesores y vehículos.'),
                  ('Seguimiento a quien no se apuntó', 'Vuelve a escribir a los días con lo que preguntó.'),
                  ('Avisos de examen y teórico', 'Recordatorios a los alumnos, sin mandarlos uno a uno.'),
                  ('Lo de la DGT, a secretaría', 'Exámenes, tasas y casos especiales pasan a una persona.')],
        'faqs': [('¿Puede manejar las prácticas de varios profesores?', 'Sí, si la agenda de prácticas está en un calendario o un programa que se pueda conectar. Si la llevas en papel o en un Excel, lo vemos en la demo.'),
                 ('¿Y los alumnos menores de edad?', 'El agente contesta igual y, para la matrícula, indica lo que pide tu autoescuela (por ejemplo, autorización). Los casos especiales pasan a secretaría.'),
                 ('¿Sirve para varias oficinas?', 'Sí: sabe qué oficina le queda mejor a cada alumno y reserva en la suya.')]},
    'compraventa': {
        'slug': 'compraventas', 'menu': 'Compraventas', 'sector': 'Compraventa', 'quien': 'compradores', 'persona': 'comprador',
        'lo_tuyo': 'tu stock',
        'precio': {'caso': None},
        'title': 'WhatsApp con IA para compraventas de coches y motos | Zenia',
        'desc': 'Un agente de IA contesta el WhatsApp de tu compraventa en segundos, con tu stock y tus precios, y cita para ver el coche. También de noche. Demo en 48 h.',
        'label': 'Para compraventas y concesionarios de ocasión',
        'h1': ('Tu compraventa contesta cada WhatsApp', 'con tu stock, también de noche'),
        'lead': 'Un ingeniero de nuestro equipo se mete en tu compraventa (tu stock, tu web, cómo atiendes hoy y tus horarios) y monta un agente de IA conectado a todo eso. Empieza por el WhatsApp: contesta en segundos por cada coche o moto y cierra la visita. Después crece hacia la agenda, el seguimiento comercial y la memoria de cada comprador.',
        'tarjeta': ('Compraventas de coches y motos', 'Preguntas por un coche concreto, precios y visitas para verlo, contestadas al momento.',
                    ['Contesta con el stock de tu web', 'Cita para ver y probar el coche', 'Financiación y tasación, a tu comercial'],
                    '¿Sigue disponible el Golf blanco?', 'Sí: 2019, 68.000 km, 16.900 €. ¿Quieres verlo mañana?'),
        'dolor_h2': 'Lo que pasa hoy en el WhatsApp de una compraventa',
        'dolores': [('«¿Sigue disponible?» a cualquier hora', 'Los anuncios traen mensajes a las once de la noche y en domingo. Quien no recibe respuesta escribe al anuncio siguiente.'),
                    ('Las mismas preguntas, coche por coche', 'Precio final, kilómetros, financiación, si se quedan su coche como parte del pago. Lo mismo cada día, con cada anuncio.'),
                    ('El comercial está enseñando un coche', 'Y mientras, el móvil acumula mensajes que nadie apunta en ningún sitio.')],
        'feats_h2': 'Lo que hace el agente en tu compraventa',
        'feats': [('Contesta por el coche concreto', 'Precio, año, kilómetros, combustible y fotos, sacados del stock de tu web.'),
                  ('Propone alternativas', 'Si ese coche ya se vendió o se sale de su presupuesto, ofrece otros parecidos de tu stock.'),
                  ('Cita para verlo y probarlo', 'Con huecos reales de la exposición y un recordatorio el mismo día.'),
                  ('Recoge la financiación', 'Entrada, plazo y cuota que busca el comprador, y se lo pasa al comercial para el cálculo.'),
                  ('Prepara la tasación', 'Pide marca, modelo, año, kilómetros y fotos del coche que entrega. La cifra la da tu tasador.'),
                  ('Cada comprador, en tu CRM', 'Qué coche busca, cuánto quiere gastar, si financia y de qué anuncio llegó.')],
        'faqs': [('¿Sirve con mi stock aunque cambie cada semana?', 'Sí. El agente trabaja con los coches y motos publicados en tu web y se mantiene al día con ella: cuando un vehículo se vende y sale de la web, deja de ofrecerlo. Si el stock está en un programa de gestión o en un portal, vemos en la demo cómo leerlo.'),
                 ('¿Da cuotas de financiación o tasa coches?', 'No da cifras que no le tocan. Recoge lo que necesita tu comercial (entrada, plazo, el coche que entrega con sus kilómetros y fotos) y se lo pasa para que la cuota y la tasación las dé una persona.'),
                 ('¿Sirve también para motos?', 'Sí. Contesta igual por una moto que por un coche, con sus datos (cilindrada, si vale para el A2, kilómetros) y cita para verla.')]},
    'academia': {
        'slug': 'academias', 'menu': 'Academias', 'sector': 'Academia', 'quien': 'alumnos', 'persona': 'alumno',
        'lo_tuyo': 'tus cursos',
        'precio': {'caso': None},
        'title': 'Agente de IA para academias de idiomas y oposiciones | Zenia',
        'desc': 'Un agente de IA contesta el WhatsApp de tu academia en segundos: precios, horarios, matrícula y prueba de nivel, también de noche. Demo gratis en 48 h.',
        'label': 'Para academias de oposiciones e idiomas',
        'h1': ('Tu academia contesta precios y horarios', 'y reserva la prueba de nivel'),
        'lead': 'Un ingeniero de nuestro equipo se mete en tu academia (tus cursos, tu web, cómo atiendes hoy y tus horarios) y monta un agente de IA conectado a todo eso. Empieza por el WhatsApp: contesta precios y horarios en segundos y reserva la prueba de nivel. Después crece hacia la matrícula, el seguimiento y la memoria de cada alumno.',
        'tarjeta': ('Academias de oposiciones e idiomas', 'Precios de cursos, horarios, matrícula y prueba de nivel, contestados al momento.',
                    ['Precios y horarios de tu web', 'Reserva de la prueba de nivel', 'Seguimiento antes de que empiece el grupo'],
                    '¿Cuánto cuesta el inglés B2?', 'Te paso la cuota y la matrícula. ¿Qué nivel tienes ahora?'),
        'dolor_h2': 'Lo que pasa hoy en el WhatsApp de una academia',
        'dolores': [('Septiembre y enero', 'En los picos de matrícula, el WhatsApp se llena de las mismas preguntas justo cuando secretaría tiene más trabajo.'),
                    ('Preguntan después de trabajar', 'Quien compara academias lo hace por la noche. Si nadie contesta, se matricula en la que sí lo hizo.'),
                    ('Interesados que se pierden', 'Pidieron precio, no se apuntaron y nadie les volvió a escribir antes de que empezara el grupo.')],
        'feats_h2': 'Lo que hace el agente en tu academia',
        'feats': [('Precios, horarios y fechas de inicio', 'De cada curso, con la matrícula y lo que incluye, tal como están en tu web.'),
                  ('Prueba de nivel o clase de prueba', 'La reserva en huecos reales y la recuerda el mismo día.'),
                  ('Oposiciones', 'Temario, convocatoria, modalidad presencial u online y próximo grupo, con tu información.'),
                  ('Matrícula paso a paso', 'Explica qué hace falta y deja la matrícula preparada para secretaría.'),
                  ('Seguimiento a quien no se apuntó', 'Le vuelve a escribir antes de que empiece el grupo, con lo que preguntó.'),
                  ('Lo especial, a secretaría', 'Descuentos, becas, convalidaciones o pagos fuera de lo normal pasan a una persona.')],
        'faqs': [('¿Sirve para oposiciones y para idiomas a la vez?', 'Sí. El agente conoce cada curso por separado (precio, horarios, niveles, temario) y contesta según lo que pregunte cada persona.'),
                 ('¿Puede reservar la prueba de nivel?', 'Sí, en los huecos que nos digas: en un calendario compartido o en tu programa de gestión, si se puede conectar. También puede reservar clases de prueba.'),
                 ('¿Y si en septiembre escriben cien personas el mismo día?', 'Contesta a todas a la vez, sin colas. Secretaría solo ve las conversaciones que necesitan a una persona.')]},
}

FAQ_GENERAL = [
    ('¿El agente sustituye a mi equipo?', 'No. Contesta lo repetitivo, reserva y recuerda. Lo que necesita a una persona (quejas, casos especiales, urgencias) pasa a tu equipo con la conversación entera, y tu equipo puede entrar en cualquier chat cuando quiera.'),
    ('¿De dónde saca la información?', 'De tu web, tus precios y tus normas. Antes de activarlo lo revisas tú. Lo que no sabe no lo inventa: lo pasa a tu equipo.'),
    ('¿Tengo que cambiar de número de WhatsApp?', 'Trabajamos con la API oficial de WhatsApp Business. Puedes usar tu número actual o uno nuevo; en la llamada te explicamos las opciones y lo que implica cada una.'),
    ('¿Con qué se conecta?', 'Con WhatsApp Business API, Google Calendar, Calendly, HubSpot, Zoho CRM y Odoo, entre otros. Si usas otro programa, lo miramos en la demo.'),
    ('¿Cuánto cuesta?', 'Depende de tu volumen de conversaciones y de lo que haya que conectar. Después de enseñarte la demo con tu negocio te pasamos una propuesta cerrada, con el precio al mes.'),
    ('¿Cómo es la demo en 48 h?', 'Nos dejas la web de tu negocio y preparamos un agente con su información pública. Te mandamos un enlace para probarlo como si fueras un cliente, sin instalar nada.'),
]
# Las dos preguntas del concepto (4-dic-2026): qué es una oficina de IA y qué hace el ingeniero.
FAQ_OFICINA = [
    ('¿Qué es una oficina de IA?', 'Un grupo de agentes de IA que trabajan juntos en tu negocio, cada uno en un puesto: uno contesta el WhatsApp, otro cierra las citas, otro hace el seguimiento, y todos comparten la memoria de cada cliente. Empiezas por un puesto y sumas los que tu negocio necesite.'),
    ('¿Qué hace el ingeniero de Zenia?', 'Se mete en tu negocio como uno más del equipo: entiende cómo atiendes hoy, monta los agentes sobre tu información, los prueba contigo y los ajusta cada semana. Es tu contacto directo por WhatsApp y se hace cargo de que funcionen.'),
]
# Preguntas que se repiten en todas las páginas de nicho (además de las suyas y de FAQ_GENERAL).
FAQ_NICHO = [
    ('¿Cuánto tarda en estar funcionando?', 'La demo, 48 horas desde que nos dejas tu web. Con tu visto bueno, lo dejamos funcionando en pocos días: lo que más puede alargarlo es la verificación del número de WhatsApp con Meta, que no depende de nosotros. En la propuesta te damos la fecha.'),
    ('¿Se nota que es una IA?', 'Escribe como lo haría tu equipo: frases cortas, tu tono y respuestas concretas, nada de mensajes de manual. Aun así, no se hace pasar por una persona: si alguien lo pregunta, dice que es el asistente del negocio y le ofrece hablar con alguien del equipo.'),
]


def euros(n):
    return f'{n:,}'.replace(',', '.') + ' €'


def faq_precio(n=None):
    if not (MOSTRAR_PRECIO and (n is None or n.get('precio'))):
        return FAQ_GENERAL[4]
    a, o = PRECIOS['agente'], PRECIOS['oficina']
    return ('¿Cuánto cuesta?', f'La demo no cuesta nada. El agente de WhatsApp cuesta {euros(a["alta"])} de puesta en marcha y {euros(a["mes"])} al mes para una sede '
            f'({euros(a["alta_sedes"])} y {euros(a["mes_sedes"])} al mes con dos o tres sedes). La «Oficina de IA», con hasta cuatro agentes conectados a lo tuyo, '
            f'{euros(o["alta"])} y {euros(o["mes"])} al mes. El primer mes de cuota es gratis. Precios sin IVA, con un compromiso mínimo de tres meses.')


# ---------------------------------------------------------------- piezas
GA = '''<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
gtag('consent','default',{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-HP0VQSEL68"></script>
<script>gtag('js',new Date());gtag('config','G-HP0VQSEL68');</script>'''
HREFLANG_HOME = '''<link rel="alternate" hreflang="en" href="https://zeniapartners.com/">
<link rel="alternate" hreflang="es" href="https://zeniapartners.com/es/">
<link rel="alternate" hreflang="x-default" href="https://zeniapartners.com/">'''


def head(title, desc, canon, extra='', og='og-z2-home.jpg'):
    robots = '<meta name="robots" content="noindex,nofollow">' if PREVIEW else '<meta name="robots" content="index,follow">'
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{robots}
<link rel="canonical" href="{E(canon)}">
<link rel="icon" type="image/svg+xml" href="/assets/icons/favicon.svg">
<meta name="theme-color" content="#070B13">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(canon)}">
<meta property="og:image" content="https://zeniapartners.com/assets/images/{og}">
<meta property="og:image:secure_url" content="https://zeniapartners.com/assets/images/{og}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="es_ES">
<meta property="og:site_name" content="Zenia Partners">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://zeniapartners.com/assets/images/{og}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="/assets/z2/z2.css?v={V}">
{'' if PREVIEW else GA}
{extra}
</head>
<body>
<a class="skip" href="#main">Ir al contenido</a>
'''


def nav(es_home, propias=()):
    """Menú: La oficina · Cómo trabajamos · Sectores · Casos · Precio. En una página de nicho, las anclas que
    tiene la propia página (propias) se quedan en ella; el resto lleva a la portada."""
    h = f'{PRE}/es/'
    ancla = lambda a: f'#{a}' if (es_home or a in propias) else f'{h}#{a}'
    links = [('La oficina', ancla('oficina')), ('Cómo trabajamos', ancla('como-trabajamos')), ('Sectores', ancla('soluciones')),
             ('Casos', ancla('casos')), ('Precio', ancla('precio'))]
    wa_txt = wa('Hola, vengo de la web de Zenia y quiero más información')
    li = ''.join(f'<a href="{E(u)}">{E(t)}</a>' for t, u in links)
    return f'''<header class="nav"><div class="wrap">
<a class="brand" href="{h}" aria-label="Zenia, inicio">{MARK}<span>Zenia</span></a>
<nav class="nav-links" aria-label="Principal">{li}</nav>
<div class="nav-cta"><a class="nav-wa" href="{E(wa_txt)}" target="_blank" rel="noopener">WhatsApp</a><a class="btn btn-white" href="#demo">Pide tu demo</a></div>
<details class="menu"><summary aria-label="Abrir menú"><span></span></summary>
<div class="menu-panel">{li}<a href="{E(wa_txt)}" target="_blank" rel="noopener">Escríbenos por WhatsApp</a><a class="btn btn-white" href="#demo">Pide tu demo</a></div></details>
</div></header>
'''

def phone(kind, nombre='', inicial=''):
    return f'''<div class="phone" data-chat="{kind}">
<div class="phone-status" aria-hidden="true"><span>9:41</span><span><svg viewBox="0 0 16 12"><path fill="currentColor" d="M0 9h2v3H0zM4 6h2v6H4zM8 3h2v9H8zM12 0h2v12h-2z"/></svg><svg viewBox="0 0 24 12"><rect x=".5" y=".5" width="20" height="11" rx="2.5" fill="none" stroke="currentColor"/><rect x="2" y="2" width="16" height="8" rx="1.5" fill="currentColor"/></svg></span></div>
<div class="chat"><div class="chat-head"><span class="chat-avatar" aria-hidden="true">{E(inicial)}</span><div class="chat-who"><strong>{E(nombre)}</strong><span class="chat-status">en línea</span></div></div>
<div class="chat-body" aria-live="polite"><div class="chat-day">Hoy</div></div>
{'<div class="chips" role="group" aria-label="Preguntas de ejemplo"></div>' if kind == 'live' else ''}
<div class="chat-input" aria-hidden="true"><span>Mensaje</span><i></i></div></div></div>'''


def tarjetas_nichos():
    out = []
    for k in ORDEN_TARJETAS:
        n = NICHOS[k]
        t, p, lis, q, a = n['tarjeta']
        out.append(f'''<a class="niche" href="{PRE}/es/{n['slug']}/"><div class="niche-top"><span class="niche-ico">{ICO[k]}</span><h3>{E(t)}</h3><p>{E(p)}</p>
<ul>{''.join(f'<li>{E(x)}</li>' for x in lis)}</ul></div>
<div class="niche-a" aria-hidden="true">{E(q)}</div><div class="niche-q" aria-hidden="true">{E(a)}</div>
<div class="niche-go">Ver la solución para {E(n['menu'].lower())} <span>→</span></div></a>''')
    return ''.join(out)


def como_funciona(k, titulo):
    g = GUION[k]
    pasos = ''.join(f'<li><div><b>{E(a)}</b><span>{E(b)}</span></div></li>' for a, b in g['pasos'])
    feed = ''.join(f'<li data-paso="{n}" hidden>{E(t)}</li>' for n, t in CRM_PASOS[k])
    return f'''<section class="band alt" id="como-funciona"><div class="wrap">
<div class="head"><span class="label">Así funciona</span><h2>{titulo}</h2>
<p class="lead">Mira una conversación completa: el agente atiende, reserva, recuerda y sabe cuándo pasarle el chat a una persona.</p></div>
<div class="how"><div><ol class="steps">{pasos}</ol>
<div class="crm-feed" aria-live="polite"><p><b>En tu CRM</b><span class="crm-dot">en directo</span></p><ul>{feed}</ul></div>
<button class="replay" type="button">Volver a reproducir</button></div>
{phone('auto', g['nombre'], g['nombre'][0])}</div>
</div></section>
'''


PANELES = {
    'clinica': {
        'marca': 'Tu clínica', 'fichas': 'Pacientes', 'agenda': 'Agenda',
        'convs': [('Ana P.', 'esc', 'A tu equipo', 'Me duele mucho una muela…'),
                  ('Laura Gómez', 'cita', 'Cita', 'Jueves 17:00 · limpieza'),
                  ('Marcos R.', 'ok', 'Respondido', '¿Ortodoncia a plazos?'),
                  ('+34 6•• ••• 412', 'ok', 'Respondido', '¿Abrís los sábados?'),
                  ('Pedro L.', 'cita', 'Cita', 'Cambia su cita al viernes')],
        'hilo': [('in', 'Hola, ¿tenéis cita para una limpieza esta semana?'), ('out', '¡Hola! Sí. La primera visita es gratis. ¿Mejor por la mañana o por la tarde?'),
                 ('in', 'Por la tarde'), ('out', 'Tengo jueves a las 17:00 o a las 18:30, o viernes a las 17:30.'),
                 ('in', 'Jueves 17:00. Laura Gómez'), ('out', 'Hecho, Laura: jueves a las 17:00 en Chamberí. Te lo recuerdo el día antes.')],
        'tag': 'Cita creada en la agenda de Chamberí · 23:44',
        'kpis': [('Citas esta semana', '38'), ('Reservadas por el agente', '21'), ('Confirmadas por recordatorio', '33'), ('Cambiadas por chat', '4')],
        'agenda_cols': ['Cuándo', 'Paciente', 'Tratamiento', 'Sede', 'Profesional', 'Estado'],
        'agenda_rows': [['Jue 17:00', 'Laura Gómez', 'Limpieza', 'Chamberí', 'Higienista', ('cita', 'Por el agente')],
                        ['Jue 18:30', 'Diego Marín', 'Revisión', 'Chamberí', 'Dra. Ruiz', ('ok', 'Confirmada')],
                        ['Vie 10:00', 'Carmen Vidal', 'Primera visita', 'Salamanca', 'Dr. Soto', ('cita', 'Por el agente')],
                        ['Vie 12:00', 'Pedro Lima', 'Ortodoncia', 'Salamanca', 'Dra. Ruiz', ('ok', 'Confirmada')],
                        ['Vie 17:30', 'Ana Pérez', 'Urgencia', 'Chamberí', 'Dr. Soto', ('esc', 'Por recepción')]],
        'fichas_cols': ['Paciente', 'Último contacto', 'Tratamiento de interés', 'Próxima cita', 'Sede', 'Origen'],
        'fichas_rows': [['Laura Gómez', 'Hoy, 23:44', 'Limpieza', 'Jueves 17:00', 'Chamberí', 'WhatsApp'],
                        ['Marcos Ruiz', 'Hoy, 19:10', 'Ortodoncia invisible', 'Sin cita', 'Salamanca', 'Google'],
                        ['Carmen Vidal', 'Ayer', 'Implantes', 'Viernes 10:00', 'Salamanca', 'Instagram'],
                        ['Pedro Lima', 'Lunes', 'Ortodoncia', 'Viernes 12:00', 'Salamanca', 'WhatsApp']],
        'toggles': [('Responder fuera de horario', 'Noches, fines de semana y festivos.', 1),
                    ('Reservar en la agenda de cada sede', 'Solo en huecos libres del profesional que toca.', 1),
                    ('Recordatorio el día antes', 'Con opción de confirmar o cambiar.', 1),
                    ('Pasar lo clínico a recepción', 'Dolor, urgencias y dudas médicas.', 1),
                    ('Pedir reseña después de la visita', 'Solo si la visita fue bien.', 0)]},
    'taller': {
        'marca': 'Tu taller', 'fichas': 'Vehículos', 'agenda': 'Taller',
        'convs': [('Javier M.', 'ok', 'Presupuesto', '¿Pastillas de freno?'),
                  ('Lucía R.', 'cita', 'Listo', '¿Está listo mi coche?'),
                  ('Pedro S.', 'esc', 'Jefe de taller', 'Ruido raro en la dirección'),
                  ('+34 6•• ••• 208', 'ok', 'Respondido', '¿Abrís el sábado?'),
                  ('Ana T.', 'cita', 'Cita', 'Pre-ITV el miércoles')],
        'hilo': [('in', 'Buenas, ¿cuánto me cobráis por cambiar las pastillas de freno?'), ('out', '¡Buenas! ¿Me dices marca, modelo y año del coche?'),
                 ('in', 'Seat León de 2019'), ('out', 'Te paso el presupuesto con pastillas delanteras y mano de obra. ¿Te reservo hueco?'),
                 ('in', 'Miércoles a las 9. Matrícula 1234 KLM'), ('out', 'Reservado: miércoles 9:00, Seat León 1234 KLM.')],
        'tag': 'Presupuesto y cita creados · Seat León 1234 KLM',
        'kpis': [('Coches en taller hoy', '14'), ('Citas reservadas por el agente', '9'), ('Presupuestos enviados', '17'), ('Avisos «coche listo»', '11')],
        'agenda_cols': ['Entrada', 'Cliente', 'Vehículo', 'Trabajo', 'Centro', 'Estado'],
        'agenda_rows': [['Mié 9:00', 'Javier Martín', 'Seat León · 1234 KLM', 'Pastillas de freno', 'Alcorcón', ('cita', 'Por el agente')],
                        ['Mié 9:30', 'Ana Torres', 'Toyota Yaris · 5678 HJK', 'Pre-ITV', 'Alcorcón', ('ok', 'En taller')],
                        ['Mié 10:00', 'Lucía Romero', 'VW Golf · 9012 LMN', 'Revisión', 'Móstoles', ('ok', 'Listo para recoger')],
                        ['Mié 11:30', 'Pedro Sanz', 'Kia Ceed · 3456 GHT', 'Dirección', 'Móstoles', ('esc', 'Diagnóstico')],
                        ['Mié 16:30', 'Raúl Gil', 'Ford Focus · 7890 JKL', 'Neumáticos', 'Alcorcón', ('cita', 'Por el agente')]],
        'fichas_cols': ['Matrícula', 'Vehículo', 'Cliente', 'Último trabajo', 'Próxima ITV', 'Origen'],
        'fichas_rows': [['1234 KLM', 'Seat León 2019', 'Javier Martín', 'Pastillas (hoy)', 'Mar 2027', 'WhatsApp'],
                        ['5678 HJK', 'Toyota Yaris 2016', 'Ana Torres', 'Pre-ITV (hoy)', 'Nov 2026', 'Google'],
                        ['9012 LMN', 'VW Golf 2021', 'Lucía Romero', 'Revisión 30.000 km', 'May 2027', 'WhatsApp'],
                        ['3456 GHT', 'Kia Ceed 2018', 'Pedro Sanz', 'Dirección (en curso)', 'Ene 2027', 'Recomendación']],
        'toggles': [('Pedir marca, modelo y matrícula', 'Antes de dar cualquier precio.', 1),
                    ('Reservar en la agenda de cada centro', 'Según el tipo de trabajo.', 1),
                    ('Avisar cuando el coche está listo', 'En cuanto tu equipo lo marca como terminado.', 1),
                    ('Recordatorio de ITV y revisiones', 'Un mes antes, con hueco para reservar.', 1),
                    ('Pedir reseña al recoger el coche', 'Solo si el trabajo fue bien.', 0)]},
    'autoescuela': {
        'marca': 'Tu autoescuela', 'fichas': 'Alumnos', 'agenda': 'Prácticas',
        'convs': [('Marta R.', 'cita', 'Matrícula', 'Pack de 15 prácticas'),
                  ('Iván G.', 'ok', 'Respondido', '¿Precio del carné A2?'),
                  ('Sara L.', 'cita', 'Cambiada', 'Cambiar la práctica del martes'),
                  ('+34 6•• ••• 731', 'ok', 'Respondido', '¿El teórico es online?'),
                  ('Diego P.', 'esc', 'Secretaría', 'Fecha de examen')],
        'hilo': [('in', 'Hola! Cuánto cuesta sacarse el B con vosotros?'), ('out', '¡Hola! Tenemos tres packs con teórico y prácticas. Te mando el precio de cada uno.'),
                 ('in', 'Me interesa el de 15 prácticas'), ('out', 'Para matricularte, pásate con el DNI. ¿Te va bien el viernes a las 18:00?'),
                 ('in', 'Sí. Soy Marta Ruiz'), ('out', 'Apuntada, Marta: viernes a las 18:00 en secretaría, pack de 15 prácticas.')],
        'tag': 'Alumna creada · pack de 15 prácticas · origen: Instagram',
        'kpis': [('Prácticas esta semana', '64'), ('Reservadas o cambiadas por chat', '18'), ('Matrículas de la semana', '7'), ('En seguimiento', '12')],
        'agenda_cols': ['Cuándo', 'Alumno', 'Tipo', 'Profesor', 'Vehículo', 'Estado'],
        'agenda_rows': [['Lun 8:00', 'Sara López', 'Práctica B', 'Javier', 'Clio · 2233 MNB', ('cita', 'Cambiada por chat')],
                        ['Lun 9:00', 'Iván García', 'Práctica A2', 'Rocío', 'MT-07', ('ok', 'Confirmada')],
                        ['Lun 18:00', 'Marta Ruiz', 'Matrícula', 'Secretaría', 'No aplica', ('cita', 'Por el agente')],
                        ['Mar 10:00', 'Diego Peña', 'Examen práctico', 'Javier', 'Clio · 2233 MNB', ('esc', 'Secretaría')],
                        ['Mar 17:00', 'Lara Gil', 'Práctica B', 'Rocío', 'Ibiza · 4455 KJH', ('ok', 'Confirmada')]],
        'fichas_cols': ['Alumno', 'Pack', 'Prácticas hechas', 'Teórico', 'Examen', 'Origen'],
        'fichas_rows': [['Marta Ruiz', '15 prácticas', '0 / 15', 'Pendiente', 'Sin fecha', 'Instagram'],
                        ['Sara López', '20 prácticas', '12 / 20', 'Aprobado', 'Dic 2026', 'WhatsApp'],
                        ['Iván García', 'A2', '5 / 10', 'Aprobado', 'Sin fecha', 'Google'],
                        ['Diego Peña', '15 prácticas', '15 / 15', 'Aprobado', 'Martes', 'Recomendación']],
        'toggles': [('Contestar precios y packs', 'Con lo que incluye cada uno.', 1),
                    ('Reservar la visita de matrícula', 'En los huecos de secretaría.', 1),
                    ('Cambiar prácticas por chat', 'Solo con 24 h de antelación.', 1),
                    ('Seguimiento a quien no se matriculó', 'A los 3 días, con lo que preguntó.', 1),
                    ('Avisos de examen', 'El día antes, con hora y lugar.', 0)]},
    'compraventa': {
        'marca': 'Tu compraventa', 'fichas': 'Compradores', 'agenda': 'Visitas',
        'convs': [('Miguel T.', 'esc', 'Tasación', 'Entrega su León de 2015'),
                  ('Javier Gómez', 'cita', 'Visita', 'Golf blanco · lunes 17:00'),
                  ('Álvaro S.', 'ok', 'Respondido', '¿SUV por menos de 15.000 €?'),
                  ('+34 6•• ••• 519', 'ok', 'Respondido', '¿Motos para el A2?'),
                  ('Nerea P.', 'esc', 'Comercial', 'Financiación a 60 meses')],
        'hilo': [('in', 'Hola, ¿sigue disponible el Golf blanco de 2019?'), ('out', 'Sí: Golf 1.5 TSI de 2019, 68.000 km, 16.900 €. Revisado y con un año de garantía.'),
                 ('in', '¿Se puede ver mañana por la tarde?'), ('out', 'Claro: lunes a las 17:00 o a las 18:30, o martes a las 17:30.'),
                 ('in', 'Lunes a las 17. Soy Javier Gómez'), ('out', 'Hecho, Javier: lunes a las 17:00 para ver el Golf. Te lo recuerdo por la mañana.')],
        'tag': 'Visita creada · VW Golf 2019 · origen: anuncio',
        'kpis': [('Contactos esta semana', '46'), ('Visitas citadas por el agente', '12'), ('Pasados al comercial', '9'), ('Tasaciones pedidas', '5')],
        'agenda_cols': ['Cuándo', 'Comprador', 'Vehículo', 'Motivo', 'Comercial', 'Estado'],
        'agenda_rows': [['Lun 17:00', 'Javier Gómez', 'VW Golf 2019 · 16.900 €', 'Ver y probar', 'Rubén', ('cita', 'Por el agente')],
                        ['Lun 18:30', 'Nerea Prieto', 'Toyota C-HR 2020 · 21.500 €', 'Financiación', 'Rubén', ('esc', 'Comercial')],
                        ['Mar 10:00', 'Miguel Torres', 'Seat León 2015 (el suyo)', 'Tasación', 'Ana', ('esc', 'Tasador')],
                        ['Mar 12:00', 'Álvaro Sanz', 'Kia Sportage 2018 · 14.900 €', 'Ver y probar', 'Ana', ('ok', 'Confirmada')],
                        ['Mar 17:30', 'Lucía Vega', 'Yamaha MT-07 2021 · 6.400 €', 'Ver y probar', 'Rubén', ('cita', 'Por el agente')]],
        'fichas_cols': ['Comprador', 'Le interesa', 'Presupuesto', 'Financia', 'Entrega su coche', 'Origen'],
        'fichas_rows': [['Javier Gómez', 'VW Golf 2019', 'Hasta 17.000 €', 'Sí', 'Seat Ibiza 2012', 'Anuncio'],
                        ['Nerea Prieto', 'Toyota C-HR 2020', 'Cuota de 300 €', 'Sí', 'No', 'WhatsApp'],
                        ['Álvaro Sanz', 'SUV', 'Hasta 15.000 €', 'Por ver', 'No', 'Google'],
                        ['Lucía Vega', 'Moto A2', 'Hasta 7.000 €', 'No', 'No', 'Instagram']],
        'toggles': [('Contestar con el stock de tu web', 'Precio, año y kilómetros de cada vehículo.', 1),
                    ('Citar visitas y pruebas', 'En los huecos de la exposición.', 1),
                    ('Recordatorio de la visita', 'Esa misma mañana, con opción de cambiarla.', 1),
                    ('Pasar financiación y tasación al comercial', 'Con los datos ya recogidos.', 1),
                    ('Avisar si entra un coche parecido', 'A quien preguntó por uno que ya se vendió.', 0)]},
    'academia': {
        'marca': 'Tu academia', 'fichas': 'Alumnos', 'agenda': 'Pruebas',
        'convs': [('Pablo M.', 'esc', 'Secretaría', '¿Convalidan el B2 oficial?'),
                  ('Lucía Ferrer', 'cita', 'Prueba', 'Prueba de nivel · martes 18:00'),
                  ('Sergio R.', 'ok', 'Respondido', '¿Temario de Policía Nacional?'),
                  ('+34 6•• ••• 384', 'ok', 'Respondido', '¿Horarios de tarde?'),
                  ('Elena V.', 'cita', 'Matrícula', 'Grupo de francés A2')],
        'hilo': [('in', 'Hola, ¿cuánto cuesta el inglés para sacarme el B2?'), ('out', 'El B2 es en grupo, 4 horas a la semana. Te paso la cuota y la matrícula. ¿Qué nivel tienes ahora?'),
                 ('in', 'Creo que un B1'), ('out', 'Lo mejor es la prueba de nivel: es gratis. ¿Te va el martes a las 18:00?'),
                 ('in', 'Sí. Me llamo Lucía Ferrer'), ('out', 'Apuntada, Lucía: prueba de nivel el martes a las 18:00.')],
        'tag': 'Prueba de nivel creada · inglés B2 · origen: Google',
        'kpis': [('Interesados esta semana', '37'), ('Pruebas de nivel reservadas', '14'), ('Matrículas de la semana', '9'), ('En seguimiento', '11')],
        'agenda_cols': ['Cuándo', 'Alumno', 'Curso', 'Tipo', 'Profesor', 'Estado'],
        'agenda_rows': [['Mar 18:00', 'Lucía Ferrer', 'Inglés B2', 'Prueba de nivel', 'Kate', ('cita', 'Por el agente')],
                        ['Mar 19:00', 'Elena Vidal', 'Francés A2', 'Clase de prueba', 'Claire', ('ok', 'Confirmada')],
                        ['Mié 17:00', 'Sergio Ruiz', 'Policía Nacional', 'Entrevista', 'Andrés', ('cita', 'Por el agente')],
                        ['Mié 18:30', 'Pablo Marín', 'Inglés C1', 'Convalidación', 'Secretaría', ('esc', 'Secretaría')],
                        ['Jue 19:30', 'Irene Gil', 'Alemán A1', 'Prueba de nivel', 'Jonas', ('ok', 'Confirmada')]],
        'fichas_cols': ['Alumno', 'Curso de interés', 'Nivel', 'Grupo', 'Estado', 'Origen'],
        'fichas_rows': [['Lucía Ferrer', 'Inglés B2', 'B1 (por confirmar)', 'Sin grupo', 'Prueba el martes', 'Google'],
                        ['Sergio Ruiz', 'Policía Nacional', 'No aplica', 'Enero', 'Interesado', 'Instagram'],
                        ['Elena Vidal', 'Francés A2', 'A1', 'Martes y jueves', 'Matriculada', 'WhatsApp'],
                        ['Pablo Marín', 'Inglés C1', 'B2 oficial', 'Sin grupo', 'Secretaría', 'Recomendación']],
        'toggles': [('Contestar precios y horarios', 'Con la matrícula y lo que incluye cada curso.', 1),
                    ('Reservar la prueba de nivel', 'En los huecos de cada profesor.', 1),
                    ('Recordatorio de la prueba o la clase', 'El mismo día, con opción de cambiarla.', 1),
                    ('Seguimiento a quien no se matriculó', 'Antes de que empiece el grupo.', 1),
                    ('Avisar de plazas libres', 'A quien se quedó sin grupo.', 0)]},
}

CRM_PASOS = {
    'clinica': [(0, 'Nuevo contacto: Laura Gómez · WhatsApp'), (2, 'Interés: limpieza · tarde'), (3, 'Cita creada: jueves 17:00 · Chamberí'),
                (4, 'Recordatorio enviado · cita confirmada'), (5, 'Aviso a recepción: duda sobre las encías')],
    'taller': [(0, 'Nuevo contacto: WhatsApp'), (1, 'Vehículo: Seat León 2019'), (3, 'Cita: miércoles 9:00 · 1234 KLM'),
               (4, 'Estado: listo para recoger · aviso enviado'), (5, 'Al jefe de taller: ruido en la dirección')],
    'autoescuela': [(0, 'Nuevo interesado: WhatsApp · 22:55'), (1, 'Interés: pack de 15 prácticas'), (3, 'Alumna creada: Marta Ruiz · matrícula viernes'),
                    (4, 'Recordatorio enviado: traer DNI'), (5, 'A secretaría: teórico suspendido en otra autoescuela')],
    'compraventa': [(0, 'Nuevo comprador: WhatsApp · 22:30'), (1, 'Interés: VW Golf 2019 · 16.900 €'), (3, 'Visita: lunes 17:00 · ver y probar el Golf'),
                    (4, 'Recordatorio enviado · visita confirmada'), (5, 'Al comercial: tasación del Ibiza y financiación')],
    'academia': [(0, 'Nuevo interesado: WhatsApp · 21:50'), (1, 'Interés: inglés B2 · dice tener B1'), (3, 'Prueba de nivel: martes 18:00'),
                 (4, 'Recordatorio enviado · prueba confirmada'), (5, 'A secretaría: descuento por hermanos')],
}


def _app(k, idx):
    P = PANELES[k]
    pid = lambda t: f'p-{k}-{t}'
    side = (f'<span data-tab="{pid("conv")}" class="on">Conversaciones</span><span data-tab="{pid("agenda")}">{E(P["agenda"])}</span>'
            f'<span data-tab="{pid("fichas")}">{E(P["fichas"])}</span><span>Campañas</span><span data-tab="{pid("agente")}">Agente</span>')
    ON = ' class="on"'
    convs = ''.join(f'<div{ON if i == 1 else ""}><b>{E(n)} <span class="state {c}">{E(s)}</span></b>{E(t)}</div>' for i, (n, c, s, t) in enumerate(P['convs']))
    hilo = ''.join(f'<div class="b {"in" if d == "in" else "out"}">{E(t)}</div>' for d, t in P['hilo'])
    kp = ''.join(f'<div class="kpi"><small>{E(a)}</small><strong>{E(b)}</strong></div>' for a, b in P['kpis'])
    def tabla(cols, rows):
        th = ''.join(f'<th>{E(c)}</th>' for c in cols)
        tr = ''
        for r in rows:
            celdas = ''
            for j, c in enumerate(r):
                if isinstance(c, tuple):
                    celdas += f'<td><span class="state {c[0]}">{E(c[1])}</span></td>'
                else:
                    celdas += f'<td>{"<b>" + E(c) + "</b>" if j == 0 else E(c)}</td>'
            tr += f'<tr>{celdas}</tr>'
        return f'<div class="tbl-wrap"><table class="tbl"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'
    tog = ''.join(f'<div class="toggle"><span><b>{E(a)}</b>{E(b)}</span><i class="sw{"" if on else " off"}"></i></div>' for a, b, on in P['toggles'])
    tabs = (f'<div class="tabs" role="tablist"><button role="tab" aria-selected="true" aria-controls="{pid("conv")}">Conversaciones</button>'
            f'<button role="tab" aria-selected="false" aria-controls="{pid("agenda")}">{E(P["agenda"])}</button>'
            f'<button role="tab" aria-selected="false" aria-controls="{pid("fichas")}">{E(P["fichas"])}</button>'
            f'<button role="tab" aria-selected="false" aria-controls="{pid("agente")}">Agente</button></div>')
    return f'''<div class="app-wrap" data-panel="{k}"{"" if idx == 0 else " hidden"}>{tabs}
<div class="app"><div class="app-bar"><i></i><i></i><i></i><span>CRM de {E(P["marca"].replace("Tu ", "tu "))} · hecho por Zenia</span></div>
<div class="app-body"><div class="app-side"><b>{MARK}{E(P["marca"])}</b>{side}</div>
<div class="app-main">
<div class="app-panel" id="{pid("conv")}" role="tabpanel"><div class="convs"><div class="convs-list">{convs}</div><div class="thread">{hilo}<span class="tag">{E(P["tag"])}</span></div></div></div>
<div class="app-panel" id="{pid("agenda")}" role="tabpanel" hidden><div class="kpis">{kp}</div>{tabla(P["agenda_cols"], P["agenda_rows"])}</div>
<div class="app-panel" id="{pid("fichas")}" role="tabpanel" hidden>{tabla(P["fichas_cols"], P["fichas_rows"])}</div>
<div class="app-panel" id="{pid("agente")}" role="tabpanel" hidden><div class="toggles">{tog}</div></div>
</div></div></div></div>'''


def producto(claves):
    seg = ''
    if len(claves) > 1:
        seg = '<div class="seg seg-panel" role="group" aria-label="Ver el CRM de">' + ''.join(
            f'<button type="button" data-panel="{k}" aria-pressed="{"true" if i == 0 else "false"}">{E(NICHOS[k]["sector"])}</button>' for i, k in enumerate(claves)) + '</div>'
    apps = ''.join(_app(k, i) for i, k in enumerate(claves))
    sub = ('Cada negocio tiene su CRM: con los campos, los estados y las vistas de su sector, y conectado a su WhatsApp y a su agenda. Cambia de sector y mira cómo cambia.'
           if len(claves) > 1 else 'Con los campos, los estados y las vistas de tu sector, conectado a tu WhatsApp y a tu agenda. Lo que pasa en el chat entra solo.')
    return f'''<section class="band" id="producto"><div class="wrap">
<div class="head center"><span class="label">La memoria de tu oficina · CRM a tu medida</span><h2>Tu CRM, hecho para tu negocio y conectado a tu WhatsApp</h2>
<p class="lead">{sub}</p></div>
{seg}{apps}
<div class="crm-points">
<div><b>A tu medida</b><span>Tus campos (tratamiento, matrícula, pack), tus estados y tus vistas. No una plantilla.</span></div>
<div><b>Integrado</b><span>WhatsApp, agenda y tu programa actual: cada conversación, cita y aviso entra solo.</span></div>
<div><b>Tuyo</b><span>Tu equipo entra en cualquier chat, ve todo el historial y los datos son de tu negocio.</span></div></div>
<p class="app-note">Panel con datos de ejemplo.</p>
</div></section>
'''


CASO_MF_DESTACADO = '''<style>.cv{display:grid;grid-template-columns:minmax(0,280px) minmax(0,1fr);gap:clamp(24px,4.5vw,60px);align-items:center;margin-top:48px;padding:clamp(18px,3vw,34px);border:1px solid var(--line);border-radius:24px;background:var(--surface)}.cv-vid{position:relative;aspect-ratio:9/16;border-radius:18px;overflow:hidden;background:#030b1a;box-shadow:0 30px 80px rgba(0,0,0,.45)}.cv-vid video{width:100%;height:100%;object-fit:cover;display:block}.cv-play{position:absolute;inset:0;display:grid;place-items:center;background:linear-gradient(180deg,transparent 55%,rgba(0,0,0,.4));border:0;cursor:pointer;color:#fff;padding:0}.cv-play span{width:76px;height:76px;border-radius:50%;background:rgba(10,15,26,.45);border:1.5px solid rgba(255,255,255,.7);display:grid;place-items:center}.cv-play svg{width:26px;height:26px;margin-left:4px}.cv-txt h3{font-size:clamp(1.5rem,2.7vw,2.15rem);line-height:1.14;letter-spacing:-.02em}.cv-txt p{color:var(--ink-2);margin:14px 0 0;max-width:54ch}.cv-go{display:inline-block;margin-top:22px;color:var(--accent);font-weight:700;text-decoration:none}.cv+.cases{margin-top:18px}@media(max-width:760px){.cv{grid-template-columns:1fr}.cv-vid{width:100%;max-width:290px;margin:0 auto}}</style>
<div class="cv"><div class="cv-vid"><video playsinline preload="none" poster="/assets/video/caso-migrafacil-poster.jpg" aria-label="Vídeo del caso Migrafácil, 41 segundos"><source src="/assets/video/caso-migrafacil.mp4" type="video/mp4"></video><button class="cv-play" type="button" aria-label="Reproducir el vídeo del caso Migrafácil" onclick="var v=this.previousElementSibling;v.controls=true;v.play();this.remove()"><span><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4l14 8-14 8z"/></svg></span></button></div>
<div class="cv-txt"><span class="label">Migrafácil · caso en vídeo</span><h3>Había medio millón de euros en los comentarios. Y nadie los estaba leyendo.</h3>
<p>Un vídeo con 586.000 vistas y cientos de personas pidiendo información que nadie alcanzaba a responder. Leímos los 941 comentarios con IA, encontramos 175 personas con intención real y construimos el agente y el CRM que hoy las atienden.</p>
<div class="case-nums"><div><b>941</b><span>comentarios leídos con IA</span></div><div><b>175</b><span>personas con intención real</span></div><div><b>&lt; 1 min</b><span>de respuesta, 24/7</span></div></div>
<a class="cv-go" href="/es/caso-migrafacil.html">Ver el caso →</a></div></div>
'''


def casos():
    return '''<section class="band" id="casos"><div class="wrap">
<div class="head"><span class="label">Casos</span><h2>Ya funciona en negocios reales</h2></div>
''' + CASO_MF_DESTACADO + '''<div class="cases">
<a class="case" href="/es/caso-global-watch-buyers.html"><div class="case-img" style="background-image:url(/cases/img/gwb-agente-poster.webp)" role="img" aria-label="El agente de Global Watch Buyers atendiendo por WhatsApp"></div>
<div class="case-txt"><span class="label">Global Watch Buyers</span><h3>Vendedores de relojes de lujo de 33 países, atendidos por WhatsApp</h3>
<p>Páginas en 13 idiomas, WhatsApp con cualificación y un agente de IA que contesta, cualifica y agenda.</p>
<div class="case-nums"><div><b>831</b><span>conversaciones</span></div><div><b>33</b><span>países</span></div><div><b>10 de 12</b><span>contactos de anuncios con reloj premium</span></div></div>
<div class="case-go">Ver el caso →</div></div></a>
<a class="case" href="/es/caso-throwin-salt-gaia.html"><div class="case-img" style="background-image:url(/cases/img/ts-gaia-chat.webp)" role="img" aria-label="Gaia, el agente de Throwin' Salt, en WhatsApp"></div>
<div class="case-txt"><span class="label">Throwin’ Salt Co.</span><h3>Relojes de alta gama publicados en eBay desde WhatsApp</h3>
<p>Gaia prepara cada anuncio con título, fotos y precio, y lo publica cuando el equipo dice «publica».</p>
<div class="case-nums"><div><b>54</b><span>relojes en 4 semanas</span></div><div><b>23</b><span>en un solo día</span></div><div><b>2 M$</b><span>de inventario en eBay</span></div></div>
<div class="case-go">Ver el caso →</div></div></a>
</div></div></section>
'''


def integraciones():
    ico = {n: s for n, s in INTEG}
    def nodo(n, s=None):
        s = s or ico.get(n, '')
        return f'<div class="hub-node"><i>{s}</i>{E(n)}</div>'
    cal = '<svg viewBox="0 0 24 24" fill="none" stroke="#006BFF" stroke-width="2.4"><circle cx="12" cy="12" r="8"/><path d="M15.5 9a4.5 4.5 0 1 0 0 6"/></svg>'
    izq = nodo('WhatsApp Business API') + nodo('Google Calendar') + nodo('Calendly', cal)
    der = nodo('HubSpot') + nodo('Zoho CRM') + nodo('Odoo')
    return f'''<section class="band alt"><div class="wrap">
<div class="head center"><span class="label">Integraciones</span><h2>Se conecta con lo que ya usas</h2>
<p class="lead">Sin cambiar de programa: el agente trabaja sobre tu WhatsApp, tu agenda y tu CRM. Si usas otra herramienta, la miramos.</p></div>
<div class="hub"><div class="hub-col">{izq}</div><div><div class="hub-core">{MARK_SOLO}</div><p class="hub-cap">Zenia</p></div><div class="hub-col">{der}</div></div>
</div></section>
'''


def precio_bloque(negocio='negocio', lo_tuyo='tu información', persona='cliente', caso=None):
    """Precio en prosa, a dos columnas. Vacío si MOSTRAR_PRECIO es False."""
    if not MOSTRAR_PRECIO:
        return ''
    a, o = PRECIOS['agente'], PRECIOS['oficina']
    caso = f'<li><span><b>Casos reales</b>{E(caso)}</span></li>' if caso else ''
    return f'''<section class="band" id="precio"><div class="wrap"><div class="price">
<div><span class="label">Precio</span><h2>Tu oficina empieza por un puesto, desde {E(euros(a["mes"]))} al mes</h2>
<p class="lead">Montar agentes así suele costar miles de euros. Lo hacemos por menos porque los construimos sobre tu web en días, no en meses. Y antes de pagar nada, te preparamos la demo con la web de tu {E(negocio)} en 48 horas.</p>
<p class="muted" style="margin:16px 0 0;max-width:58ch">Precios sin IVA. El primer mes de cuota es gratis y el compromiso mínimo es de tres meses.</p>
<div class="btns"><a class="btn btn-white" href="#demo">Pide tu demo en 48 h</a><a class="btn btn-wa" href="{E(wa(f'Hola, quiero ver Zenia para mi {negocio}'))}" target="_blank" rel="noopener">{WA_ICO}Escríbenos por WhatsApp</a></div></div>
<ul><li><span><b>Un puesto: {E(a["nombre"].lower().replace("whatsapp", "WhatsApp"))}</b>{E(euros(a["alta"]))} de puesta en marcha y {E(euros(a["mes"]))} al mes, para una sede. Con dos o tres sedes, {E(euros(a["alta_sedes"]))} y {E(euros(a["mes_sedes"]))} al mes. Contesta en segundos con {E(lo_tuyo)}, cierra la visita y lo deja todo en tu CRM.</span></li>
<li><span><b>{E(o["nombre"])}: cuatro puestos</b>{E(euros(o["alta"]))} de puesta en marcha y {E(euros(o["mes"]))} al mes. Montamos hasta cuatro agentes conectados a lo tuyo y trabajando juntos: WhatsApp, agenda, seguimiento comercial y memoria de cada {E(persona)}.</span></li>
<li><span><b>Oficina a medida</b>Más puestos o sistemas hechos para tu negocio: inventario, contenido, informes o facturación. Con propuesta cerrada después de la demo.</span></li>
{caso}</ul>
</div></div></section>
'''


def precio_nicho(n):
    if not n.get('precio'):
        return ''
    return precio_bloque(n['sector'].lower(), n.get('lo_tuyo', 'tu información'), n['persona'], n['precio'].get('caso'))


def ingeniero(lo='tu stock o tu agenda', quien='clientes'):
    """El bloque diferencial: un ingeniero de Zenia dentro de tu negocio (id «como-trabajamos»)."""
    hace = [('Entiende cómo atiendes hoy', f'Qué te preguntan tus {quien}, quién contesta, a qué hora y dónde se pierden las conversaciones.'),
            ('Monta los agentes sobre lo tuyo', f'Sobre {lo}, tus precios y tu web. Nada de plantillas genéricas.'),
            ('Los prueba contigo', 'Antes de activarlos, repasa contigo lo que dicen, con preguntas reales de tu negocio.'),
            ('Los ajusta cada semana', f'Con lo que de verdad preguntan tus {quien}: lo que falla se corrige y lo que falta se añade.')]
    li = ''.join(f'<li><span><b>{E(a)}</b>{E(b)}</span></li>' for a, b in hace)
    return f'''<section class="band" id="como-trabajamos"><div class="wrap"><div class="price ing">
<div><span class="label">Un ingeniero dentro de tu negocio</span><h2>No te dejamos una herramienta: nos quedamos hasta que funciona</h2>
<p class="lead">Tu ingeniero de Zenia trabaja como uno más de tu equipo. Se mete en tu negocio, monta tu oficina de agentes de IA sobre lo que ya tienes y se hace cargo de que funcione.</p>
<div class="cargo"><b>De qué se hace cargo</b><p>De que funcione. Si algo falla, lo arregla él, no tú. Y es tu contacto directo: le escribes por WhatsApp y te contesta alguien que conoce tu negocio.</p></div>
<div class="btns"><a class="btn btn-white" href="#demo">Pide tu demo en 48 h</a></div></div>
<div><p class="ing-h">Qué hace</p><ul>{li}</ul></div>
</div></div></section>
'''


def pasos(quien='clientes', persona='cliente'):
    ps = [('Demo con tu web en 48 h', f'Nos dejas tu web y en 48 horas tienes un agente con tu información, para probarlo desde el móvil como lo haría uno de tus {quien}.'),
          ('Montamos el primer puesto contigo', 'Lo conectamos a tu WhatsApp, tu agenda y tu CRM. Antes de activarlo, repasas con tu ingeniero todo lo que dice.'),
          ('Tu oficina crece', f'Lo ajustamos cada semana con lo que de verdad preguntan tus {quien}. Cuando el WhatsApp va solo, sumamos puestos: la agenda, el seguimiento comercial y la memoria de cada {persona}.')]
    cards = ''.join(f'<div class="pain"><b>{i:02d}</b><h3>{E(a)}</h3><p>{E(b)}</p></div>' for i, (a, b) in enumerate(ps, 1))
    return f'''<section class="band" id="pasos"><div class="wrap"><div class="head"><span class="label">Cómo trabajamos</span><h2>De la demo a tu oficina, en tres pasos</h2></div>
<div class="pains">{cards}</div></div></section>
'''


def confianza():
    pts = [('API oficial de WhatsApp Business', 'Trabajamos con la API oficial que Meta ofrece a las empresas para su WhatsApp.'),
           ('Lo revisas antes de activarlo', 'Repasamos contigo todo lo que va a decir el agente: precios, horarios y normas. Sin tu visto bueno, no habla con nadie.'),
           ('Lo que no sabe, no se lo inventa', 'Lo pasa a una persona de tu equipo, con la conversación entera delante.'),
           ('No se hace pasar por una persona', 'Si alguien pregunta, dice que es el asistente del negocio y le ofrece hablar con alguien del equipo.')]
    cards = ''.join(f'<div class="feat"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in pts)
    return f'''<section class="band" id="confianza"><div class="wrap"><div class="head"><span class="label">Confianza</span><h2>Nada sale a tus clientes sin que lo hayas visto</h2></div>
<div class="feats cuatro">{cards}</div></div></section>
'''


def problema_portada():
    return '''<section class="band"><div class="wrap"><div class="head center"><span class="label">El problema</span>
<h2>Tu negocio tiene más trabajo que manos</h2>
<p class="lead">Un cliente escribe a las 22:40 y nadie contesta. El seguimiento se queda sin hacer. Lo que sabes de cada cliente vive en la cabeza de alguien. No faltan clientes: faltan puestos que nadie cubre.</p></div></div></section>
'''


def franja_cifras():
    """Magnitudes de los casos publicados en esta web (cada cifra está en la página de su caso) y una de la
    oficina propia. Regla de Fabrizzio (4-dic-2026): enseñar operaciones grandes, siempre con cifras reales."""
    st = [('Throwin’ Salt', '2 M$', 'de inventario de relojes de lujo publicado en eBay desde un WhatsApp'),
          ('Migrafácil', '525.000 €', 'de demanda potencial sin atender: 175 personas con intención real, encontradas al leer 941 comentarios. No son ventas'),
          ('Global Watch Buyers', '33', 'países desde los que escriben vendedores de relojes de lujo: 831 conversaciones de WhatsApp'),
          ('Global Watch Buyers', '2.900', 'páginas de venta publicadas en 13 idiomas'),
          ('Croian & Hein', '1.000+', 'vinos raros catalogados, de 1815 a 2024, para el mercado suizo'),
          ('Nuestra oficina', '1.420', 'correos personalizados en 30 días, y 355 vídeos en una semana')]
    cel = ''.join(f'<div class="stat"><small>{E(a)}</small><strong>{E(b)}</strong><span>{E(c)}</span></div>' for a, b, c in st)
    return f'''<section class="band"><div class="wrap">
<div class="head center"><span class="label">En cifras</span><h2>Lo que ya mueven las oficinas que hemos montado</h2>
<p class="lead">Cifras de los casos publicados en esta web y de nuestra propia oficina.</p></div>
<div class="stats seis mag">{cel}</div>
<p class="app-note">Casos: cifras de sus páginas en esta web. Nuestra oficina: del 3 de noviembre al 3 de diciembre de 2026.</p>
</div></section>
'''


# ---------------------------------------------------------------- la oficina (4-dic-2026)
# Los doce puestos de la oficina propia de Zenia, los mismos del reel «Habla la oficina de Zenia». Las cifras son
# de la operación real y llevan fecha en la nota de la sección: actualizarlas o quitarlas cuando caduquen.
PUESTOS = [
    ('Respuestas', 'Contesta en minutos a quien nos escribe.', None),
    ('Prospección', 'Busca negocios como los que ya nos compran.', None),
    ('Correo', 'Escribe a cada negocio con lo suyo.', '1.420 correos en 30 días'),
    ('Vídeo', 'Graba un vídeo para cada negocio.', '355 vídeos en una semana'),
    ('Demos', 'Monta la demo con el stock real de cada negocio.', '12 demos en marcha'),
    ('Contenido', 'Prepara y publica en redes.', None),
    ('SEO', 'Escribe y revisa las páginas para Google y ChatGPT.', None),
    ('Informes', 'Cada lunes, los números de la semana.', None),
    ('Facturas', 'A fin de mes, preparadas.', None),
    ('Avisos', 'Cada contacto nuevo, al móvil al momento.', None),
    ('Vigilancia', 'Comprueba cada día que todo sigue funcionando.', None),
]


def video_oficina():
    """La oficina de Zenia en vídeo (el reel del 4-dic-2026): bucle mudo de 12 s y, al pulsar, el reel entero con sonido."""
    return '''<div class="hero-ofi"><div class="ofi-vid">
<video muted loop autoplay playsinline preload="metadata" poster="/assets/video/oficina-zenia-poster.jpg" aria-label="La oficina de Zenia en 3D: doce puestos de trabajo, cada uno con su agente de IA"><source src="/assets/video/oficina-zenia-loop.mp4" type="video/mp4"></video>
<button class="ofi-sonido" type="button" data-full="/assets/video/oficina-zenia.mp4" onclick="var v=this.parentNode.querySelector('video');v.loop=false;v.muted=false;v.controls=true;v.src=this.dataset.full;v.play();this.remove()">''' + PLAY + '''Ver con sonido · 77 s</button></div>
<p class="seg-note">La oficina que lleva Zenia, contada por ella misma.</p></div>'''


def oficina():
    """Sección «La oficina» de la portada (id «oficina»): los doce puestos de la oficina propia, con la memoria destacada."""
    cel = '<div class="feat mem"><small>En el centro</small><h3>Memoria</h3><p>Todo lo que pasa se queda apuntado. No se escapa un cliente por un despiste.</p></div>'
    cel += ''.join(f'<div class="feat"><h3>{E(a)}</h3><p>{E(b)}</p>{f"<em>{E(c)}</em>" if c else ""}</div>' for a, b, c in PUESTOS)
    return f'''<section class="band" id="oficina"><div class="wrap"><div class="head"><span class="label">La oficina de IA</span>
<h2>No es un chat. Son puestos de trabajo.</h2>
<p class="lead">Zenia funciona con su propia oficina: doce puestos, cada uno con su agente de IA, y una memoria común en el centro. La montaron nuestros ingenieros metiéndose en el negocio hasta que funcionó. Así montamos la tuya.</p></div>
<div class="feats doce">{cel}</div>
<p class="app-note">Los doce puestos de la oficina de Zenia. Cifras de nuestra operación, del 3 de noviembre al 3 de diciembre de 2026.</p>
</div></section>
'''


def oficina_nicho(n):
    """La oficina en una página de nicho (id «oficina»): los cuatro puestos de la «Oficina de IA» con lo suyo."""
    lo, per, sec = n.get('lo_tuyo', 'tu información'), n['persona'], n['sector'].lower()
    ps = [('Respuestas', f'Contesta el WhatsApp en segundos con {lo}, también de noche y en fin de semana.'),
          ('Agenda', 'Cierra la cita o la visita y la apunta en tu calendario, sin que nadie de tu equipo tenga que intervenir.'),
          ('Seguimiento', f'Vuelve a escribir al {per} que preguntó y no contestó, antes de que se enfríe.'),
          ('Memoria', f'Guarda en tu CRM lo que pasa con cada {per}: qué pidió, qué se le dijo y qué queda pendiente.')]
    cel = ''.join(f'<div class="feat"><small>Puesto {i}</small><h3>{E(a)}</h3><p>{E(b)}</p></div>' for i, (a, b) in enumerate(ps, 1))
    return f'''<section class="band" id="oficina"><div class="wrap"><div class="head"><span class="label">La oficina de tu {E(sec)}</span>
<h2>Empiezas con un puesto. La oficina crece contigo.</h2>
<p class="lead">El primer puesto es tu WhatsApp. Cuando va solo, tu ingeniero suma los demás: cada uno con su agente de IA y todos sobre {E(lo)}.</p></div>
<div class="feats cuatro">{cel}</div>
<p class="other">Así es por dentro la oficina que lleva Zenia: <a href="{PRE}/es/#oficina">mira sus doce puestos</a>.</p>
</div></section>
'''


def alternar(html_txt):
    """Alterna el fondo de las bandas (band / band alt) en el orden en que aparecen. Las bandas con
    style (la de «También trabajamos con») toman el fondo de la anterior."""
    alt = True

    def f(m):
        nonlocal alt
        if m.group(1):
            return f'<section class="band{" alt" if alt else ""}"{m.group(1)}'
        alt = not alt
        return f'<section class="band{" alt" if alt else ""}"'
    return re.sub(r'<section class="band(?: alt)?"( style=)?', f, html_txt)


def service_ld(n, canon):
    t = n['tarjeta'][0]
    d = {'@context': 'https://schema.org', '@type': 'Service', 'name': f'Agente de IA para el WhatsApp de {t[0].lower() + t[1:]}',
         'serviceType': 'Agente de IA para WhatsApp con agenda y CRM', 'description': n['desc'], 'url': canon, 'inLanguage': 'es',
         'areaServed': {'@type': 'Country', 'name': 'España'}, 'audience': {'@type': 'BusinessAudience', 'audienceType': t},
         'provider': {'@type': 'Organization', '@id': 'https://zeniapartners.com/#organization', 'name': 'Zenia Partners', 'url': 'https://zeniapartners.com/'}}
    if MOSTRAR_PRECIO and n.get('precio'):
        a, o = PRECIOS['agente'], PRECIOS['oficina']
        def oferta(nombre, alta, mes):
            return {'@type': 'Offer', 'name': nombre, 'price': str(alta), 'priceCurrency': 'EUR', 'priceSpecification': [
                {'@type': 'PriceSpecification', 'name': 'Puesta en marcha', 'price': str(alta), 'priceCurrency': 'EUR', 'valueAddedTaxIncluded': False},
                {'@type': 'UnitPriceSpecification', 'name': 'Cuota mensual', 'price': str(mes), 'priceCurrency': 'EUR', 'unitText': 'MONTH', 'valueAddedTaxIncluded': False}]}
        d['offers'] = [oferta(f'{a["nombre"]} (una sede)', a['alta'], a['mes']), oferta(f'{a["nombre"]} (dos o tres sedes)', a['alta_sedes'], a['mes_sedes']),
                       oferta(f'{o["nombre"]} (hasta cuatro agentes)', o['alta'], o['mes'])]
    return f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>'


def form_demo(sector=None, quien='clientes', sectores=('Clínica', 'Taller', 'Autoescuela', 'Otro')):
    opts = ''.join(f'<option{" selected" if s == sector else ""}>{s}</option>' for s in sectores)
    return f'''<section class="band alt" id="demo"><div class="wrap"><div class="demo-box">
<div><span class="label">Tu demo en 48 h</span><h2>Pruébalo con tu negocio antes de decidir nada</h2>
<p class="lead">Déjanos tu web y tu contacto. Preparamos el agente con la información pública de tu negocio y te mandamos un enlace para probarlo como lo harían tus {E(quien)}.</p>
<ol class="how-demo"><li><i>1</i><span><b>Nos dejas tu web</b>Un minuto, sin llamadas.</span></li>
<li><i>2</i><span><b>Montamos tu demo</b>Con tus servicios, horarios y sedes, solo datos públicos.</span></li>
<li><i>3</i><span><b>La pruebas desde el móvil</b>Y si te encaja, lo vemos 30 minutos con tus preguntas reales.</span></li></ol></div>
<form class="form" novalidate>
<div class="f" style="display:grid;gap:14px">
<label>Web de tu negocio<input name="web" type="text" inputmode="url" autocomplete="url" placeholder="www.tunegocio.es" required></label>
<label>Tu nombre<input name="nombre" type="text" autocomplete="given-name" placeholder="Nombre"></label>
<label>WhatsApp o email<input name="contacto" type="text" autocomplete="tel" placeholder="+34 600 000 000" required></label>
<label>Sector<select name="sector">{opts}</select></label>
<button class="btn btn-white" type="submit">Quiero mi demo</button>
<small>Solo usamos estos datos para enviarte la demo. Ver la <a href="/privacy/">política de privacidad</a>.</small></div>
<div class="ok" role="status"><b>Recibido.</b> Te escribimos en menos de 24 h con el enlace de tu demo. Si prefieres adelantarlo, <a href="{E(wa('Hola, acabo de pedir mi demo en la web de Zenia'))}" target="_blank" rel="noopener">escríbenos por WhatsApp</a>.</div>
</form></div></div></section>
'''


def faq(items):
    det = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in items)
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}, ensure_ascii=False)
    return f'''<section class="band" id="faq"><div class="wrap">
<div class="head center"><span class="label">FAQ</span><h2>Preguntas frecuentes</h2>
<p class="lead">¿Te queda otra duda? <a href="{E(wa('Hola, tengo una duda sobre Zenia'))}" target="_blank" rel="noopener" style="color:var(--accent)">Escríbenos por WhatsApp</a>.</p></div>
<div class="faq">{det}</div></div></section>
<script type="application/ld+json">{ld}</script>
'''


def final(t1, t2, cta='Pide tu demo'):
    return f'''<section class="wrap"><div class="final">
<h2>{t1}</h2><p class="lead">{t2}</p>
<div class="btns"><a class="btn btn-white" href="#demo">{E(cta)}</a><a class="btn btn-ghost" href="{E(wa('Hola, vengo de la web de Zenia y quiero ver una demo'))}" target="_blank" rel="noopener">Escríbenos por WhatsApp</a></div>
</div></section>
'''


def footer():
    nich = ''.join(f'<a href="{PRE}/es/{n["slug"]}/">{E(n["menu"])}</a>' for n in NICHOS.values())
    return f'''<footer><div class="wrap">
<div class="foot"><div><a class="brand" href="{PRE}/es/">{MARK}<span>Zenia</span></a><p>Montamos oficinas de agentes de IA con un ingeniero dentro de tu negocio: WhatsApp, agenda, seguimiento y un CRM hecho a tu medida.</p></div>
<div><b>Soluciones</b>{nich}<a href="/es/cobertura.html">Todos los sectores</a></div>
<div><b>Zenia</b><a href="/es/casos.html">Casos</a><a href="/blog/">Blog</a><a href="/about.html">Sobre Zenia</a></div>
<div><b>Contacto</b><a href="mailto:fabrizzio.zelada@zeniapartners.com">fabrizzio.zelada@zeniapartners.com</a><a href="{E(wa('Hola, vengo de la web de Zenia y quiero más información'))}" target="_blank" rel="noopener">WhatsApp +34 677 612 799</a><a href="{CALENDLY}" target="_blank" rel="noopener">Agenda una llamada</a></div></div>
<div class="foot-bottom"><span>© 2026 Zenia Partners · Madrid</span><span><a href="/privacy/" style="text-decoration:none">Privacidad</a> · <a href="/?lang=en" data-lang="en" style="text-decoration:none">English</a></span></div>
</div></footer>
<a class="wa-float" href="{E(wa('Hola, vengo de la web de Zenia y quiero más información'))}" target="_blank" rel="noopener" aria-label="Escríbenos por WhatsApp" data-directo>{WA_ICO}</a>
'''


def scripts(datos):
    js = json.dumps(datos, ensure_ascii=False).replace('</', '<\\/')
    return f'''<script type="application/json" id="z2-data">{js}</script>
<script src="/assets/z2/z2.js?v={V}" defer></script>
<script>document.addEventListener("click",function(e){{var t=e.target,a=t.closest?t.closest('a[href*="wa.me"]'):null;if(!a)return;try{{navigator.sendBeacon("https://zenia-leads-vmox.onrender.com/lead",JSON.stringify({{site:"zenia",path:location.pathname+location.search,ref:document.referrer||""}}))}}catch(r){{}}}},true);</script>
<script src="/assets/qualify.js?v=4" defer></script>
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "{CF}"}}'></script>
</body>
</html>
'''


def hero(label, h1a, h1b, lead, seg, datos_nombre, foto=True, b1='Pide tu demo en 48 h', b2=('Mira cómo funciona', '#como-funciona'), media=None):
    bg = '<div class="hero-bg" style="background-image:url(/assets/images/hero-madrid.webp)"></div>' if foto else '<div class="hero-bg"></div>'
    segh = ''
    if seg:
        segh = '<div class="seg" role="group" aria-label="Prueba como cliente de">' + ''.join(
            f'<button type="button" data-k="{k}" aria-pressed="false">{E(NICHOS[k]["sector"])}</button>' for k in seg) + '</div>'
    integ = ''.join(f'<span><i>{s}</i>{E(n)}</span>' for n, s in INTEG[:3])
    derecha = media or (f'''<div class="hero-phone">{segh}{phone('live', datos_nombre, datos_nombre[0])}<p class="seg-note">Toca una pregunta como lo haría un cliente. Negocio de ejemplo.</p></div>''')
    return f'''<section class="hero">{bg}<div class="hero-glow"></div><div class="wrap">
<div><span class="label">{E(label)}</span>
<h1>{E(h1a)} <span class="hl">{E(h1b)}</span></h1>
<p class="lead">{E(lead)}</p>
<div class="btns"><a class="btn btn-white" href="#demo">{E(b1)}</a><a class="btn btn-ghost" href="{E(b2[1])}">{PLAY if b2[1] in ('#como-funciona', '#oficina') else ''}{E(b2[0])}</a></div>
<p class="check">Tu demo con la información de tu negocio en 48 h · Sin compromiso</p>
<div class="trust"><small>Funciona con</small><div class="trust-row">{integ}</div></div></div>
{derecha}
</div></section>
'''


def logos():
    t = [('Global Watch Buyers', '/cases/img/gwb-emblem.png', 'Luxury Watch Buyers · 33 países', '/es/caso-global-watch-buyers.html'),
         ('Croian & Hein', '/cases/img/croian-mark.svg', 'Vinos raros · Suiza', '/es/caso-croian-hein.html'),
         ('Migrafácil', '/cases/img/migrafacil-mark.png', 'Trabajar y estudiar en Europa', None),
         ('Throwin’ Salt Co.', '/cases/img/ts-mark.png', 'Luxury Timepieces · EE. UU.', '/es/caso-throwin-salt-gaia.html'),
         ('Cicero', '/cases/img/cicero-mark.svg', 'Asuntos públicos con IA', '/es/caso-cicero.html')]
    tiles = ''
    for n, src, d, u in t:
        dentro = f'<img src="{src}" alt="" loading="lazy"><span>{E(n)}<em>{E(d)}</em></span>'
        tiles += f'<a class="logo-tile" href="{u}">{dentro}</a>' if u else f'<div class="logo-tile">{dentro}</div>'
    return f'<section class="logos"><div class="wrap"><small>Negocios que ya trabajan con Zenia</small><div class="logo-row">{tiles}</div></div></section>\n'


MAS = [
    ('CRM por sector', [('/es/crm-restaurantes.html', 'Restaurantes'), ('/es/crm-gimnasios.html', 'Gimnasios'), ('/es/crm-salones-belleza.html', 'Salones de belleza'),
                        ('/es/crm-clinicas.html', 'Clínicas'), ('/es/crm-hoteles.html', 'Hoteles'), ('/es/crm-inmobiliarias.html', 'Inmobiliarias'),
                        ('/es/crm-cafeterias.html', 'Cafeterías'), ('/es/crm-retail.html', 'Retail'), ('/es/crm-ecommerce.html', 'Ecommerce'),
                        ('/es/crm-wellness.html', 'Wellness'), ('/es/crm-academias.html', 'Academias'), ('/es/crm-medicos.html', 'Médicos'),
                        ('/es/crm-consultorias.html', 'Consultorías'), ('/es/crm-abogados.html', 'Abogados'), ('/es/crm-fotografos.html', 'Fotógrafos'),
                        ('/es/crm-pymes.html', 'PYMEs'), ('/es/crm-negocios-pequenos.html', 'Negocios pequeños'), ('/es/crm-whatsapp.html', 'CRM con WhatsApp'),
                        ('/es/automatizacion-whatsapp-negocios.html', 'Automatizar WhatsApp')]),
    ('Agente de IA por sector', [('/blog/agente-ia-para-clinicas-esteticas.html', 'Clínicas estéticas'), ('/blog/agente-ia-para-clinicas-dentales.html', 'Clínicas dentales'),
                                 ('/blog/agente-ia-para-peluquerias.html', 'Peluquerías'), ('/blog/agente-ia-para-fisioterapia.html', 'Fisioterapia'),
                                 ('/blog/agente-ia-para-podologos.html', 'Podólogos'), ('/blog/agente-ia-para-clinicas-veterinarias.html', 'Veterinarias'),
                                 ('/blog/agente-ia-para-farmacias.html', 'Farmacias'), ('/blog/agente-ia-para-gimnasios.html', 'Gimnasios'),
                                 ('/blog/agente-ia-para-psicologos.html', 'Psicólogos'), ('/blog/agente-ia-para-centros-de-masajes.html', 'Centros de masajes'),
                                 ('/blog/agente-ia-para-abogados.html', 'Abogados'), ('/blog/', 'Todos los sectores')]),
    ('Por ciudad', [('/es/crm-madrid.html', 'Agencia de IA en Madrid'), ('/es/crm-barcelona.html', 'Barcelona'), ('/es/crm-valencia.html', 'Valencia'),
                    ('/es/crm-sevilla.html', 'Sevilla'), ('/es/crm-malaga.html', 'Málaga'), ('/es/cobertura.html', 'Ver cobertura completa')]),
]


def mas_sectores():
    cols = ''.join(f'<div><b>{E(t)}</b><p>' + ' · '.join(f'<a href="{u}">{E(n)}</a>' for u, n in ls) + '</p></div>' for t, ls in MAS)
    return f'<section class="band mas"><div class="wrap"><h2 class="mas-h">Más sectores y ciudades</h2><div class="mas-cols">{cols}</div></div></section>\n'


# ---------------------------------------------------------------- páginas
def portada():
    canon = 'https://zeniapartners.com/es/'
    datos = {'guion': GUION['compraventa']}  # sin teléfono «en vivo»: la cabecera lleva el vídeo de la oficina
    org_f = os.path.join(AQUI, 'org-es.json')  # el JSON-LD de la organización tal como está publicado
    org = json.dumps(json.load(open(org_f, encoding='utf-8')), ensure_ascii=False) if os.path.exists(org_f) else json.dumps({'@context': 'https://schema.org', '@type': ['Organization', 'ProfessionalService'], '@id': 'https://zeniapartners.com/#organization',
                      'name': 'Zenia Partners', 'url': 'https://zeniapartners.com/', 'logo': 'https://zeniapartners.com/assets/logos/zenia-logo.png',
                      'email': 'fabrizzio.zelada@zeniapartners.com', 'areaServed': ['ES', 'LATAM'],
                      'description': 'Agentes de IA para el WhatsApp de negocios, con agenda y CRM a medida.'}, ensure_ascii=False)
    h = head('Oficina de IA: agentes para WhatsApp, agenda y CRM | Zenia',
             'Un ingeniero de Zenia se mete en tu negocio y monta tu oficina de agentes de IA: WhatsApp, agenda, seguimiento y un CRM a tu medida. Tu demo en 48 h.',
             canon, HREFLANG_HOME + f'\n<script type="application/ld+json">{org}</script>')
    soluciones = f'''<section class="band" id="soluciones"><div class="wrap"><div class="head"><span class="label">Sectores</span>
<h2>Hecho para negocios que viven del WhatsApp</h2><p class="lead">Cada sector pregunta cosas distintas. Tu oficina llega sabiendo las de tu negocio.</p></div>
<div class="niches">{tarjetas_nichos()}</div>
<p class="other">¿Otro sector? Restaurantes, inmobiliarias, gimnasios o despachos: <a href="{E(wa('Hola, quiero ver si Zenia encaja en mi sector'))}" target="_blank" rel="noopener">escríbenos y lo vemos</a>.</p></div></section>
'''
    main = ('<main id="main">'
            + hero('Ingenieros desplegados · Oficinas de IA', 'Montamos tu oficina de IA.', 'Con un ingeniero dentro de tu negocio.',
                   'Un ingeniero de nuestro equipo se mete en tu negocio y te monta una oficina de agentes de IA sobre lo tuyo: tu web, tu stock y tu agenda. Cada agente es un puesto de trabajo, y él se queda hasta que funcionan.',
                   None, '', b1='Pide tu demo en 48 h', b2=('Mira la oficina por dentro', '#oficina'), media=video_oficina()).replace('<h1>', '<h1 class="largo res">', 1)
            + logos() + problema_portada() + oficina() + franja_cifras() + ingeniero() + pasos()
            + como_funciona('compraventa', 'El primer puesto: una visita cerrada sin que toques el móvil')
            + producto(PORTADA_NICHOS) + soluciones + casos()
            + precio_bloque(caso=CASOS_SIN_NOMBRE) + confianza() + form_demo(sectores=[NICHOS[o]['sector'] for o in ORDEN_TARJETAS] + ['Otro'])
            + faq(FAQ_OFICINA + FAQ_GENERAL[:4] + [faq_precio()] + FAQ_NICHO + FAQ_GENERAL[5:])
            + final('¿Montamos tu oficina?', 'Te enseñamos la demo con tu información en 48 h. Sin compromiso.', 'Pide tu demo en 48 h')
            + mas_sectores() + '</main>')
    cuerpo = h + nav(True) + alternar(main) + footer() + scripts(datos)
    return cuerpo


def nicho(k):
    n = NICHOS[k]
    canon = f'https://zeniapartners.com/es/{n["slug"]}/'
    datos = {'negocios': {k: NEGOCIOS[k]}, 'guion': GUION[k]}
    otros = ''.join(f'<a class="btn btn-ghost" href="{PRE}/es/{NICHOS[o]["slug"]}/">{E(NICHOS[o]["menu"])}</a>' for o in NICHOS if o != k)
    h = head(n['title'], n['desc'], canon, service_ld(n, canon), og=f"og-z2-{n['slug']}.jpg")
    fde = 'lo_tuyo' in n  # páginas con el enfoque «un ingeniero de nuestro equipo dentro de tu negocio»
    sectores = [NICHOS[o]['sector'] for o in NICHOS] + ['Otro']
    problema = f'''<section class="band"><div class="wrap"><div class="head"><span class="label">El problema</span><h2>{E(n['dolor_h2'])}</h2></div>
<div class="pains">{''.join(f'<div class="pain"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in n['dolores'])}</div></div></section>
'''
    que_hace = f'''<section class="band alt"><div class="wrap"><div class="head"><span class="label">Qué hace</span><h2>{E(n['feats_h2'])}</h2></div>
<div class="feats">{''.join(f'<div class="feat"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in n['feats'])}</div></div></section>
'''
    otros_html = f'''<section class="band" style="padding-top:0"><div class="wrap center"><p class="muted" style="margin:0 0 14px">También trabajamos con</p><div class="btns" style="margin-top:0">{otros}<a class="btn btn-ghost" href="{PRE}/es/">Todos los sectores</a></div></div></section>
'''
    cierre = final(f'¿Lo vemos con tu {n["sector"].lower()}?', 'Te enseñamos la demo con tu información en 48 h. Sin compromiso.', 'Pide tu demo en 48 h' if fde else 'Pide tu demo')
    if fde:
        # hero → logos → problema → ingeniero → cómo trabajamos → qué hace → así funciona → CRM → precio → confianza → demo → FAQ → CTA
        main = ('<main id="main">'
                + hero(n['label'], n['h1'][0], n['h1'][1], n['lead'], None, NEGOCIOS[k]['nombre'], foto=False,
                       b1='Pide tu demo en 48 h', b2=('Cómo trabajamos', '#como-trabajamos')).replace('<h1>', '<h1 class="largo res">', 1)
                + logos() + problema + ingeniero(n['lo_tuyo'], n['quien']) + pasos(n['quien'], n['persona']) + que_hace
                + como_funciona(k, 'Así lo vive tu ' + n['persona']) + producto([k]) + oficina_nicho(n) + precio_nicho(n) + confianza()
                + form_demo(n['sector'], n['quien'], sectores)
                + faq(n['faqs'] + [faq_precio(n)] + FAQ_NICHO + FAQ_OFICINA + FAQ_GENERAL[:4] + FAQ_GENERAL[5:])
                + otros_html + cierre + '</main>')
        return h + nav(False, ('oficina', 'como-trabajamos', 'precio', 'faq')) + alternar(main) + footer() + scripts(datos)
    return (h + nav(False, ('faq',)) + '<main id="main">'
            + hero(n['label'], n['h1'][0], n['h1'][1], n['lead'], None, NEGOCIOS[k]['nombre'], foto=False).replace('<h1>', '<h1 class="largo">', 1)
            + problema + que_hace
            + como_funciona(k, 'Así lo vive tu ' + n['persona']).replace('band alt', 'band')
            + producto([k]) + integraciones() + form_demo(n['sector'], n['quien'], sectores)
            + faq(n['faqs'] + FAQ_GENERAL[:4] + FAQ_GENERAL[5:])
            + otros_html + cierre + '</main>' + footer() + scripts(datos))

def caso_migrafacil():
    canon = 'https://zeniapartners.com/es/caso-migrafacil.html'
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'VideoObject', 'name': 'Caso Migrafácil: había medio millón de euros en los comentarios',
                     'description': 'Cómo Zenia convirtió la audiencia de TikTok de Migrafácil en conversaciones atendidas y medidas con un agente de IA y un CRM a medida.',
                     'thumbnailUrl': 'https://zeniapartners.com/assets/video/caso-migrafacil-poster.jpg', 'contentUrl': 'https://zeniapartners.com/assets/video/caso-migrafacil.mp4',
                     'uploadDate': '2026-11-24', 'duration': 'PT41S', 'inLanguage': 'es'}, ensure_ascii=False)
    h = head('Caso Migrafácil: de viral a medible con IA | Zenia',
             'Un vídeo con 586.000 vistas y cientos de comentarios sin responder. Leímos 941 con IA, hallamos 175 personas con intención y montamos el agente y el CRM que las atienden.',
             canon, f'<script type="application/ld+json">{ld}</script>', og='og-caso-migrafacil.jpg')
    estilo = '<style>.cm-n{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;margin-top:40px;border-top:1px solid var(--line)}.cm-n div{padding:26px 22px 4px 0}.cm-n div+div{padding-left:24px;border-left:1px solid var(--line)}.cm-n b{display:block;font-size:clamp(1.7rem,3.2vw,2.5rem);font-weight:700;letter-spacing:-.03em}.cm-n span{display:block;margin-top:6px;font-size:14.5px;color:var(--ink-3);line-height:1.4}.cm-l{margin:34px 0 0;padding:0;list-style:none;max-width:70ch}.cm-l li{padding:16px 0;border-top:1px solid var(--line);color:var(--ink-2)}.cm-l li b{color:var(--ink)}.cm-big{font-size:clamp(2.6rem,7vw,5rem);font-weight:700;letter-spacing:-.04em;margin:26px 0 0;line-height:1}.cm-nota{font-size:13.5px;color:var(--ink-3);margin-top:34px;max-width:70ch}@media(max-width:760px){.cm-n{grid-template-columns:repeat(2,minmax(0,1fr))}.cm-n div:nth-child(3){padding-left:0;border-left:0}.cm-n div:nth-child(n+3){border-top:1px solid var(--line)}}</style>'
    video = CASO_MF_DESTACADO.split('</style>')[0] + '</style>'
    vid = CASO_MF_DESTACADO.split('<div class="cv">')[1].split('<div class="cv-txt">')[0]
    return (h + nav(False) + '<main id="main">' + video + estilo
            + f'''<section class="band"><div class="wrap"><div class="cv" style="margin-top:0;border:0;background:none;padding:0">{vid}
<div class="cv-txt"><span class="label">Caso real · Migrafácil</span><h1 class="largo" style="font-size:clamp(2rem,4.6vw,3.4rem);line-height:1.08">Había medio millón de euros en los comentarios</h1>
<p class="lead">Migrafácil acompaña a quienes quieren estudiar y trabajar en Europa. En TikTok ya tenía lo más difícil de conseguir: atención. Faltaba un sistema que respondiera a todos, al instante.</p>
<div class="btns"><a class="btn btn-white" href="#demo">Pide tu demo</a><a class="btn btn-ghost" href="/es/casos.html">Más casos</a></div></div></div></div></section>
<section class="band alt"><div class="wrap"><div class="head"><span class="label">El punto de partida</span><h2>Un solo vídeo, 586.000 vistas</h2>
<p class="lead">La comunidad ya superaba las 38.000 personas y un vídeo se había disparado. El problema no era el alcance: era lo que venía después. Cientos de personas pidiendo información, y responder a mano a ese ritmo era imposible.</p></div>
<div class="cm-n"><div><b>586.000</b><span>vistas en un solo vídeo</span></div><div><b>5.113</b><span>veces compartido</span></div><div><b>4.338</b><span>veces guardado</span></div><div><b>1.000</b><span>comentarios</span></div></div></div></section>
<section class="band"><div class="wrap"><div class="head"><span class="label">El hallazgo</span><h2>Leímos los 941 comentarios con IA</h2>
<p class="lead">En seis vídeos encontramos 175 personas con intención real de contratar un servicio que cuesta 3.000 €. Haz la multiplicación.</p></div>
<p class="cm-big">525.000 €</p><p class="muted" style="margin:10px 0 0">en demanda potencial sin atender (175 × 3.000 €). No son ventas: es lo que había sobre la mesa.</p></div></section>
<section class="band alt"><div class="wrap"><div class="head"><span class="label">Lo que construimos</span><h2>El sistema que no duerme</h2></div>
<ul class="cm-l"><li><b>Un agente de IA que responde en menos de 1 minuto,</b> las 24 horas, con la información real del servicio.</li>
<li><b>Califica cada caso</b> (país, objetivo, plazos y presupuesto) y agenda la llamada con la asesora.</li>
<li><b>Un CRM a medida</b> que muestra de dónde llegó cada persona, qué tan lista está para contratar y cuál es el siguiente paso.</li>
<li><b>74 guías publicadas</b> para que Google y los asistentes de IA lo recomienden.</li></ul></div></section>
<section class="band"><div class="wrap"><div class="head"><span class="label">Los primeros resultados</span><h2>De viral a medible</h2></div>
<div class="cm-n"><div><b>+100.000</b><span>vistas en 5 días con los vídeos que editamos</span></div><div><b>7 de 10</b><span>contactos llegan desde TikTok; antes no se medía ninguno</span></div><div><b>&lt; 1 min</b><span>de respuesta, a cualquier hora</span></div><div><b>ChatGPT</b><span>ya lo recomienda: varios contactos llegaron por ahí</span></div></div>
<p class="cm-nota">Diego y los comentarios que aparecen en el vídeo son ejemplos ilustrativos. Las cifras son reales, de noviembre de 2026.</p></div></section>
'''
            + form_demo() + final('Tu audiencia ya existe. Falta el sistema.', 'Te enseñamos la demo con la información de tu negocio en 48 h. Sin compromiso.')
            + '</main>' + footer() + scripts({'negocios': {k: NEGOCIOS[k] for k in PORTADA_NICHOS}, 'guion': GUION['clinica']}))


def escribir(ruta, txt):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    open(ruta, 'w', encoding='utf-8').write(txt)
    print(ruta.replace(RAIZ, ''), len(txt))


if __name__ == '__main__':
    os.makedirs(os.path.join(RAIZ, 'assets/z2'), exist_ok=True)
    shutil.copy(os.path.join(AQUI, 'z2.css'), os.path.join(RAIZ, 'assets/z2/z2.css'))
    shutil.copy(os.path.join(AQUI, 'z2.js'), os.path.join(RAIZ, 'assets/z2/z2.js'))
    base = os.path.join(RAIZ, 'v2') if PREVIEW else RAIZ
    escribir(os.path.join(base, 'es/index.html'), portada())
    for k in NICHOS:
        escribir(os.path.join(base, f'es/{NICHOS[k]["slug"]}/index.html'), nicho(k))
    escribir(os.path.join(base, 'es/caso-migrafacil.html'), caso_migrafacil())
