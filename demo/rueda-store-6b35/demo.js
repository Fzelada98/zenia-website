// Copia de /demo/assets/demo.js (v6) solo para Rueda Store, 1-ene-2027: añade la tarjeta «precio de hoy» (precioDia).
// ZENIA · demo privada por negocio. El visitante toca preguntas de cliente y el agente responde con
// la información pública del negocio (datos en #demo-data, generados por scripts/demos/build_demos.py).
// La ficha del CRM se rellena con lo que pasa en la conversación de esta visita: nada inventado.
(function () {
  var D = JSON.parse(document.getElementById('demo-data').textContent);
  var body = document.getElementById('chatBody'), chips = document.getElementById('chips'),
      status = document.getElementById('chatStatus'), rows = document.getElementById('crmRows'),
      busy = false, n = { ok: 0, esc: 0, cita: 0 };
  var MOTIVO = { info: 'Información', precio: 'Precio', horario: 'Horario', sede: 'Sedes', urgencia: 'Urgencia', derivar: 'Consulta especial', cita: 'Cita' };
  var HORAS = { clinica: ['10:30', '17:00', '12:00'], taller: ['9:00', '16:30', '11:00'], autoescuela: ['18:00', '11:00', '19:00'] };
  var DIAS = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];

  function hora() { var d = new Date(); return d.getHours() + ':' + ('0' + d.getMinutes()).slice(-2); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function scroll() { body.scrollTop = body.scrollHeight; }

  function bubble(dir, text, extra, hh) {
    var m = document.createElement('div');
    m.className = 'msg ' + dir;
    m.innerHTML = '<span>' + esc(text) + '</span>' + (extra || '') + '<time>' + (hh || hora()) + '</time>';
    body.appendChild(m); scroll(); return m;
  }
  function typing(ms, then) {
    status.textContent = 'escribiendo…'; status.classList.add('typing');
    var t = document.createElement('div'); t.className = 'typing-bubble'; t.innerHTML = '<i></i><i></i><i></i>';
    body.appendChild(t); scroll();
    setTimeout(function () { t.remove(); status.textContent = 'en línea'; status.classList.remove('typing'); then(); }, ms);
  }
  function espera(texto) { return 700 + Math.min(1500, texto.length * 9); }

  function fila(motivo, detalle, estado, clase, hh) {
    var vacio = rows.querySelector('.crm-empty'); if (vacio) vacio.remove();
    var tr = document.createElement('tr'); tr.className = 'new';
    tr.innerHTML = '<td>' + (hh || hora()) + '</td><td>' + esc(motivo) + '</td><td class="opt">' + esc(detalle) + '</td><td><span class="state ' + clase + '">' + esc(estado) + '</span></td>';
    rows.insertBefore(tr, rows.firstChild);
    document.getElementById('kOk').textContent = n.ok;
    document.getElementById('kCita').textContent = n.cita;
    document.getElementById('kEsc').textContent = n.esc;
    if (typeof resumen === 'function') resumen();
  }

  function huecos() {
    var out = [], d = new Date(), h = D.cita_demo.horas || HORAS[D.vertical] || HORAS.clinica, dias = 0, abre = D.cita_demo.dias;
    while (out.length < 3) {
      d.setDate(d.getDate() + 1); dias++;
      if (d.getDay() === 0) continue;   // domingo cerrado
      if (abre && abre.indexOf(d.getDay()) < 0) continue;   // días de atención del negocio (ficha: cita_demo.dias)
      var dia = dias === 1 ? 'mañana' : 'el ' + DIAS[d.getDay()] + ' ' + d.getDate();
      out.push(dia + ' a las ' + h[out.length]);
    }
    return out;
  }

  function pintarChips() {
    chips.innerHTML = '';
    var hay = false;
    if (!D._citaHecha) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'cita'; b.textContent = D.cita_demo.chip || 'Pedir cita';
      b.onclick = cita; chips.appendChild(b); hay = true;
    }
    D.conversacion.forEach(function (q, i) {
      if (q._usada) return;
      var b = document.createElement('button'); b.type = 'button'; b.textContent = q.pregunta;
      b.onclick = function () { pregunta(i); }; chips.appendChild(b); hay = true;
    });
    if (!hay) {
      var r = document.createElement('button'); r.type = 'button'; r.textContent = 'Volver a empezar';
      r.onclick = function () { location.reload(); }; chips.appendChild(r);
    }
    chips.scrollLeft = 0;
    chips.classList.toggle('fin', chips.scrollWidth <= chips.clientWidth + 2);
  }

  // 26-nov-2026: demos con «ia»: true en sus datos. El visitante escribe lo que quiera y contesta un
  // agente de IA real (zenia-leads /demo/chat) con la información del negocio. Si falla, el guion de siempre.
  var IA = !!D.ia, hist = [], sid = Math.random().toString(36).slice(2, 12),
      QA = /[?&]qa\b/.test(location.search) || location.hostname === 'localhost' || navigator.webdriver;
  function preguntarIA(texto, alFallar) {
    busy = true;
    bubble('in', texto);
    hist.push({ rol: 'cliente', texto: texto });
    status.textContent = 'escribiendo…'; status.classList.add('typing');
    var t = document.createElement('div'); t.className = 'typing-bubble'; t.innerHTML = '<i></i><i></i><i></i>';
    body.appendChild(t); scroll();
    var t0 = Date.now(), fin = function (d) {
      setTimeout(function () {
        t.remove(); status.textContent = 'en línea'; status.classList.remove('typing');
        if (!d || !d.respuesta) {
          hist.pop();
          if (alFallar) { alFallar(); return; }
          bubble('out', 'Perdona, se me ha cortado la conexión un momento. ¿Me lo repites?'); busy = false; return;
        }
        bubble('out', d.respuesta);
        hist.push({ rol: 'agente', texto: d.respuesta });
        if (d.cita && d.cita.cuando) {
          n.cita++; fila('Cita', (d.cita.servicio || 'Cita') + (d.cita.nombre ? ' · ' + d.cita.nombre : ''), 'Cita reservada', 'cita');
          var card = document.getElementById('crmCard'); card.hidden = false;
          if (d.cita.nombre) card.firstElementChild.lastChild.textContent = d.cita.nombre;
          card.querySelector('[data-k=servicio]').textContent = d.cita.servicio || '';
          card.querySelector('[data-k=sede]').textContent = D.cita_demo.sede;
          card.querySelector('[data-k=cuando]').textContent = d.cita.cuando;
        } else if (APUNTADO.test(d.respuesta) || (d.pasar_a_equipo && d.motivo === 'precio')) { precioDia(d.respuesta, texto); }
        else if (d.pasar_a_equipo) { n.esc++; fila(MOTIVO.derivar, texto, 'Pasado a tu equipo', 'esc'); }
        else { n.ok++; fila(MOTIVO[d.motivo] || 'Información', texto, 'Respondido', 'ok'); }
        busy = false;
      }, Math.max(0, 900 - (Date.now() - t0)));
    };
    fetch('https://zenia-leads-vmox.onrender.com/demo/chat', {
      method: 'POST', headers: { 'Content-Type': 'text/plain' },
      body: JSON.stringify({ slug: location.pathname.split('/').filter(Boolean).pop(), mensajes: hist, sid: sid, qa: !!QA })
    }).then(function (r) { return r.ok ? r.json() : null; }).then(fin, function () { fin(null); });
  }
  if (IA) {
    var caja = document.querySelector('.chat-input');
    caja.removeAttribute('aria-hidden');
    caja.innerHTML = '<input type="text" maxlength="600" placeholder="Escribe un mensaje" aria-label="Escribe un mensaje" style="flex:1;min-width:0;background:var(--wa-head);color:var(--wa-text);border:0;border-radius:22px;padding:11px 16px;font:inherit;font-size:16px;outline:none">' +
      '<button type="button" aria-label="Enviar" style="width:42px;height:42px;border-radius:50%;background:#00A884;border:0;flex:none;cursor:pointer;display:flex;align-items:center;justify-content:center"><svg viewBox="0 0 24 24" width="20" height="20"><path fill="#fff" d="M3 20.5 21 12 3 3.5 3 10l12 2-12 2z"/></svg></button>';
    var campo = caja.querySelector('input'), enviarBtn = caja.querySelector('button');
    var mandar = function () { var v = campo.value.trim(); if (!v || busy) return; campo.value = ''; preguntarIA(v); };
    enviarBtn.onclick = mandar;
    campo.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); mandar(); } });
    var pista = document.querySelector('.hint span:last-child');
    if (pista) pista.innerHTML = '<b>Pruébalo:</b> pide precio de unas ruedas como si fueras un cliente. Cuando esté todo, te sale a ti una tarjeta amarilla para poner el precio. Contesta un agente de IA de verdad.';
    var aviso = body.querySelectorAll('.chat-day'); if (aviso.length) aviso[aviso.length - 1].textContent = 'Escribe abajo o toca una sugerencia';
  }

  // Los precios cambian cada semana y los pone el dueño. Cuando la consulta está completa («Apuntado: …») le sale esta tarjeta:
  // escribe el precio del día y el agente se lo manda al cliente, con el total y la cita.
  var APUNTADO = /^[\s\S]*?\bapuntado:\s*/i;
  function precioDia(texto, pregunta) {
    var que = (APUNTADO.test(texto) ? texto : pregunta || texto).replace(APUNTADO, '').replace(/\.?\s*Te paso el precio[\s\S]*$/i, '').trim(), u = /^(\d+)\s/.exec(que);
    u = u && /R\s?\d\d|rueda|neum/i.test(que) ? +u[1] : 0;
    n.esc++; fila('Precio', que, 'Falta tu precio', 'esc');
    var tr = rows.firstChild, c = document.createElement('div'); c.className = 'precio-dia';
    c.innerHTML = '<small>Esto te llega a ti. El cliente no lo ve.</small><b></b><form><label>' + (u ? 'Tu precio de hoy, por rueda' : 'Tu precio de hoy') +
      '<span><input type="text" inputmode="decimal" autocomplete="off" maxlength="10" placeholder="Ej. 89">€</span></label><button type="submit">Enviar al cliente</button></form>';
    c.querySelector('b').textContent = que; body.appendChild(c); scroll();
    c.querySelector('form').onsubmit = function (e) {
      e.preventDefault(); if (busy) return;
      var i = c.querySelector('input'), s = i.value.trim(); if (/^\d{1,3}(\.\d{3})+(,|$)/.test(s)) s = s.replace(/\./g, ''); var v = parseFloat(s.replace(',', '.'));   // «1.200» son mil doscientos
      if (!(v > 0)) { i.focus(); return; }
      var eur = function (x) { return x.toFixed(2).replace('.00', '').replace('.', ',') + ' €'; };
      var t = 'Ya tengo tu precio: ' + (u ? eur(v) + ' por rueda' + (u > 1 ? ', ' + eur(v * u) + ' las ' + u : '') + '. ¿Te busco hueco para montar' + (u > 1 ? 'las' : 'la') + '?' : eur(v) + '. ¿Te busco hueco para traerlo?');
      busy = true; c.classList.add('hecho'); c.innerHTML = '<small></small>'; c.firstChild.textContent = 'Has enviado tu precio: ' + eur(v);
      typing(1100, function () {
        bubble('out', t); hist.push({ rol: 'agente', texto: t });
        n.esc--; n.ok++; tr.cells[2].textContent = que + ' · ' + eur(v); var s = tr.querySelector('.state'); s.className = 'state ok'; s.textContent = 'Precio enviado';
        document.getElementById('kOk').textContent = n.ok; document.getElementById('kEsc').textContent = n.esc; if (typeof resumen === 'function') resumen();
        if (u > 2) D.conversacion.unshift({ pregunta: '¿Y si son solo dos?', respuesta: 'Las dos te salen en ' + eur(v * 2) + '. ¿Te busco hueco?', tipo: 'precio' });
        D.conversacion.unshift({ pregunta: 'Vale, el primer hueco que tengas. Soy Ana', respuesta: 'Hecho, Ana. Te esperamos en Calle de Callejo, 48.', tipo: 'cita' });
        D._citaHecha = true; pintarChips(); busy = false;
      });
    };
  }

  function pregunta(i) {
    if (busy) return;
    var q = D.conversacion[i];
    if (IA) { q._usada = true; pintarChips(); preguntarIA(q.pregunta, function () { hist.push({ rol: 'cliente', texto: q.pregunta }); bubble('out', q.respuesta); hist.push({ rol: 'agente', texto: q.respuesta }); if (APUNTADO.test(q.respuesta)) precioDia(q.respuesta); else { n.ok++; fila(MOTIVO[q.tipo] || 'Información', q.pregunta, 'Respondido', 'ok'); } busy = false; }); return; }
    busy = true;
    q._usada = true; pintarChips();
    bubble('in', q.pregunta);
    typing(espera(q.respuesta), function () {
      bubble('out', q.respuesta);
      if (q.tipo === 'derivar' || q.tipo === 'urgencia') { n.esc++; fila(MOTIVO[q.tipo], 'Aviso a tu equipo con el chat', 'Pasado a tu equipo', 'esc'); }
      else { n.ok++; fila(MOTIVO[q.tipo] || 'Información', q.pregunta, 'Respondido', 'ok'); }
      busy = false;
    });
  }

  function cita() {
    if (busy) return;
    if (IA) { D._citaHecha = true; pintarChips(); preguntarIA(D.cita_demo.pregunta); return; }
    busy = true;
    var c = D.cita_demo; D._citaHecha = true; pintarChips();
    bubble('in', c.pregunta);
    typing(espera(c.respuesta_intro), function () {
      var hs = huecos();
      var m = bubble('out', c.respuesta_intro, '<span class="msg-buttons">' + hs.map(function (h) { return '<button type="button">' + esc(h) + '</button>'; }).join('') + '</span>');
      busy = false;
      [].forEach.call(m.querySelectorAll('.msg-buttons button'), function (b) {
        b.onclick = function () {
          if (busy) return; busy = true;
          [].forEach.call(m.querySelectorAll('.msg-buttons button'), function (x) { x.disabled = true; });
          b.classList.add('tapped');
          var h = b.textContent;
          bubble('in', h);
          typing(900, function () {
            bubble('out', 'Perfecto. ¿A nombre de quién la reservo?');
            setTimeout(function () {
              bubble('in', 'Laura Gómez');
              typing(1200, function () {
                bubble('out', 'Listo, Laura: ' + c.servicio + ' ' + h + ' en ' + c.sede + '. Te mando un recordatorio por aquí el día antes y, si necesitas cambiarla, me escribes.');
                n.cita++; fila('Cita', c.servicio + ' · ' + c.sede, 'Cita reservada', 'cita');
                var card = document.getElementById('crmCard');
                card.hidden = false;
                card.querySelector('[data-k=servicio]').textContent = c.servicio;
                card.querySelector('[data-k=sede]').textContent = c.sede;
                card.querySelector('[data-k=cuando]').textContent = h;
                busy = false;
              });
            }, 900);
          });
        };
      });
    });
  }


  // 19-dic-2026 (plan de outreach del 14-dic): con «piloto»: true en los datos, la demo arranca sola con una conversación
  // de la noche (guion de la ficha: «arranque») y enseña el «resumen de la mañana» que le llegaría al dueño.
  // Sin «piloto», nada de esto se ejecuta (las demás demos no cambian). Los botones de la página no se tocan (sin oferta de piloto).
  var resumen = null;
  if (D.piloto) {
    var crm = document.querySelector('.crm');
    var caja2 = document.createElement('div');
    caja2.className = 'crm-card'; caja2.id = 'resumenManana';
    caja2.style.cssText = 'display:block;margin-top:14px';
    crm.appendChild(caja2);
    resumen = function () {
      var t = n.ok + n.cita + n.esc;
      var partes = [t + (t === 1 ? ' conversación atendida' : ' conversaciones atendidas')];
      if (n.cita) partes.push(n.cita + (n.cita === 1 ? ' cita reservada' : ' citas reservadas'));
      if (n.esc) partes.push(n.esc + (n.esc === 1 ? ' consulta pasada a tu equipo con todo el contexto' : ' consultas pasadas a tu equipo con todo el contexto'));
      caja2.innerHTML = '<div style="grid-column:1/-1"><small>Esto te llegaría mañana a las 8:00 por WhatsApp</small>' +
        '<b>Buenos días. Mientras estabais cerrados: ' + esc(partes.join(', ')) + '.</b> Tienes el detalle de cada una en el CRM.</div>';
    };
    resumen();
    var A = D.arranque;
    if (A && A.pregunta && A.respuesta) {
      busy = true;
      var dia = body.querySelectorAll('.chat-day'); if (dia.length) dia[dia.length - 1].textContent = 'Anoche';
      setTimeout(function () {
        bubble('in', A.pregunta, '', A.hora);
        typing(1400, function () {
          bubble('out', A.respuesta, '', A.hora_resp || A.hora);
          n.ok++; fila(MOTIVO[A.tipo] || 'Precio', A.pregunta, 'Respondido', 'ok', A.hora);
          var d2 = document.createElement('div'); d2.className = 'chat-day'; d2.textContent = 'Ahora pregúntale tú';
          body.appendChild(d2); scroll(); busy = false;
        });
      }, 900);
    }
  }

  document.getElementById('phoneTime').textContent = hora();
  pintarChips();

  // Quién abre la demo (para avisar a Fabrizzio). No cuenta las pruebas propias.
  try {
    var qa = /[?&]qa\b/.test(location.search) || location.hostname === 'localhost' || location.hostname === '127.0.0.1' || navigator.webdriver;
    if (!qa && navigator.sendBeacon) {
      navigator.sendBeacon('https://zenia-leads-vmox.onrender.com/lead', JSON.stringify({ site: 'zenia-demo', kind: 'demo', brand: D.nombre, path: location.pathname, ref: document.referrer || '' }));
    }
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href*="wa.me"],a[href*="calendly.com"]');
      if (!a || qa) return;
      navigator.sendBeacon('https://zenia-leads-vmox.onrender.com/lead', JSON.stringify({ site: 'zenia', src: 'demo', brand: D.nombre, path: location.pathname, ref: document.referrer || '' }));
    }, true);
  } catch (e) {}
})();
