#!/usr/bin/env python3
"""Página de cada episodio de la serie «Idea de negocio»:  python3 scripts/rebrand-v3/ideas.py <raíz del repo> [clave]
  -> ideas/<clave>/index.html. Un episodio nuevo = una entrada en IDEAS + assets/ideas/<clave>/{escena.mp4,escena.jpg,vista.jpg}
Embudo: el vídeo promete «las cuentas» -> la calculadora se ve en la primera pantalla -> «quiero montarlo» (WhatsApp) o «ya tengo un negocio» (segunda cuenta, con lo suyo, y demo).
Reglas: cifras de partida marcadas como ejemplo, datos ajenos con su enlace, precios los publicados (149 €/mes + 390 €). ?qa no envía nada y deja la carga en window.__enviado."""
import json, os, sys, urllib.parse
FL = '<i class="arr" aria-hidden="true"><svg viewBox="0 0 16 16"><path d="M3 8h9M8.5 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></i>'
IDEAS = {"perros": {
    "titulo": "Lavadero de perros autoservicio: ¿se gana dinero?", "desc": "Mueve los mandos y mira cuánto te queda al mes y en cuánto recuperas la máquina. Con precios reales y lo que el vídeo no cuenta.",
    "h1": "Un lavadero de coches, pero para perros. <span style=\"display:inline-block\">¿Se gana dinero?</span>", "sub": "Mueve los mandos. El resultado cambia al momento.", "alt": "Un perro lleno de espuma dentro de un túnel de lavado con cepillos de colores", "ej": "Peluquería canina Toby",
    # id, texto, mínimo, máximo, paso, valor, unidad
    "mandos": [["p", "Lo que cobras por lavado", 2, 15, 1, 5, "€"], ["n", "Perros al día", 1, 40, 1, 8, ""], ["x", "Secado y café, por perro", 0, 12, 1, 3, "€"], ["b", "Clientes con bono de 19 € al mes", 0, 120, 5, 20, ""], ["g", "Gastos fijos al mes", 100, 5000, 100, 900, "€"], ["i", "Lo que inviertes al empezar", 5000, 60000, 1000, 20000, "€"]],
    # 30 días; 1 € de agua, luz y champú por lavado; cada bono, dos lavados al mes
    "formula": "var q=v.n*30,e=((v.p+v.x)*q+19*v.b)/1.21,k=e-q-2*v.b-v.g;return{entra:e,queda:k,min:k>0?Math.ceil(v.i/k):null}",
    "min": ["Meses para recuperar lo invertido", "Así no recuperas lo invertido"],
    "nota": "Los valores de partida son un ejemplo nuestro, cámbialos. Contamos 30 días al mes, 1 € de agua, luz y champú por lavado y dos lavados por bono. Precios con IVA; el resultado, sin IVA y antes de impuestos.",
    "wa": "Hola, vengo del vídeo del lavadero de perros. Quiero montar algo así en: ",
    "claves": [
        ["Solo con la moneda no llegas.", "En España un lavado costaba unos <b>3 €</b> en 2019. Con ocho perros al día son 24 € de caja. Lo que cambia la cuenta es el secado, el bono mensual y, sobre todo, <b>pagar poco alquiler</b>.", [["Consumoteca, 2019", "https://www.consumoteca.com/animales/lavaderos-de-perros/"]]],
        ["La máquina ronda los 10.000 €.", "Un local de Buenos Aires se montó con unos <b>20.000 dólares</b> y lava unos 160 perros al mes. Sus dueños dicen que lo recuperas en 5 a 8 meses, pero ellos venden la máquina. Haz tu propia cuenta arriba.", [["Consumoteca, 2019", "https://www.consumoteca.com/animales/lavaderos-de-perros/"], ["iProfesional, 2026", "https://www.iprofesional.com/negocios/447546-crearon-un-laverap-para-perros-fue-un-exito-y-ahora-lo-venden-a-emprendedores"]]],
        ["¿Y por qué no pagar a alguien?", "Para muchos, compensa. Un baño en peluquería canina va de <b>12 a 23 €</b> si el perro es pequeño o mediano. La máquina gana en precio y en que vas sin cita, lleno de barro o de arena. Si tu lavado con secado se acerca a los 12 €, <b>pierdes esa ventaja</b>.", [["Cronoshare, guía de precios", "https://www.cronoshare.com/cuanto-cuesta/peluqueria-canina"]]],
        ["¿Y los pelos?", "El vídeo se lo calla a propósito. Alguien tiene que limpiar entre perro y perro, y un desagüe sin filtro se atasca. Cuenta esas horas como un gasto más. Y pregunta en tu ayuntamiento qué licencia te piden <b>antes de comprar nada</b>.", []]],
    "plan_t": "Pruébalo sin montar un local.", "plan": [["Habla con un lavadero de coches.", "Ya tiene agua, desagüe y gente esperando. Ofrécele una parte de lo que entre en lugar de un alquiler."], ["Vende 30 bonos antes de comprar.", "En el parque y en la veterinaria del barrio. Si no vendes 30, te has ahorrado la máquina."], ["Pon una cámara.", "El perro que se sacude es tu anuncio de la semana siguiente. Con permiso del dueño, claro."]],
}}
OTRAS = [["Un gimnasio, pero para arreglar tu coche", "Lo han visto más de 1,8 millones de veces. Precios reales y calculadora.", "/cuentas/", "/assets/ig/idea-gimnasio.webp"]]
CSS = """
.hx{position:relative;overflow:hidden;background:var(--bg)}
.hx h1{font-size:clamp(37px,10.2vw,76px);line-height:1;letter-spacing:-.045em;max-width:13ch;text-wrap:balance}
.hx .s{font-size:18px;color:var(--ink-soft);margin-top:12px}
.hx .w{padding-top:22px;padding-bottom:44px;display:grid;gap:18px}
.es{position:relative;aspect-ratio:4/3.1;overflow:hidden;border-radius:24px 24px 0 0;background:#10141f}.es img,.es video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 30%}.es video{opacity:0;transition:opacity .5s}.es video.on{opacity:1}
.hx .ca{margin-top:-18px}.ca{background:var(--navy);border-radius:0 0 24px 24px;padding:20px 20px 22px}
.re{display:flex;justify-content:space-between;align-items:end;gap:12px;flex-wrap:wrap;margin-bottom:16px}.re span{font-size:16px;color:var(--ink-soft);font-weight:600}.re strong{display:block;font-size:clamp(46px,13.4vw,72px);line-height:.95;letter-spacing:-.055em;font-variant-numeric:tabular-nums;white-space:nowrap}
.re .ve{font-size:16px;font-weight:800;border-radius:999px;padding:9px 16px;background:#7BE3A8;color:#06210F}.neg .ve{background:#FFB4A6;color:#3A0D04}.neg strong{color:#FFB4A6}
.ma{display:grid;gap:4px 28px}.ma label{display:flex;justify-content:space-between;align-items:end;gap:12px;min-height:22px;font-size:15.5px;line-height:1.3;color:#DCE4F7;font-weight:600}.ma label b{flex:none;color:#fff;font-variant-numeric:tabular-nums;font-size:17px}
.ma input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:44px;margin:0;background:none;cursor:pointer;touch-action:pan-y}
.ma input::-webkit-slider-runnable-track{height:8px;border-radius:9px;background:linear-gradient(90deg,var(--ac,#5B8CFF) var(--p,50%),#2B3C70 var(--p,50%))}.ma input::-moz-range-track{height:8px;border-radius:9px;background:#2B3C70}.ma input::-moz-range-progress{height:8px;border-radius:9px;background:#5B8CFF}
.ma input::-webkit-slider-thumb{-webkit-appearance:none;width:28px;height:28px;margin-top:-10px;border-radius:50%;background:#fff;box-shadow:0 3px 12px rgba(0,0,0,.5)}.ma input::-moz-range-thumb{width:28px;height:28px;border:0;border-radius:50%;background:#fff}
.ma input:focus-visible{outline:3px solid #fff;outline-offset:2px;border-radius:12px}
.pi{display:flex;justify-content:space-between;gap:8px 20px;flex-wrap:wrap;border-top:1px solid rgba(255,255,255,.13);margin-top:10px;padding-top:14px;font-size:15.5px;color:var(--ink-soft)}.pi b{color:#fff;font-variant-numeric:tabular-nums}
.nt{font-size:14.5px;line-height:1.5;color:var(--ink-soft);max-width:70ch}
.dos{display:grid;gap:10px}.dos .btn{width:100%;min-height:60px;font-size:17.5px}.b-luz{background:#2F62F0;color:#fff;border:0}.b-luz:hover{background:#2452D6}
.sec h2{font-size:clamp(34px,8.6vw,64px);line-height:1.02;letter-spacing:-.045em;max-width:16ch;text-wrap:balance}
.cl{display:grid;gap:34px;margin-top:34px}.cl h3{font-size:clamp(24px,5.6vw,30px);letter-spacing:-.035em;line-height:1.12}.cl p{font-size:17.5px;line-height:1.52;margin-top:10px;color:#2B3346;max-width:56ch}.cl p b{color:var(--dark)}.cl small{display:block;font-size:14.5px;margin-top:10px}.cl small a{color:#1F3F96;font-weight:700;margin-right:14px}
.pn{list-style:none;padding:0;margin:32px 0 0;display:grid;gap:12px}.pn li{background:rgba(255,255,255,.1);border-radius:22px;padding:22px}.pn b{display:block;font-size:21px;letter-spacing:-.03em;line-height:1.2}.pn span{display:block;margin-top:7px;font-size:17px;line-height:1.48;color:#E3EAFF}
.tu .ca{border-radius:24px;margin-top:28px;padding:24px 20px}.tu .re strong{color:#FFC24D}.tu .ma input{--ac:#FFC24D}.tu .lead{color:var(--ink-soft)}
.fo{margin-top:14px;border-radius:24px;background:var(--blue);padding:26px 20px}.fo h3{font-size:clamp(26px,6.6vw,36px);letter-spacing:-.04em;line-height:1.08}.fo>p{font-size:17px;line-height:1.48;margin-top:10px;color:#E3EAFF;max-width:52ch}
.fo form{display:grid;gap:12px;margin-top:20px}.fo label{display:grid;gap:7px;font-size:16px;font-weight:700}.fo input{min-height:58px;width:100%;border-radius:16px;border:2px solid transparent;padding:0 18px;font:600 18px var(--font);background:#fff;color:var(--dark)}.fo input::placeholder{color:#687086;font-weight:500}.fo input:focus{outline:none;border-color:#0A0F1E;box-shadow:0 0 0 4px rgba(255,255,255,.4)}.fo .btn{min-height:60px;width:100%;font-size:18px;border:0;cursor:pointer}.fo small{font-size:14.5px;line-height:1.45;color:#DCE6FF}.fo small a{color:#fff}.mal{font-size:15.5px;font-weight:700;color:#fff;background:#8F2413;border-radius:12px;padding:10px 14px}[hidden]{display:none!important}
.ok{outline:none}.ok b{display:block;font-size:27px;letter-spacing:-.035em}.ok p{margin:8px 0 18px;font-size:17px;color:#E3EAFF}
.pr{display:grid;gap:26px;margin-top:32px}.pr strong{display:block;font-size:clamp(46px,12.6vw,76px);letter-spacing:-.055em;line-height:.95}.pr span{display:block;font-size:17px;line-height:1.45;margin-top:8px;color:var(--ink-soft);max-width:36ch}
.px2{margin-top:34px;font-size:17px;line-height:1.5;color:var(--ink-soft);max-width:60ch}.px2 b{color:#fff}
.mn .c{display:grid;gap:22px;align-items:center;margin-top:28px}.mn a.o{display:grid;grid-template-columns:112px minmax(0,1fr);gap:16px;align-items:center;text-decoration:none;color:var(--dark);background:#fff;border-radius:20px;overflow:hidden}.mn a.o img{width:112px;height:100%;min-height:124px;object-fit:cover}.mn a.o>div{padding:14px 0}.mn a.o b{display:block;font-size:18px;line-height:1.2;letter-spacing:-.02em;padding-right:14px}.mn a.o span{display:block;font-size:15px;line-height:1.4;margin-top:5px;padding-right:14px;color:#3D4558}.b-osc{background:var(--dark);color:#fff}.b-osc .arr{background:#fff;color:var(--dark)}
.pie{padding:34px 0 calc(112px + env(safe-area-inset-bottom,0px));font-size:15px;color:var(--ink-soft)}.pie .w{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px 18px}.pie .w span:last-child{flex-basis:100%}
.ba{position:fixed;left:0;right:0;bottom:0;z-index:60;padding:10px 14px calc(10px + env(safe-area-inset-bottom,0px));background:rgba(6,8,14,.92);transform:translateY(110%);visibility:hidden;transition:transform .3s,visibility .3s}.ba.on{transform:none;visibility:visible}.ba .btn{width:100%;min-height:56px}
@media(min-width:760px){.ma{grid-template-columns:1fr 1fr}.dos{grid-template-columns:1fr 1fr}.cl{grid-template-columns:repeat(3,1fr);gap:40px}.cl.c4{grid-template-columns:repeat(2,1fr);gap:44px 56px}.pn{grid-template-columns:repeat(3,1fr)}.pr{grid-template-columns:repeat(3,1fr)}.mn .c{grid-template-columns:minmax(0,1fr) auto}.ca,.tu .ca,.fo{padding:30px}}
@media(min-width:1000px){.hx .w{grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:22px 48px;padding-top:44px;padding-bottom:64px}.hx .cab{grid-column:1/-1}.hx h1{max-width:20ch}.es{border-radius:28px;aspect-ratio:auto;height:100%;min-height:480px}.hx .ca{border-radius:28px;margin-top:0}.hx .dos,.hx .nt{grid-column:1/-1}.tu .g{display:grid;grid-template-columns:minmax(0,6fr) minmax(0,5fr);gap:20px;margin-top:32px;align-items:stretch}.tu .g>*{margin-top:0!important}.ba{display:none}}
@media(prefers-reduced-motion:reduce){.es video{display:none}.ba{transition:none}}
"""
JS = r"""
(function(){'use strict';
var d=document,$=function(s,r){return(r||d).querySelector(s)},$$=function(s,r){return[].slice.call((r||d).querySelectorAll(s))},K='__K__',U='https://zenia-leads-vmox.onrender.com/lead',vio=0;
var qa=window.__qa||/[?&]qa\b/.test(location.search)||location.protocol==='file:'||!/(^|\.)zeniapartners\.com$/.test(location.hostname)||navigator.webdriver;
function ev(n,o){try{gtag('event',n,o||{})}catch(e){}}
function manda(c){c.site='zenia';c.path=('/ideas/'+K+(location.search||'')).slice(0,200);c.ref=d.referrer||'reel-'+K;c.locale='es';if(qa){window.__enviado=c;return}var t=JSON.stringify(c);try{if(!(navigator.sendBeacon&&navigator.sendBeacon(U,t)))fetch(U,{method:'POST',body:t,keepalive:true})}catch(e){}}
d.addEventListener('click',function(e){var a=e.target.closest?e.target.closest('a[href*="wa.me"]'):null;if(a){manda({});ev('whatsapp_click',{source:'idea_'+K})}},true);
function mil(n){return String(Math.abs(Math.round(n))).replace(/\B(?=(\d{3})+(?!\d))/g,'.')}
function eur(n){return(Math.round(n)<0?'\u2212':'')+mil(n)+'\u00a0€'}
function lee(c){var v={};$$('input[type=range]',c).forEach(function(i){v[i.dataset.k]=+i.value;i.style.setProperty('--p',((i.value-i.min)/(i.max-i.min)*100)+'%');var t=mil(+i.value)+(i.dataset.u?'\u00a0'+i.dataset.u:'');i.previousElementSibling.lastElementChild.textContent=t;i.setAttribute('aria-valuetext',t)});return v}
var A=$('#idea'),B=$('#neg');
function f(v){__F__}
function uno(){var r=f(lee(A));$('#r1').textContent=eur(r.queda);$('#ve').textContent=r.queda<0?'Te arruinan':'Ganas tú';A.classList.toggle('neg',r.queda<0);$('#r2').textContent=eur(r.entra);$('#r3t').textContent=r.min===null?__M2__:__M1__;$('#r3').textContent=r.min===null?'':mil(r.min)}
function dos(){var v=lee(B);vio=v.m*30*v.p/10*v.b/10*v.t;$('#r4').textContent=eur(vio)}
A.addEventListener('input',uno);B.addEventListener('input',dos);uno();dos();
var es=$('.es');if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)&&!(navigator.connection&&navigator.connection.saveData)){var v=d.createElement('video');v.muted=true;v.loop=true;v.playsInline=true;v.setAttribute('muted','');v.setAttribute('playsinline','');v.setAttribute('aria-hidden','true');v.src=es.dataset.v;v.addEventListener('playing',function(){v.classList.add('on')});es.appendChild(v);var ir=function(){var p=v.play();if(p&&p.catch)p.catch(function(){})};ir();if('IntersectionObserver'in window)new IntersectionObserver(function(x){x[0].isIntersecting?ir():v.pause()}).observe(es)}
var F=$('#demo form'),mal=$('.mal');function falta(t,c){mal.textContent=t;mal.hidden=false;c.setAttribute('aria-invalid','true');c.focus()}
$$('input',F).forEach(function(i){i.addEventListener('input',function(){i.removeAttribute('aria-invalid');mal.hidden=true})});
F.addEventListener('submit',function(e){e.preventDefault();var n=F.elements.negocio,c=F.elements.contacto;if(n.value.trim().length<2)return falta('Escribe el nombre de tu negocio.',n);if(!(c.value.replace(/\D/g,'').length>=7||/^\S+@\S+\.\S+$/.test(c.value.trim())))return falta('Revisa tu WhatsApp: le faltan números.',c);
manda({kind:'qualify',src:'demo-form',brand:'Otro',model:('Ver mi demo · según su cuenta se le escapan '+mil(vio)+' €/mes').slice(0,120),contact:c.value.trim().slice(0,120),city:n.value.trim().slice(0,120),year:'Idea '+K});ev('generate_lead',{method:'idea_'+K});F.hidden=true;var o=$('.ok');o.hidden=false;o.focus();$('.ba').classList.remove('on');listo=true});
var listo=false,ba=$('.ba');if('IntersectionObserver'in window){var q={a:true,b:false};var o=new IntersectionObserver(function(x){x.forEach(function(z){q[z.target===$('.hx')?'a':'b']=z.isIntersecting});ba.classList.toggle('on',!q.a&&!q.b&&!listo)});o.observe($('.hx'));o.observe($('#tuyo'))}
})();
"""
def mando(m, pre):
    k, tx, a, b, st, v, u = m
    return f'<div><label for="{pre}{k}"><span>{tx}</span><b></b></label><input type="range" id="{pre}{k}" data-k="{k}" data-u="{u}" min="{a}" max="{b}" step="{st}" value="{v}"></div>'
