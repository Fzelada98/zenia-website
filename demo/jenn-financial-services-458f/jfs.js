// ZENIA · private demo for Jenn Financial Services (21-dec-2026).
// The visitor plays the client. Messages go to the live agent (zenia-leads /demo/chat, agentes_demo/jenn-financial-services-458f.json,
// English mode): it answers like a text message and returns the client record (profile, document checklist, stage, appointment),
// which fills the workspace on the left. Three scenarios (text, missed call, email), each with its own client. If the AI fails,
// a short scripted answer keeps the demo working.
(function () {
  var API = 'https://zenia-leads-vmox.onrender.com';
  var SLUG = 'jenn-financial-services-458f';
  var QA = /[?&]qa\b/.test(location.search) || location.hostname === 'localhost' || location.hostname === '127.0.0.1' || navigator.webdriver;
  var sid = Math.random().toString(36).slice(2, 12);
  var $ = function (id) { return document.getElementById(id); };

  var CRM = {
    TaxDome: { pipe: 'Pipeline', pipeName: 'Individual tax return 2026', where: 'Client folder › 2026 return', foot: 'Contacts, documents and pipeline stages are written to TaxDome automatically. You only step in when the assistant flags something for you.' },
    Karbon: { pipe: 'Work item', pipeName: '2026 Individual Tax Return', where: 'Work item › checklist', foot: 'Every text and email is logged on the client timeline in Karbon, and anything flagged becomes a task assigned to you.' },
    Canopy: { pipe: 'Engagement', pipeName: '2026 Tax Return', where: 'Client files › 2026', foot: 'Contacts, files and the engagement are kept up to date in Canopy automatically. You only step in when the assistant flags something for you.' }
  };
  var crm = 'TaxDome';

  var STAGES = ['new', 'intake', 'docs_requested', 'docs_received', 'booked'];

  // one client per scenario
  var S = {
    text: { phone: '(727) 555-0148', src: 'Text message', chan: 'Text Message · SMS', hist: [], perfil: {}, docs: [], etapa: 'new', cita: null, acts: [], started: true,
      chips: ['Hi! Are you taking new clients this tax season?', 'How much do you charge to do taxes?', 'I have a W-2 job and I sell on Etsy on the side. What do I need to send you?', 'Can I book a time with Jenn this week?', 'Can I just text you my social security number?', 'When will I get my refund?'],
      att: [['W-2', 'Photo: W-2 2026 from my employer', 'IMG_W2_2026.jpg'], ['1099-K', 'Photo: 1099-K from Etsy', 'Etsy_1099K.pdf'], ['Last year’s return', 'File: my 2025 tax return', '2025_Return.pdf'], ['1098', 'Photo: 1098 mortgage interest statement', 'IMG_1098.jpg']] },
    call: { phone: '(727) 555-0193', src: 'Missed call → text', chan: 'Text Message · SMS', hist: [], perfil: {}, docs: [], etapa: 'new', cita: null, acts: [], started: false,
      chips: ['Can Jenn call me today after 5?', 'Do I need to send you the letter?', 'Will I have to pay a penalty?', 'Thank you, that helps a lot'],
      att: [['IRS letter', 'Photo: the IRS letter (CP2000) I received', 'IRS_letter.jpg']] },
    email: { phone: 'marcus.reed@example.com', src: 'Email', chan: 'Email', hist: [], perfil: {}, docs: [], etapa: 'new', cita: null, acts: [], started: false, mail: true,
      chips: ['We also bought a house in 2026. Does that change anything?', 'Can we do it on Zoom on a Saturday?', 'How long does it take once you have everything?'],
      att: [['Uber tax summary', 'File: Uber 2026 tax summary and 1099-K', 'Uber_Tax_Summary_2026.pdf'], ['W-2s', 'File: both of our W-2s', 'W2s_Reed.pdf'], ['Childcare receipts', 'File: daycare receipts 2026', 'Daycare_2026.pdf']] }
  };
  var cur = 'text', busy = false;
  var G = { answered: 0, times: [], docs: 0, booked: 0, flagged: 0, missed: 0, flag: {}, book: {} };

  function now() { var d = new Date(), h = d.getHours(), m = ('0' + d.getMinutes()).slice(-2); return ((h % 12) || 12) + ':' + m + ' ' + (h < 12 ? 'AM' : 'PM'); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function th(k) { return $('t-' + k); }
  function scroll(k) { var t = th(k); t.scrollTop = t.scrollHeight; }
  function add(k, html) { var t = th(k), w = document.createElement('div'); w.innerHTML = html; var el = w.firstElementChild; t.appendChild(el); scroll(k); return el; }

  function bubble(k, who, text) {
    if (S[k].mail) {
      var me = who === 'me';
      return add(k, '<div class="mail' + (me ? '' : ' out') + '"><div class="mh">' + (me ? '<b>Marcus Reed</b> → help@jennfinancialservices.com' : '<b>Jenn Financial Services</b> → Marcus Reed<span class="tag">sent by assistant</span>') + '<br>' + now() + '</div>' + esc(text).replace(/\n/g, '<br>') + '</div>');
    }
    var el = add(k, '<div class="b ' + (who === 'me' ? 'me' : 'them') + '">' + esc(text) + '</div>');
    return el;
  }
  function docBubble(k, name, sub) { return add(k, '<div class="doc"><i></i><span><b>' + esc(name) + '</b><small>' + esc(sub) + '</small></span></div>'); }
  function typing(k) { return add(k, '<div class="typing"><i></i><i></i><i></i></div>'); }

  // ---------- CRM ----------
  function act(k, text, cls) {
    S[k].acts.unshift({ t: now(), text: text, cls: cls || '' });
    if (k === cur) renderActs();
  }
  function renderActs() {
    var a = S[cur].acts, ul = $('acts');
    ul.innerHTML = a.length ? a.map(function (x) { return '<li class="' + x.cls + '"><time>' + x.t + '</time><span>' + esc(x.text) + '</span></li>'; }).join('')
      : '<li class="empty">Every message, file and booking shows up here.</li>';
  }
  function renderCRM() {
    var c = S[cur], p = c.perfil || {};
    $('srcTag').textContent = c.src;
    $('cPhone').textContent = c.phone;
    $('cName').textContent = p.nombre || (cur === 'email' ? 'Marcus Reed' : 'New contact');
    var nm = p.nombre || (cur === 'email' ? 'Marcus Reed' : '');
    $('cAv').textContent = nm ? nm.split(/\s+/).map(function (w) { return w[0]; }).join('').slice(0, 2).toUpperCase() : '?';
    var svc = $('cSvc'), sit = $('cSit');
    svc.textContent = p.servicio || 'Waiting for the first message'; svc.className = p.servicio ? '' : 'empty';
    sit.textContent = p.situacion || 'The assistant fills this in'; sit.className = p.situacion ? '' : 'empty';
    var i = STAGES.indexOf(c.etapa); if (i < 0) i = 0;
    [].forEach.call(document.querySelectorAll('.stages span'), function (s, j) { s.className = j < i ? 'done' : (j === i ? 'cur' : ''); });
    [].forEach.call(document.querySelectorAll('.stage-names span'), function (s, j) { s.className = j === i ? 'cur' : ''; });
    var ul = $('docs');
    ul.innerHTML = c.docs.length ? c.docs.map(function (d) {
      var r = d.estado === 'received';
      return '<li><span>' + esc(d.doc) + '</span><span class="st ' + (r ? 'rec' : 'req') + '">' + (r ? 'Received' : 'Requested') + '</span></li>';
    }).join('') : '<li class="empty">Builds itself as soon as the client explains their situation.</li>';
    var ap = $('appt');
    if (c.cita && c.cita.cuando) {
      ap.classList.add('on');
      $('apptWhen').textContent = 'Consultation with Jenn · ' + c.cita.cuando;
      $('apptWho').textContent = (c.cita.nombre || p.nombre || 'Client') + (c.cita.servicio ? ' · ' + c.cita.servicio : '');
    } else ap.classList.remove('on');
    var fg = $('flag');
    if (c.flag) { fg.classList.add('on'); $('flagWhy').textContent = c.flag + (c.perfil.nombre ? ' · ' + c.perfil.nombre : ' · ' + c.phone); } else fg.classList.remove('on');
    renderActs();
    var M = CRM[crm];
    $('pipeLbl').textContent = M.pipe; $('pipeName').textContent = cur === 'call' ? 'IRS notice · call with Jenn' : M.pipeName; $('docsWhere').textContent = M.where; $('crmFoot').textContent = M.foot;
  }
  function kpis() {
    var t = G.times.length ? (G.times.reduce(function (a, b) { return a + b; }, 0) / G.times.length) : 0;
    $('kTime').innerHTML = G.times.length ? t.toFixed(1) + '<small>s</small>' : '–';
    $('kAns').textContent = G.answered;
    $('kDocs').textContent = G.docs;
    $('kBook').textContent = G.booked + ' · ' + G.flagged;
    morning();
  }
  function morning() {
    var parts = [];
    if (!G.answered) { $('morning').textContent = 'Good morning, Jenn. Try the demo above and your summary shows up here.'; return; }
    parts.push(G.answered + (G.answered === 1 ? ' message answered' : ' messages answered'));
    if (G.missed) parts.push(G.missed + (G.missed === 1 ? ' missed call texted back' : ' missed calls texted back'));
    if (G.docs) parts.push(G.docs + (G.docs === 1 ? ' document received and filed' : ' documents received and filed'));
    var txt = 'Good morning, Jenn ☀️ Since yesterday: ' + parts.join(', ') + '.';
    var bk = Object.keys(G.book).map(function (x) { return G.book[x]; });
    if (bk.length) txt += ' On your calendar: ' + bk.join('; ') + '.';
    var fl = Object.keys(G.flag).map(function (x) { return G.flag[x]; });
    if (fl.length) txt += ' Needs you: ' + fl.join('; ') + '.';
    else txt += ' Nothing needs you right now.';
    $('morning').textContent = txt;
  }

  function apply(k, d, clientText) {
    var c = S[k], prev = {};
    c.docs.forEach(function (x) { prev[x.doc.toLowerCase()] = x.estado; });
    if (d.perfil) {
      if (d.perfil.nombre && d.perfil.nombre !== c.perfil.nombre) { if (!c.perfil.nombre) act(k, 'Contact created: ' + d.perfil.nombre, 'ok'); c.perfil.nombre = d.perfil.nombre; }
      if (d.perfil.servicio) c.perfil.servicio = d.perfil.servicio;
      if (d.perfil.situacion) c.perfil.situacion = d.perfil.situacion;
    }
    if (d.documentos && d.documentos.length) {
      var nuevos = d.documentos.filter(function (x) { return !(x.doc.toLowerCase() in prev); });
      var hadNone = !c.docs.length;
      d.documentos.forEach(function (x) {
        if (x.estado === 'received' && prev[x.doc.toLowerCase()] !== 'received') { G.docs++; act(k, x.doc + ' received · saved to the client folder', 'ok'); }
      });
      if (hadNone) act(k, 'Checklist sent to the client: ' + d.documentos.length + (d.documentos.length === 1 ? ' document' : ' documents') + ', with the secure portal link', 'cal');
      else if (nuevos.length) act(k, 'Added to checklist: ' + nuevos.map(function (x) { return x.doc; }).join(', '));
      c.docs = d.documentos;
    }
    if (d.etapa) c.etapa = d.etapa;
    if (d.cita && d.cita.cuando && (!c.cita || c.cita.cuando !== d.cita.cuando)) {
      if (!c.cita) G.booked++;
      c.cita = d.cita; c.etapa = 'booked';
      act(k, 'Consultation booked: ' + d.cita.cuando, 'cal');
      G.book[k] = (d.cita.nombre || c.perfil.nombre || 'a client') + ', ' + d.cita.cuando;
    }
    if (d.pasar_a_equipo) {
      if (!c.flag) G.flagged++;
      c.flag = (c.perfil.servicio || clientText.slice(0, 60) + (clientText.length > 60 ? '…' : ''));
      act(k, 'Flagged for Jenn: ' + c.flag, 'warn');
      G.flag[k] = 'call back ' + (c.perfil.nombre || c.phone) + ' about ' + c.flag.charAt(0).toLowerCase() + c.flag.slice(1);
    }
    if (k === cur) renderCRM();
  }

  // ---------- AI ----------
  var FALLBACK = 'Thanks for your message! I’m having a little trouble on my end. Jenn will text you back shortly.';
  function ask(k, text, shown) {
    busy = true; setSend();
    var c = S[k];
    c.hist.push({ rol: 'cliente', texto: text });
    if (c.hist.length === 1 && k !== 'call') act(k, (c.mail ? 'Email received' : 'Text received') + ' from ' + c.phone);
    else act(k, (c.mail ? 'Email: ' : 'Client: ') + '“' + (shown || text).slice(0, 80) + ((shown || text).length > 80 ? '…' : '') + '”');
    var t0 = Date.now(), ty = setTimeout(function () { ty = typing(k); }, 350);
    var done = function (d) {
      var dt = (Date.now() - t0) / 1000;
      setTimeout(function () {
        if (ty && ty.remove) ty.remove(); else clearTimeout(ty);
        var r = d && d.respuesta ? d.respuesta : FALLBACK;
        bubble(k, 'them', r);
        c.hist.push({ rol: 'agente', texto: r });
        G.answered++; G.times.push(Math.max(dt, 0.8));
        if (d && d.respuesta) apply(k, d, shown || text);
        kpis(); busy = false; setSend();
      }, Math.max(0, 700 - (Date.now() - t0)));
    };
    fetch(API + '/demo/chat', {
      method: 'POST', headers: { 'Content-Type': 'text/plain' },
      body: JSON.stringify({ slug: SLUG, mensajes: c.hist, sid: sid + '-' + k, qa: !!QA,
        estado: { perfil: c.perfil, documentos: c.docs, etapa: c.etapa, cita: c.cita } })
    }).then(function (r) { return r.ok ? r.json() : null; }).then(done, function () { done(null); });
  }

  function send(text) {
    text = (text || '').trim();
    if (!text || busy) return;
    var k = cur, c = S[k];
    var useMail = c.mail;
    bubble(k, 'me', text);
    ask(k, useMail ? '[Email from Marcus Reed. Reply as an email from JFS: 2-4 sentences, plain text, no subject line, sign "Jenn Financial Services".] ' + text : text, text);
  }
  function attach(i) {
    if (busy) return;
    var k = cur, a = S[k].att[i];
    $('attmenu').classList.remove('on');
    docBubble(k, a[2], a[0] + ' · tap to open');
    a.used = true; chips();
    var msg = '[' + a[1] + ']';
    ask(k, S[k].mail ? '[Email from Marcus Reed with an attachment. Reply as a short email from JFS.] ' + msg : msg, a[0] + ' sent');
  }

  // ---------- UI ----------
  function chips() {
    var box = $('chips'), c = S[cur];
    box.innerHTML = '';
    c.chips.forEach(function (q, i) {
      if (c.used && c.used[i]) return;
      var b = document.createElement('button'); b.type = 'button'; b.textContent = q;
      b.onclick = function () { if (busy) return; c.used = c.used || {}; c.used[i] = true; chips(); send(q); };
      box.appendChild(b);
    });
    c.att.forEach(function (a, i) {
      if (a.used) return;
      var b = document.createElement('button'); b.type = 'button'; b.className = 'att'; b.textContent = '📎 Send ' + a[0];
      b.onclick = function () { attach(i); };
      box.appendChild(b);
    });
    var m = $('attmenu');
    m.innerHTML = '<small>Send a document (example file)</small>' + c.att.map(function (a, i) { return '<button type="button" data-i="' + i + '">📄 ' + esc(a[0]) + '</button>'; }).join('');
    [].forEach.call(m.querySelectorAll('button'), function (b) { b.onclick = function () { attach(+b.getAttribute('data-i')); }; });
    box.scrollLeft = 0;
    box.classList.toggle('fin', box.scrollWidth <= box.clientWidth + 2);
  }
  function setSend() { $('send').disabled = busy || !$('inp').value.trim(); $('inp').placeholder = S[cur].mail ? 'Write an email as Marcus' : 'Text Message'; }

  function show(k) {
    if (busy && k !== cur) return;
    cur = k;
    [].forEach.call(document.querySelectorAll('.tab'), function (t) { t.setAttribute('aria-selected', t.getAttribute('data-k') === k ? 'true' : 'false'); });
    [].forEach.call(document.querySelectorAll('.thread'), function (t) { t.classList.toggle('on', t.id === 't-' + k); });
    $('chan').textContent = S[k].chan;
    $('attmenu').classList.remove('on');
    chips(); renderCRM(); setSend();
    if (!S[k].started) { S[k].started = true; (k === 'call' ? startCall : startEmail)(); }
  }

  function startCall() {
    var k = 'call';
    busy = true; setSend();
    add(k, '<div class="sys"><b>Text Message</b><br>Today ' + now() + '</div>');
    var ov = $('overlay'); ov.classList.add('on');
    setTimeout(function () {
      ov.classList.remove('on');
      add(k, '<div class="call"><svg viewBox="0 0 24 24"><path fill="#FF453A" d="M6.6 10.8a15.1 15.1 0 006.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 013 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg><span>Missed call to JFS<small>' + now() + ' · Jenn was with a client</small></span></div>');
      G.missed++;
      act(k, 'Missed call from ' + S[k].phone + ' (Jenn in a meeting)', 'warn');
      var ty = typing(k);
      setTimeout(function () {
        ty.remove();
        var m = 'Hi, this is Jenn Financial Services! Sorry we missed your call, Jenn is with a client right now. I’m her assistant: how can I help? I can answer questions or book you a time to talk with her.';
        bubble(k, 'them', m);
        S[k].hist.push({ rol: 'agente', texto: m });
        act(k, 'Texted back automatically, 6 seconds after the missed call', 'ok');
        G.answered++; G.times.push(6); kpis();
        setTimeout(function () {
          var q = 'Hi, yes that was me. I got a letter from the IRS saying I owe $2,300 for 2024 and I don’t know what to do. I’m kind of freaking out';
          bubble(k, 'me', q);
          busy = false; ask(k, q);
        }, 1600);
      }, 1500);
    }, 2300);
  }
  function startEmail() {
    var k = 'email';
    add(k, '<div class="sys"><b>Inbox · help@jennfinancialservices.com</b><br>Today ' + now() + '</div>');
    S[k].perfil = { nombre: 'Marcus Reed', servicio: '', situacion: '' };
    var q = 'Hi there,\nI found you on Google. I drive for Uber on weekends and I also have a regular W-2 job. My wife works too, and we had a baby in March. Can you do our taxes this year, and what do you need from us?\nThanks,\nMarcus Reed';
    bubble(k, 'me', q);
    renderCRM();
    ask(k, '[Email from Marcus Reed. Reply as an email from JFS: 2-4 sentences, plain text, no subject line, sign "Jenn Financial Services".] ' + q.replace(/\n/g, ' '), 'New email: “Can you do our taxes this year?”');
  }

  // events
  [].forEach.call(document.querySelectorAll('.tab'), function (t) { t.onclick = function () { show(t.getAttribute('data-k')); }; });
  [].forEach.call(document.querySelectorAll('.seg button'), function (b) {
    b.onclick = function () {
      crm = b.getAttribute('data-crm');
      [].forEach.call(document.querySelectorAll('.seg button'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      renderCRM();
    };
  });
  var inp = $('inp');
  inp.addEventListener('input', setSend);
  inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); var v = inp.value; if (!v.trim() || busy) return; inp.value = ''; setSend(); send(v); } });
  $('send').onclick = function () { var v = inp.value; if (!v.trim() || busy) return; inp.value = ''; setSend(); send(v); };
  $('plus').onclick = function (e) { e.stopPropagation(); $('attmenu').classList.toggle('on'); };
  document.addEventListener('click', function (e) { if (!e.target.closest('#attmenu')) $('attmenu').classList.remove('on'); });

  // clock + morning date (next day)
  $('clock').textContent = now().replace(/ (AM|PM)$/, '');
  var tm = new Date(); tm.setDate(tm.getDate() + 1);
  $('mDate').textContent = tm.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' });

  chips(); renderCRM(); kpis(); setSend();

  // who opens the demo (notifies Fabrizzio). Our own tests don't count.
  try {
    if (!QA && navigator.sendBeacon) {
      navigator.sendBeacon(API + '/lead', JSON.stringify({ site: 'zenia-demo', kind: 'demo', brand: 'Jenn Financial Services', path: location.pathname, ref: document.referrer || '' }));
    }
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href*="wa.me"],a[href^="mailto:"]');
      if (!a || QA) return;
      navigator.sendBeacon(API + '/lead', JSON.stringify({ site: 'zenia', src: 'demo', brand: 'Jenn Financial Services', path: location.pathname, ref: document.referrer || '' }));
    }, true);
  } catch (e) {}
})();
