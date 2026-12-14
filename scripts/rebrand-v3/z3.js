/* ZENIA v3: carpetas de la oficina, índice de casos con vista previa y aparición al entrar en pantalla.
   El WhatsApp que se toca, la cita que se reproduce sola, el CRM y el formulario los lleva /assets/z2/z2.js. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  root.classList.remove('nojs'); root.classList.add('js');
  var quieto = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var EN = /^en/i.test(root.lang || '');
  /* la hora como se dice en cada idioma: «23:47» o «11:47 pm» */
  var hhmm = function (d) { var h = d.getHours(), m = ('0' + d.getMinutes()).slice(-2); return EN ? ((h % 12) || 12) + ':' + m + (h < 12 ? ' am' : ' pm') : h + ':' + m; };

  /* aparición */
  var rs = doc.querySelectorAll('[data-r]');
  if ('IntersectionObserver' in window && !quieto) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    [].forEach.call(rs, function (el) { io.observe(el); });
  } else { [].forEach.call(rs, function (el) { el.classList.add('in'); }); }

  /* carpetas de la oficina */
  [].forEach.call(doc.querySelectorAll('.carp-tabs'), function (tabs) {
    var bs = tabs.querySelectorAll('[role="tab"]');
    var sec = tabs.closest('section');
    var abrir = function (b, foco) {
      [].forEach.call(bs, function (x) {
        var on = x === b, p = doc.getElementById(x.getAttribute('aria-controls'));
        x.setAttribute('aria-selected', on ? 'true' : 'false'); x.tabIndex = on ? 0 : -1;
        if (p) p.classList.toggle('on', on);
      });
      if (foco) b.focus();
      var p = doc.getElementById(b.getAttribute('aria-controls'));
      if (p) [].forEach.call(p.querySelectorAll('[data-r]'), function (el) { el.classList.add('in'); });
      if (p) [].forEach.call(p.querySelectorAll('video[data-auto]'), function (v) { if (!quieto) { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); } });
      b.scrollIntoView && tabs.scrollWidth > tabs.clientWidth && tabs.scrollTo({ left: b.offsetLeft - 20, behavior: quieto ? 'auto' : 'smooth' });
    };
    [].forEach.call(bs, function (b, i) {
      b.addEventListener('click', function () { abrir(b); });
      b.addEventListener('keydown', function (e) {
        var n = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : null;
        if (n === null) return; e.preventDefault(); abrir(bs[(n + bs.length) % bs.length], true);
      });
    });
    abrir(bs[0]);
  });

  /* índice de casos: la imagen de la fila señalada */
  var frame = doc.querySelector('.idx-frame');
  if (frame) {
    var imgs = frame.querySelectorAll('img'), cap = frame.querySelector('p');
    var mostrar = function (k) {
      [].forEach.call(imgs, function (im) { im.classList.toggle('on', im.dataset.k === k); });
      [].forEach.call(doc.querySelectorAll('.idx-row'), function (r) { r.classList.toggle('on', r.dataset.k === k); });
      var r = doc.querySelector('.idx-row[data-k="' + k + '"]'); if (r && cap) cap.textContent = r.dataset.cap;
    };
    [].forEach.call(doc.querySelectorAll('.idx-row'), function (r) {
      var a = r.querySelector('a');
      a.addEventListener('mouseenter', function () { mostrar(r.dataset.k); });
      a.addEventListener('focus', function () { mostrar(r.dataset.k); });
    });
    mostrar(imgs[0].dataset.k);
  }

  /* cierre: la hora y la fecha de quien mira la página */
  var relojes = doc.querySelectorAll('[data-reloj]'), fechas = doc.querySelectorAll('[data-fecha]');
  if (relojes.length) {
    var pon = function () {
      var d = new Date(), h = hhmm(d);
      [].forEach.call(relojes, function (el) { el.textContent = h; });
      try { var f = d.toLocaleDateString(EN ? 'en-GB' : 'es-ES', { weekday: 'long', day: 'numeric', month: 'long' });
        [].forEach.call(fechas, function (el) { el.textContent = f; }); } catch (e) {}
    };
    pon(); setInterval(pon, 15000);
  }

  /* luz que sigue al cursor */
  if (window.matchMedia && window.matchMedia('(hover:hover)').matches) {
    doc.addEventListener('pointermove', function (e) {
      var el = e.target.closest && e.target.closest('.pts li,.pz li,.idx-row a,.etapas li,.cli,.ofi-stats div,.carp-tabs button');
      if (!el) return; var r = el.getBoundingClientRect();
      el.style.setProperty('--mx', (e.clientX - r.left) + 'px'); el.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });
  }

  /* cifras que cuentan al entrar en pantalla: «1.420», «525.000 €», «2 M$», «33 países»… */
  var cifras = doc.querySelectorAll('.ofi-stats b,.idx-row strong');
  if (cifras.length && 'IntersectionObserver' in window && !quieto) {
    var fmt = function (n, sep) { var t = String(Math.round(n)); return sep ? t.replace(/\B(?=(\d{3})+(?!\d))/g, sep) : t; };
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return; io2.unobserve(e.target);
        var el = e.target, txt = el.textContent, m = txt.match(/\d[\d.,]*\d|\d/);
        if (!m) return;
        var conPunto = m[0].indexOf(',') > -1 ? ',' : m[0].indexOf('.') > -1 ? '.' : '', fin = +m[0].replace(/[.,]/g, ''), pre = txt.slice(0, m.index), post = txt.slice(m.index + m[0].length);
        var t0 = null, dur = 1400;
        el.style.minWidth = el.offsetWidth + 'px';
        var paso = function (t) { if (!t0) t0 = t; var k = Math.min(1, (t - t0) / dur), ease = 1 - Math.pow(1 - k, 3);
          el.textContent = pre + fmt(fin * ease, conPunto) + post; if (k < 1) requestAnimationFrame(paso); else el.textContent = txt; };
        requestAnimationFrame(paso);
      });
    }, { threshold: 0.6 });
    [].forEach.call(cifras, function (el) { io2.observe(el); });
  }

  /* puestos de nuestra oficina: cada trazo mide lo suyo; un puesto se enciende y apunta en la memoria */
  var pz = doc.querySelector('.pz'), feed = pz && pz.querySelector('.hub-feed');
  if (pz) {
    [].forEach.call(pz.querySelectorAll('.pz-svg *'), function (el) {
      try { if (el.getTotalLength) el.style.setProperty('--l', Math.ceil(el.getTotalLength() + 2)); } catch (e) {}
    });
    var hora = function (minAtras) { return hhmm(new Date(Date.now() - minAtras * 60000)); };
    if (feed) [].forEach.call(feed.querySelectorAll('time'), function (t, i) { t.textContent = hora(i * 3 + 1); });
    var puestos = [].slice.call(pz.querySelectorAll('li[data-log]'));
    if (feed && puestos.length && !quieto && 'IntersectionObserver' in window) {
      var orden = [4, 6, 0, 9, 2, 7, 1, 10, 3, 5, 8], n = 0, timer = null, ultimo = null;
      var paso = function () {
        var li = puestos[orden[n++ % orden.length] % puestos.length];
        if (ultimo) ultimo.classList.remove('act');
        li.classList.remove('act'); void li.offsetWidth; li.classList.add('act'); ultimo = li;
        var e = doc.createElement('li'); e.className = 'nuevo';
        e.innerHTML = '<b></b><span></span><time></time>';
        e.children[0].textContent = li.querySelector('b').textContent;
        e.children[1].textContent = li.dataset.log;
        e.children[2].textContent = hora(0);
        feed.insertBefore(e, feed.firstChild);
        while (feed.children.length > 5) feed.removeChild(feed.lastChild);
      };
      new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting && !timer) { paso(); timer = setInterval(paso, 2600); }
          else if (!e.isIntersecting && timer) { clearInterval(timer); timer = null; }
        });
      }, { threshold: 0.25 }).observe(pz);
    }
  }

  /* medición: qué secciones llegan a la pantalla y qué se toca. Solo totales, sin cookies ni identificador.
     Va a zenia-leads (/web/evento) al cerrar o esconder la página. No cuenta navegadores automáticos ni vistas previas. */
  if (/zeniapartners\.com$/.test(location.hostname) && !navigator.webdriver && navigator.sendBeacon) {
    var VER = root.getAttribute('data-ver') || 'v3', t0m = Date.now(), vistas = {}, nuevas = [], acc = [], mandado = false;
    var nombre = function (el) {
      var s = el && el.closest && el.closest('section');
      if (!s) return el && el.closest && el.closest('nav,header') ? 'menu' : 'flotante';
      if (el.closest('.pz')) return 'puestos';
      var k = s.id || (s.getAttribute('aria-labelledby') || '').replace(/^h-/, '');
      return k || (s.classList.contains('hero') ? 'cabecera' : 'otra');
    };
    var nota = function (s) { if (!vistas[s]) { vistas[s] = 1; nuevas.push(s); } };
    if ('IntersectionObserver' in window) {
      var io3 = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) { nota(e.target.matches('.pz') ? 'puestos' : nombre(e.target)); io3.unobserve(e.target); } });
      }, { rootMargin: '-35% 0px -35% 0px', threshold: 0 });
      [].forEach.call(doc.querySelectorAll('main section, body > section, .pz, footer'), function (el) {
        if (el.tagName === 'FOOTER') { new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { nota('final'); o.disconnect(); } }).observe(el); }
        else io3.observe(el);
      });
    }
    doc.addEventListener('click', function (e) {
      var el = e.target.closest && e.target.closest('a,button,[role="tab"]'); if (!el) return;
      var s = nombre(el), h = el.getAttribute('href') || '', txt = ((el.getAttribute('role') === 'tab' && el.querySelector('b')) || el).textContent.trim().toLowerCase().split(/\s+/).slice(0, 3).join(' ');
      var tipo = el.getAttribute('role') === 'tab' ? 'pestaña:' + txt
        : /wa\.me|whatsapp/.test(h) || el.hasAttribute('data-wa') ? 'whatsapp'
        : h === '#demo' || /demo/.test(txt) ? 'demo'
        : h.charAt(0) === '#' ? 'ir:' + h.slice(1)
        : h ? 'enlace:' + h.replace(/^https?:\/\/[^/]+/, '').split('?')[0]
        : 'botón:' + txt;
      if (acc.length < 50) acc.push(s + ':' + tipo);
    }, true);
    doc.addEventListener('submit', function (e) { if (acc.length < 50) acc.push(nombre(e.target) + ':formulario enviado'); }, true);
    var manda = function () {
      if (!nuevas.length && !acc.length && mandado) return;
      var cuerpo = JSON.stringify({ p: location.pathname, v: VER, d: window.innerWidth < 760 ? 'm' : 'o', n: mandado ? 0 : 1,
        s: nuevas, a: acc, t: Math.round((Date.now() - t0m) / 1000) });
      try { navigator.sendBeacon('https://zenia-leads-vmox.onrender.com/web/evento', new Blob([cuerpo], { type: 'text/plain' })); } catch (e) {}
      mandado = true; nuevas = []; acc = [];
    };
    doc.addEventListener('visibilitychange', function () { if (doc.visibilityState === 'hidden') manda(); });
    window.addEventListener('pagehide', manda);
  }

  /* vídeos en bucle: quietos si el visitante lo pide */
  if (quieto) [].forEach.call(doc.querySelectorAll('video[autoplay]'), function (v) { v.removeAttribute('autoplay'); v.pause(); });
})();