def pagina(k, I, css_v):
    wa = "https://wa.me/34677612799?text=" + urllib.parse.quote(I["wa"]); url = f"https://zeniapartners.com/ideas/{k}/"; A = f"/assets/ideas/{k}/"
    cl = "".join(f'<div><h3>{t}</h3><p>{p}</p>' + ("<small>" + "".join(f'<a href="{u}" rel="nofollow noopener" target="_blank">{n}</a>' for n, u in s) + "</small>" if s else "") + "</div>" for t, p, s in I["claves"])
    neg = [["m", "Mensajes que te llegan al día", 1, 80, 1, 12, ""], ["p", "De cada 10, contestas tarde o nunca", 0, 10, 1, 4, ""], ["b", "De cada 10 que atiendes, compran", 1, 10, 1, 2, ""], ["t", "Lo que te deja cada cliente", 10, 1500, 10, 60, "€"]]
    js = JS.replace("__K__", k).replace("__F__", I["formula"]).replace("__M1__", json.dumps(I["min"][0], ensure_ascii=False)).replace("__M2__", json.dumps(I["min"][1], ensure_ascii=False))
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{I['titulo']} | Zenia</title><meta name="description" content="{I['desc']}"><link rel="canonical" href="{url}"><meta name="theme-color" content="#06080E">
<meta property="og:title" content="{I['titulo']}"><meta property="og:description" content="{I['desc']}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="Zenia"><meta property="og:image" content="https://zeniapartners.com{A}vista.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="1200"><meta property="og:image:alt" content="{I['alt']}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/assets/icons/favicon.svg"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap"><link rel="stylesheet" href="/assets/z3/z3.css?v={css_v}">
<style>{CSS}</style></head><body>
<a class="skip" href="#main">Ir al contenido</a>
<header class="nav"><div class="w"><a class="brand" href="/es/" aria-label="Zenia, inicio"><img src="/assets/z3/zenia-logo-oscuro.png" alt="Zenia" width="480" height="130"></a><span style="flex:1"></span><a class="btn b-white" href="#tuyo">Ya tengo negocio</a></div></header>
<main id="main">
<section class="hx" aria-labelledby="t"><div class="w"><div class="cab"><h1 id="t">{I['h1']}</h1><p class="s">{I['sub']}</p></div>
<div class="es" data-v="{A}escena.mp4"><img src="{A}escena.jpg" alt="{I['alt']}" width="720" height="900" fetchpriority="high"></div>
<div class="ca" id="idea"><div class="re" aria-live="polite"><div><span>Te queda al mes</span><strong id="r1"></strong></div><span class="ve" id="ve"></span></div><div class="ma">{''.join(mando(m, 'i-') for m in I['mandos'])}</div><div class="pi"><span>Entra al mes, sin IVA <b id="r2"></b></span><span><span id="r3t"></span> <b id="r3"></b></span></div></div>
<div class="dos"><a class="btn b-luz" href="{wa}">Quiero montar algo así{FL}</a><a class="btn b-line" href="#tuyo">Ya tengo un negocio</a></div><p class="nt">{I['nota']}</p></div></section>
<section class="f-bone sec" aria-labelledby="c"><div class="w"><h2 id="c">Lo que el vídeo no cuenta.</h2><div class="cl{' c4' if len(I['claves']) == 4 else ''}">{cl}</div></div></section>
<section class="f-blue sec" aria-labelledby="p"><div class="w"><h2 id="p">{I['plan_t']}</h2><ol class="pn">{''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in I['plan'])}</ol></div></section>
<section class="tu f-black sec" id="tuyo" aria-labelledby="n"><div class="w"><h2 id="n">¿Y tu negocio? Mira cuánto se te escapa.</h2><p class="lead">Los clientes que te escriben cuando no puedes contestar se van a otro. Haz la cuenta con tus números.</p>
<div class="g"><div class="ca" id="neg"><div class="re" aria-live="polite"><div><span>Se te escapan al mes</span><strong id="r4"></strong></div></div><div class="ma" style="grid-template-columns:1fr">{''.join(mando(m, 'n-') for m in neg)}</div><p class="nt" style="margin-top:12px">Es una cuenta con tus datos, no una promesa. Supone que esos clientes comprarían igual que los que sí atiendes.</p></div>
<div class="fo" id="demo"><h3>Te lo enseñamos funcionando con tu negocio.</h3><p>En 48 horas te llega un enlace. Le escribes como si fueras tu cliente y ves cómo contesta con tus precios y tus horarios. Gratis.</p>
<form novalidate><label for="f-n">Nombre de tu negocio<input id="f-n" name="negocio" type="text" autocomplete="organization" placeholder="{I['ej']}" maxlength="60" required></label><label for="f-c">Tu WhatsApp<input id="f-c" name="contacto" type="tel" inputmode="tel" autocomplete="tel" placeholder="+34 600 000 000" maxlength="60" required></label><p class="mal" role="alert" hidden></p><button class="btn b-white" type="submit">Quiero ver mi demo{FL}</button><small>Solo usamos estos datos para preparar tu demo y escribirte. <a href="/privacy/">Privacidad</a></small></form>
<div class="ok" role="status" tabindex="-1" hidden><b>Recibido. Ya estamos con ello.</b><p>En menos de 48 horas te llega la demo a tu WhatsApp.</p><a class="btn b-white" href="https://www.instagram.com/zeniapartners/" rel="noopener">Seguir la serie en Instagram{FL}</a></div></div></div>
<div class="pr"><div><strong>33 países</strong><span>desde los que escriben a Global Watch Buyers, con la web que le montamos.</span></div><div><strong>2 M$</strong><span>en relojes de lujo que Throwin’ Salt ha publicado en eBay desde un WhatsApp.</span></div><div><strong>149 €/mes</strong><span>si te gusta la demo, más 390 € de puesta en marcha. El primer mes de cuota es gratis. Sin IVA, mínimo tres meses.</span></div></div></div></section>
<section class="mn f-bone sec" aria-labelledby="m"><div class="w"><h2 id="m">Mañana, otra idea con sus cuentas.</h2><div class="c">{''.join(f'<a class="o" href="{u}"><img src="{im}" alt="" width="224" height="224"><div><b>{a}</b><span>{b}</span></div></a>' for a, b, u, im in OTRAS)}<a class="btn b-osc" href="https://www.instagram.com/zeniapartners/" rel="noopener">Seguir a @zeniapartners{FL}</a></div></div></section>
</main>
<footer class="pie f-black"><div class="w"><span>© 2026 Zenia Partners · Madrid</span><a href="/es/">La web completa</a><a href="/privacy/">Privacidad</a><span>Es una idea para debatir, no un consejo de inversión.</span></div></footer>
<div class="ba"><a class="btn b-luz" href="#tuyo">Mira cuánto se te escapa{FL}</a></div>
<script>{js}</script>
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "eceeed460f6d465bba3b970417d5f6b0"}}'></script>
</body></html>
"""
if __name__ == "__main__":
    raiz = sys.argv[1] if len(sys.argv) > 1 else "."; import re
    v = re.search(r"z3\.css\?v=(\d+)", open(os.path.join(raiz, "ig/index.html"), encoding="utf-8").read()).group(1)
    for k, I in IDEAS.items():
        if len(sys.argv) > 2 and k != sys.argv[2]: continue
        o = os.path.join(raiz, "ideas", k); os.makedirs(o, exist_ok=True); open(os.path.join(o, "index.html"), "w", encoding="utf-8").write(pagina(k, I, v)); print("ok", o)
