#!/usr/bin/env python3
"""Página del enlace de la biografía (/ig/ y /tiktok/), dic-2026: corta, para el móvil y para cerrar.

    python3 scripts/rebrand-v3/ig.py .            # escribe ig/index.html y tiktok/index.html
    python3 scripts/rebrand-v3/ig.py . --preview  # escribe v3/ig/ y v3/tiktok/ (NO subir v3/)

Idea: la oficina en 3D de los reels, de noche. Quien entra escribe el nombre de su negocio y se enciende en el
cartel. Los vídeos y las salas (assets/ig/) salen de «09 Web y automatización/Página de Instagram - oficina de
noche (3D)/». Colores, letra, botones y precios son los de la portada (z3.css y rebrand-v2/build.py).
?qa no envía nada: deja la carga en window.__enviado."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as b  # noqa: E402

E, V, ARR, WA_ICO, PRECIOS, euros = b.E, b.V, b.ARR, b.WA_ICO, b.PRECIOS, b.euros
RAIZ, PREVIEW = b.RAIZ, b.PREVIEW
A = '/assets/ig'
FAQ = dict(b.v2.FAQ_GENERAL + b.v2.FAQ_OFICINA + b.v2.FAQ_NICHO)

# esquinas del cartel dentro de cada vídeo (window.cartel() de la escena 3D): x, y, ancho, alto en %
CARTEL = {'movil': (14.48, 11.92, 71.04, 20.71), 'ancho': (59.0, 15.05, 34.37, 20.57)}

# color de cada puesto = el de su sala en la escena
COL = {'Respuestas': '#22C55E', 'Agenda': '#5B9BFF', 'Seguimiento': '#FF7A59', 'Memoria': '#7AA2FF', 'Avisos': '#F97316', 'Informes': '#A78BFA', 'Contenido': '#EC4899'}
# Una noche, por sector. Son ejemplos: la página lo dice. Horas de menos a más, de la noche a la mañana.
NOCHE = {
    'taller': ('Taller', 'Taller', [
        ('22:41', 'Respuestas', '«¿Cuánto sale el cambio de aceite de un Ibiza de 2019?» Contestado en 8 segundos, con tu precio.'),
        ('22:43', 'Agenda', 'Sábado a las 10:00. Cita cerrada y apuntada con el modelo del coche.'),
        ('23:47', 'Respuestas', 'Preguntan por un ruido al frenar. No lo adivina: te lo deja a ti para la mañana.'),
        ('08:00', 'Avisos', 'Recuerda la cita a los tres coches de hoy. Uno la cambia por el mismo chat.'),
        ('09:05', 'Informes', 'Te llega el resumen de la noche al móvil.'),
        ('10:02', 'Seguimiento', 'Escribe al que pidió presupuesto de frenos y no volvió. Contesta: «Lo llevo mañana».')]),
    'clinica': ('Clínica', 'Clínica', [
        ('22:15', 'Respuestas', '«¿Cuánto cuesta la primera visita?» Contestado en 8 segundos, con tu tarifa.'),
        ('22:18', 'Agenda', 'Jueves a las 17:30. Cita cerrada en la agenda de tu equipo.'),
        ('23:47', 'Respuestas', 'Preguntan por un síntoma. No opina: lo pasa a una persona de tu clínica.'),
        ('08:00', 'Avisos', 'Recuerda la cita a los pacientes de hoy. El que no puede venir libera su hueco.'),
        ('09:05', 'Informes', 'Te llega el resumen de la noche al móvil.'),
        ('10:02', 'Seguimiento', 'Escribe a quien pidió presupuesto y se quedó pensando. Contesta: «¿Tienen hueco el lunes?».')]),
    'autoescuela': ('Autoescuela', 'Autoescuela', [
        ('22:50', 'Respuestas', '«¿Cuánto cuesta sacarse el B?» Contestado en 8 segundos, con tus packs.'),
        ('22:54', 'Agenda', 'Martes a las 18:00. Cita cerrada para matricularse, con la lista de papeles.'),
        ('23:47', 'Respuestas', 'Un alumno pide mover su práctica. Le ofrece los huecos libres y la cambia.'),
        ('08:00', 'Avisos', 'Recuerda las prácticas de hoy, con la hora y el punto de recogida.'),
        ('09:05', 'Informes', 'Te llega el resumen de la noche al móvil.'),
        ('10:02', 'Seguimiento', 'Escribe a quien preguntó por el intensivo. Contesta: «Me apunto».')]),
    'academia': ('Academia', 'Academia', [
        ('22:30', 'Respuestas', '«¿Quedan plazas para el grupo de la tarde?» Contestado en 8 segundos, con tus horarios.'),
        ('22:33', 'Agenda', 'Miércoles a las 19:00. Prueba de nivel reservada.'),
        ('23:47', 'Respuestas', 'Una madre pregunta por las notas de su hijo. Lo pasa a su profesor.'),
        ('08:00', 'Avisos', 'Recuerda las pruebas de nivel de hoy.'),
        ('09:05', 'Informes', 'Te llega el resumen de la noche al móvil.'),
        ('10:02', 'Seguimiento', 'Escribe a quien vino a la clase de prueba. Contesta: «¿Cómo me matriculo?».')]),
    'compraventa': ('Coches', 'Compraventa', [
        ('22:30', 'Respuestas', '«¿Sigue disponible el Golf blanco?» Contestado en 8 segundos, con año, kilómetros y precio.'),
        ('22:34', 'Agenda', 'Lunes a las 17:00. Visita cerrada para verlo y probarlo.'),
        ('23:47', 'Respuestas', 'Piden tasar un León de 2015. Recoge los datos y te deja a ti la cifra.'),
        ('08:00', 'Avisos', 'Recuerda la visita a los compradores de hoy.'),
        ('09:05', 'Informes', 'Te llega el resumen de la noche al móvil.'),
        ('10:02', 'Seguimiento', 'Entra un SUV y avisa a quien buscaba uno. Contesta: «¿Puedo ir hoy?».')]),
    'otro': ('Otro', 'Otro', [
        ('22:20', 'Respuestas', '«¿Hacen envíos? ¿Cuánto cuesta?» Contestado en 8 segundos, con tus precios.'),
        ('22:24', 'Agenda', 'Mañana a las 12:00. Cita o pedido cerrado y apuntado.'),
        ('23:47', 'Respuestas', 'Llega una queja. No discute: te la deja a ti, con la conversación entera.'),
        ('08:00', 'Avisos', 'Recuerda lo que toca hoy a cada cliente.'),
        ('09:05', 'Informes', 'Te llega el resumen de la noche al móvil.'),
        ('10:02', 'Seguimiento', 'Escribe a quien preguntó y no compró. Contesta: «Lo quiero».')]),
}
PUESTOS = [
    ('respuestas', 'Respuestas', 'Contesta en segundos, con tus precios y tus horarios.'),
    ('agenda', 'Agenda', 'Ofrece huecos reales y deja la cita cerrada.'),
    ('seguimiento', 'Seguimiento', 'Vuelve a escribir al que preguntó y no compró.'),
    ('memoria', 'Memoria', 'Se acuerda de cada cliente y de lo que te pidió.'),
    ('contenido', 'Contenido', 'Prepara y publica en tus redes.'),
    ('seo', 'SEO', 'Trabaja para que te encuentren en Google y en ChatGPT.'),
    ('informes', 'Informes', 'Cada lunes, los números de tu semana.'),
    ('facturas', 'Facturas', 'Las deja preparadas a fin de mes.'),
]

CSS = '''
.ig-h{position:relative;isolation:isolate;overflow:hidden;background:var(--bg)}
.ig-t{padding-top:26px;position:relative;z-index:2}
.ig-t h1{font-size:clamp(41px,11.4vw,54px);line-height:.98;max-width:11.5ch}
.ig-t .ig-l{font-size:18px;line-height:1.45;color:var(--ink-soft);margin-top:14px;max-width:34ch}
.paso{margin-top:20px;max-width:520px}
.paso label,.paso .et{display:block;font-size:15px;font-weight:700;margin-bottom:8px}
.caja{display:grid;gap:10px}
.paso input,.fin input{width:100%;min-height:58px;border-radius:16px;border:2px solid transparent;padding:0 18px;font-size:18px;font-weight:600;background:#fff;color:var(--dark)}
.paso input::placeholder,.fin input::placeholder{color:#687086;font-weight:500}
.paso input:focus,.fin input:focus{outline:none;border-color:#5B8CFF;box-shadow:0 0 0 4px rgba(91,140,255,.35)}
.paso .btn,.fin .btn{width:100%;min-height:58px;font-size:18px;border:0;cursor:pointer}
.b-luz{background:#2F62F0;color:#fff}.b-luz:hover{background:#2452D6}
.paso .btn:focus-visible,.fin .btn:focus-visible,.ig-b .btn:focus-visible,.sec-b button:focus-visible{outline:3px solid #fff;outline-offset:3px}
.paso small,.fin small{display:block;font-size:14px;line-height:1.45;margin-top:12px;color:var(--ink-soft)}
.fin small{color:#DCE6FF}
.paso .otra{background:none;border:0;color:var(--sky);font:inherit;font-size:15px;font-weight:700;padding:10px 0;margin-left:8px;cursor:pointer;text-decoration:underline;text-underline-offset:3px}
.mal{font-size:15px;font-weight:700;color:#FFB4A6;margin-top:10px}
.fin .mal{color:#fff}
.hecho{border-radius:20px;background:#0F1E45;padding:24px 22px;margin-top:20px;max-width:520px;outline:none}
.hecho b{display:block;font-size:24px;letter-spacing:-.03em;line-height:1.15}.hecho p{margin-top:8px;color:var(--ink-soft)}
.hecho .btn{margin-top:18px}
.fin .hecho{background:var(--dark)}
[hidden]{display:none!important}
/* la oficina de noche */
.esc{position:relative;width:100%;max-width:600px;margin:4px auto 0;aspect-ratio:780/900;-webkit-mask-image:linear-gradient(#0000,#000 9%,#000 91%,#0000);mask-image:linear-gradient(#0000,#000 9%,#000 91%,#0000)}
.esc img,.esc video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.esc video{opacity:0;transition:opacity .5s}.esc video.on{opacity:1}
.rot{position:absolute;left:var(--x);top:var(--y);width:var(--an);height:var(--al);container-type:size;display:flex;align-items:center;justify-content:center;text-align:center}
.rot span{display:block;font-weight:800;letter-spacing:-.035em;line-height:1;color:#fff;white-space:pre;font-size:var(--fs,16cqw);text-shadow:0 0 .06em #fff,0 0 .28em #5B8CFF,0 0 .75em #2F62F0}
.rot.enc span{animation:enc .62s steps(1) both}
@keyframes enc{0%{opacity:.08}14%{opacity:.9}22%{opacity:.15}38%{opacity:1}46%{opacity:.35}58%,100%{opacity:1}}
.av{position:relative;z-index:3;margin:-58px auto 0;width:calc(100% - 2*var(--m));max-width:440px}
.av .noti{position:relative}
.av-c{display:grid}.av-c>div{grid-area:1/1;opacity:0;transform:translateY(16px) scale(.97);transition:opacity .16s,transform .16s}
.av-c>div.on{opacity:1;transform:none;transition:opacity .4s .16s,transform .4s .16s}
.av-i{display:grid;grid-template-columns:44px minmax(0,1fr) auto;gap:12px;align-items:center;background:#F4F6FB;color:var(--dark);border-radius:20px;padding:13px 15px;min-height:78px}
.av-i i{width:44px;height:44px;border-radius:12px;overflow:hidden;background:#101A38}.av-i i img{width:100%;height:100%;object-fit:cover;object-position:32% 78%;transform:scale(1.9);transform-origin:32% 72%}
.av-i b{display:block;font-size:15.5px;line-height:1.2}.av-i span{display:block;font-size:14.5px;line-height:1.35;color:#3D4558;margin-top:2px}.av-i time{font-size:13.5px;color:#545C6E;align-self:start;font-variant-numeric:tabular-nums}
.av p{font-size:14px;color:var(--ink-soft);text-align:center;margin-top:12px}
/* clientes */
.ig-c{padding:44px 0 46px}
.ig-c h2{font-size:18px;letter-spacing:-.015em;line-height:1.35;font-weight:700;text-align:center;color:var(--ink-soft)}
.ig-c ul{list-style:none;margin:24px 0 0;padding:0;display:flex;flex-wrap:wrap;justify-content:center;gap:22px 18px}
.ig-c li{width:96px;display:grid;justify-items:center;gap:10px;text-align:center;font-size:13.5px;font-weight:700;line-height:1.2}
.ig-c img{height:44px;width:auto;max-width:76px;object-fit:contain}
/* una noche */
.no h2,.pu h2,.pb h2,.px h2,.du h2,.fin h2,.id h2{font-size:clamp(35px,9.6vw,68px)}
.no .lead{color:var(--ink-soft)}
.sec-b{display:flex;flex-wrap:wrap;gap:8px;margin:26px 0 22px}
.sec-b button{min-height:46px;padding:0 18px;border-radius:999px;border:0;background:#1B2A55;color:#fff;font-size:16px;font-weight:700;cursor:pointer;transition:background .2s}
.sec-b button[aria-pressed=true]{background:#fff;color:var(--dark)}
.li{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.li li{display:grid;grid-template-columns:74px minmax(0,1fr);gap:14px;border-radius:18px;padding:18px 18px 19px;background:var(--fo);color:var(--ti)}
.li time{font-size:22px;font-weight:800;letter-spacing:-.04em;font-variant-numeric:tabular-nums;line-height:1.15}
.li b{display:flex;align-items:center;gap:8px;font-size:16px}.li b::before{content:"";width:10px;height:10px;border-radius:50%;background:var(--co);flex:none}
.li p{font-size:16.5px;line-height:1.45;margin-top:5px}
.li li:nth-child(1){--fo:#101B3F;--ti:#fff}.li li:nth-child(2){--fo:#142250;--ti:#fff}.li li:nth-child(3){--fo:#1A2D6B;--ti:#fff}
.li li:nth-child(4){--fo:#3158CC;--ti:#fff}.li li:nth-child(4){--co:#fff!important}.li li:nth-child(5){--fo:#B9CDFF;--ti:#0A0F1E}.li li:nth-child(6){--fo:#fff;--ti:#0A0F1E}
.js .li.cae li{animation:cae .5s cubic-bezier(.2,.7,.2,1) both;animation-delay:calc(var(--i)*85ms)}
@keyframes cae{from{opacity:0;transform:translateY(20px)}}
.ig-n{font-size:15px;color:var(--ink-soft);margin-top:16px}
.f-bone .ig-n{color:var(--dark-soft)}
/* puestos */
.gr{list-style:none;margin:32px 0 0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:26px 12px}
.gr img{width:100%;height:auto;aspect-ratio:1;object-fit:cover;border-radius:18px;background:#101A38}
.gr b{display:block;font-size:19px;letter-spacing:-.025em;margin-top:12px}.gr span{display:block;font-size:15.5px;line-height:1.42;margin-top:3px;color:#2B3346}
.b-osc{background:var(--dark);color:#fff}.b-osc:hover{background:#1B2440}
.cen{margin-top:34px}.cen .btn{width:100%}
/* pruebas */
.pb .re{display:grid;gap:22px;margin-top:30px;align-items:center}
.pb .re img{width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;border-radius:22px}
.pb strong{display:block;font-size:clamp(50px,14vw,104px);font-weight:800;letter-spacing:-.055em;line-height:.92}
.pb .re p{font-size:18px;color:var(--ink-soft);margin-top:12px;max-width:34ch}
.ot{list-style:none;padding:0;margin:44px 0 0;display:grid;gap:34px}
.ot strong{font-size:clamp(44px,12vw,72px)}
.ot b{display:block;font-size:16px;color:var(--sky);margin-top:10px}.ot span{display:block;font-size:16.5px;line-height:1.45;color:var(--ink-soft);margin-top:3px;max-width:40ch}
/* precio */
.px ol{list-style:none;margin:30px 0 0;padding:0;display:grid;gap:22px}
.px ol b{display:block;font-size:23px;letter-spacing:-.03em;color:var(--blue)}.px ol span{display:block;font-size:17px;line-height:1.45;margin-top:3px;max-width:44ch}
.pl{display:grid;gap:12px;margin-top:38px}
.pl>div{border-radius:24px;padding:26px 24px 28px;color:#fff;background:var(--dark)}.pl>div+div{background:var(--blue)}
.pl h3{font-size:25px;letter-spacing:-.035em}.pl p{font-size:16.5px;line-height:1.48;margin-top:8px;color:#DCE4F7;max-width:44ch}
.pl strong{display:block;font-size:clamp(60px,17vw,92px);letter-spacing:-.06em;line-height:.9;font-weight:800;margin-top:26px}.pl strong small{font-size:20px;letter-spacing:-.01em;font-weight:700;margin-left:4px}
.pl em{display:block;font-style:normal;font-weight:700;font-size:16.5px;margin-top:10px}
/* dudas */
.du details{background:var(--navy);border-radius:18px;padding:0 20px;margin-top:8px}.du .ds{margin-top:28px}
.du summary{cursor:pointer;list-style:none;display:flex;justify-content:space-between;align-items:center;gap:16px;padding:20px 0;font-size:18.5px;font-weight:700;letter-spacing:-.015em;line-height:1.25}
.du summary::-webkit-details-marker{display:none}.du summary::after{content:"+";font-size:27px;line-height:1;color:var(--sky);transition:transform .2s}.du details[open] summary::after{transform:rotate(45deg)}
.du details p{padding:0 0 22px;font-size:16.5px;line-height:1.55;color:#DCE2EE;max-width:66ch}
/* cierre */
.car{position:relative;width:100%;max-width:460px;aspect-ratio:10.4/3.5;border-radius:20px;background:#04060D;border:4px solid #8DB0FF;box-shadow:0 0 0 1px #2F62F0,0 0 44px rgba(141,176,255,.55);margin-bottom:34px;overflow:hidden}.car .rot{inset:0;left:0;top:0;width:100%;height:100%}
.fin h2{font-size:clamp(35px,9.6vw,58px)}.fin .lead{color:#fff}
.fin form{display:grid;gap:14px;margin-top:28px;max-width:560px}.fin label{display:grid;gap:7px;font-size:16px;font-weight:700}.fin label i{font-style:normal;font-weight:500;color:#DCE6FF}
.fin .btn.b-line{margin-top:12px;font-size:17px}
/* ideas */
.id .lead{color:var(--ink-soft)}
.id ul{list-style:none;padding:0;margin:28px 0 0;display:grid;gap:14px}
.id a{display:block;text-decoration:none;background:var(--navy);border-radius:22px;overflow:hidden}.id a div{padding:18px 20px 22px}
.id a img{width:100%;height:auto;aspect-ratio:19/10;object-fit:cover}.id a b{display:block;font-size:18px;line-height:1.2;letter-spacing:-.02em}.id a span{display:block;font-size:15.5px;line-height:1.4;color:var(--ink-soft);margin-top:5px}
.ig-p{padding:34px 0 calc(110px + env(safe-area-inset-bottom,0px));font-size:15px;color:var(--ink-soft)}.ig-p .w{display:flex;flex-wrap:wrap;gap:6px 18px}.ig-p a{padding:4px 0}
/* barra de abajo */
.ig-b{position:fixed;left:0;right:0;bottom:0;z-index:60;padding:10px 14px calc(10px + env(safe-area-inset-bottom,0px));background:rgba(6,8,14,.9);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);display:grid;grid-template-columns:minmax(0,1fr) 56px;gap:10px;transform:translateY(110%);visibility:hidden;transition:transform .3s,visibility .3s}
.ig-b.on{transform:none;visibility:visible}
.ig-b .btn{min-height:56px;font-size:17.5px;padding:0 16px}.ig-b .wa{background:#25D366;color:#fff;padding:0}.ig-b .wa svg{width:28px;height:28px}
@media (min-width:601px) and (max-width:899px){.esc{max-width:none;margin-top:-30px}}
.nav .brand{padding:7px 0}
@media (min-width:620px){.gr{grid-template-columns:repeat(4,1fr);gap:34px 18px}.pb .re{grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:44px}.ot{grid-template-columns:repeat(2,1fr);gap:28px}.ot strong{font-size:clamp(38px,6.4vw,92px);white-space:nowrap}.pl{grid-template-columns:1fr 1fr}.px ol{grid-template-columns:repeat(3,1fr)}.id ul{grid-template-columns:1fr 1fr}.cen .btn{width:auto}.ig-c li{width:120px}}
@media (min-width:900px){
.ig-h{min-height:min(calc(100svh - 68px),56.25vw);display:grid;align-items:center}
.ig-t{padding-top:0;padding-bottom:40px;width:100%}.ig-t>*{max-width:46%}.ig-t h1{font-size:clamp(50px,5vw,80px);max-width:54%}.ig-t .ig-l{font-size:clamp(18px,1.5vw,23px);margin-top:22px}
.paso{margin-top:32px;max-width:min(46%,540px)!important}.hecho{max-width:min(46%,540px)!important}
.caja.una{grid-template-columns:minmax(0,1fr) auto}.caja.una .btn{width:auto}
.esc{position:absolute;z-index:0;left:0;top:0;margin:0;width:100%;max-width:none;aspect-ratio:16/9;-webkit-mask-image:linear-gradient(#0000,#000 13%,#000 80%,#0000 98%);mask-image:linear-gradient(#0000,#000 13%,#000 80%,#0000 98%)}
.av{position:absolute;left:max(var(--m),calc((100vw - var(--max))/2 + var(--m)));bottom:26px;margin:0;width:400px}
.av p{text-align:left;margin-top:8px}
.no .w{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:0 clamp(40px,6vw,110px);align-items:start}.no .no-t{position:sticky;top:110px}
.li li{grid-template-columns:104px minmax(0,1fr);padding:22px 26px}.li time{font-size:28px}
.du .w{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:0 clamp(40px,6vw,110px)}.du .ds{margin-top:0}
.fin .w{display:grid;grid-template-columns:1fr 1fr;gap:0 clamp(40px,6vw,110px);align-items:center}.fin form{margin-top:0;max-width:none}
.pb .re img{aspect-ratio:1}
.ig-p{padding-bottom:44px}.ig-b{display:none}
}
@media (min-width:900px) and (max-height:859px){.av{display:none}}
@media (prefers-reduced-motion:reduce){.rot.enc span,.js .li.cae li{animation:none}.av-c>div{transition:none}}
'''

JS = r'''
(function(){
  'use strict';
  var d=document, $=function(s,r){return (r||d).querySelector(s)}, $$=function(s,r){return [].slice.call((r||d).querySelectorAll(s))};
  var URL_LEAD='https://zenia-leads-vmox.onrender.com/lead', red=/tiktok/.test(location.pathname)?'tiktok':'ig', camino='/'+red+(location.search||'');
  var qa=window.__qa||/[?&]qa\b/.test(location.search)||location.hostname==='localhost'||location.hostname==='127.0.0.1'||navigator.webdriver;
  var quieto=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  var D=JSON.parse($('#ig-data').textContent), nombre='', sector='';
  function ev(n,o){try{gtag('event',n,o||{})}catch(e){}}
  function manda(c){c.site='zenia';c.path=camino.slice(0,200);c.ref=d.referrer||(red+'-bio');c.locale='es';if(qa){window.__enviado=c;return}
    var t=JSON.stringify(c);try{if(!(navigator.sendBeacon&&navigator.sendBeacon(URL_LEAD,t)))fetch(URL_LEAD,{method:'POST',body:t,keepalive:true})}catch(e){}}
  d.addEventListener('click',function(e){var a=e.target.closest?e.target.closest('a[href*="wa.me"]'):null;if(a){manda({});ev('whatsapp_click',{source:red+'_bio'})}},true);

  /* ---- la escena: el vídeo se carga después de la foto, y según el tamaño de la pantalla ---- */
  var esc=$('.esc'), ancho=window.matchMedia&&matchMedia('(min-width:900px)').matches;
  if(!quieto&&!(navigator.connection&&navigator.connection.saveData)){
    var v=d.createElement('video');v.muted=true;v.loop=true;v.playsInline=true;v.setAttribute('muted','');v.setAttribute('playsinline','');v.setAttribute('aria-hidden','true');
    v.src=D.a+'/oficina-noche-'+(ancho?'ancho':'movil')+'.mp4';v.addEventListener('playing',function(){v.classList.add('on')});esc.insertBefore(v,$('.rot',esc));
    var toca=function(){var p=v.play();if(p&&p.catch)p.catch(function(){})};toca();
    if('IntersectionObserver' in window)new IntersectionObserver(function(x){x[0].isIntersecting?toca():v.pause()}).observe(esc);
  }

  /* ---- el cartel: el nombre se ajusta al hueco, en una o dos líneas ---- */
  var rots=$$('.rot'), cx=d.createElement('canvas').getContext('2d');
  function limpio(t){t=t.replace(/\s+/g,' ').trim();var m=t.match(/^(?:https?:\/\/)?(?:www\.)?([a-z0-9-]+)\.[a-z.]{2,}(?:\/.*)?$/i);if(m)t=m[1].replace(/-/g,' ');return t.replace(/^@/,'').split(',')[0].trim().slice(0,42)}
  function rotula(t){
    cx.font='800 100px Manrope,system-ui,sans-serif';
    var anc=function(s){return cx.measureText(s).width*.965/100}, R=.291*1.0, mejor=null; /* alto/ancho del cartel */
    var pal=t.split(' '), ops=[[t]];for(var i=1;i<pal.length;i++)ops.push([pal.slice(0,i).join(' '),pal.slice(i).join(' ')]);
    ops.forEach(function(l){var w=Math.max.apply(null,l.map(anc)), fs=Math.min(.86/w,R*(l.length>1?.40:.60));if(!mejor||fs>mejor.fs*(l.length>1?1.12:1))mejor={fs:fs,l:l}});
    rots.forEach(function(r){var s=r.firstElementChild;s.textContent=mejor.l.join('\n');s.style.setProperty('--fs',(mejor.fs*100).toFixed(2)+'cqw');r.classList.remove('enc');void r.offsetWidth;r.classList.add('enc')});
  }
  var ej=['Tu negocio','Tu taller','Tu clínica','Tu academia','Tu tienda'], n=0, gira=null;
  function rueda(){if(quieto||gira)return;gira=setInterval(function(){if(!nombre)rotula(ej[++n%ej.length])},2600)}
  function para(){clearInterval(gira);gira=null}
  function pon(t,origen){
    nombre=limpio(t);if(nombre)para();else rueda();rotula(nombre||ej[0]);
    $$('[data-nombre]').forEach(function(el){el.textContent=nombre||el.dataset.nombre});
    $$('input[name=negocio]').forEach(function(i){if(i!==origen)i.value=t});
  }
  (d.fonts&&d.fonts.ready?d.fonts.ready:Promise.resolve()).then(function(){rotula(nombre||ej[0]);rueda()});
  var tmp=null;$$('input[name=negocio]').forEach(function(i){i.addEventListener('input',function(){clearTimeout(tmp);tmp=setTimeout(function(){pon(i.value,i)},260)});i.addEventListener('focus',para)});

  /* ---- la noche de cada sector ---- */
  var li=$('.li');
  function noche(k,anima){sector=k;$$('.sec-b button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.k===k?'true':'false')});
    li.classList.remove('cae');li.innerHTML='';D.n[k][1].forEach(function(f,i){var l=d.createElement('li');l.style.setProperty('--i',i);l.style.setProperty('--co',D.c[f[1]]);l.innerHTML='<time></time><div><b></b><p></p></div>';$('time',l).textContent=f[0];$('b',l).textContent=f[1];$('p',l).textContent=f[2];li.appendChild(l)});
    if(anima){void li.offsetWidth;li.classList.add('cae')}}
  $$('.sec-b button').forEach(function(b){b.addEventListener('click',function(){noche(b.dataset.k,true);window.__sector=b.dataset.k})});

  /* ---- avisos que van saliendo ---- */
  var av=$$('.av-c>div'), q=0;if(av.length&&!quieto)setInterval(function(){if(d.hidden)return;av[q].classList.remove('on');q=(q+1)%av.length;av[q].classList.add('on')},3200);

  /* ---- pedir la demo: primero el nombre, luego el WhatsApp ---- */
  function falta(f,t,c){var m=$('.mal',f);m.textContent=t;m.hidden=!t;if(t&&c){c.setAttribute('aria-invalid','true');c.focus()}return !!t}
  $$('form input').forEach(function(i){i.addEventListener('input',function(){i.removeAttribute('aria-invalid');$('.mal',i.form).hidden=true})});
  function valeTel(t){return t.replace(/\D/g,'').length>=7||/^\S+@\S+\.\S+$/.test(t)}
  function envia(f){
    var neg=(f.elements.negocio?f.elements.negocio.value:$('#p1 input').value).trim(), tel=f.elements.contacto, ex=f.elements.extra.value.trim();
    if(neg.length<2){falta(f,'Escribe el nombre de tu negocio.',f.elements.negocio);return}
    if(!valeTel(tel.value)){falta(f,'Revisa tu WhatsApp: le faltan números.',tel);return}
    manda({kind:'qualify',src:'demo-form',brand:window.__sector?D.n[window.__sector][0]:'Otro',model:'Ver mi demo',contact:tel.value.trim().slice(0,120),city:(neg+(ex?' · '+ex:'')).slice(0,120),year:red==='ig'?'Instagram':'TikTok'});
    ev('generate_lead',{method:red+'_bio'});pon(neg);
    $$('#p1,#p2,#pf').forEach(function(x){x.hidden=true});$$('.hecho').forEach(function(x){x.hidden=false});$('.ig-b').classList.remove('on');window.__hecho=true;
    var listo=f.id==='pf'?$('.fin .hecho'):$('.ig-h .hecho');listo.focus({preventScroll:true});listo.scrollIntoView({block:'center',behavior:quieto?'auto':'smooth'});
  }
  $('#p1').addEventListener('submit',function(e){e.preventDefault();var i=this.elements.negocio;if(i.value.trim().length<2){falta(this,'Escribe el nombre de tu negocio.',i);return}
    falta(this,'');clearTimeout(tmp);pon(i.value,i);this.hidden=true;$('#p2').hidden=false;ev('demo_paso_1',{source:red+'_bio'});$('#p2').elements.contacto.focus({preventScroll:ancho})});
  $('#p2').addEventListener('submit',function(e){e.preventDefault();envia(this)});
  $('#pf').addEventListener('submit',function(e){e.preventDefault();envia(this)});
  $('.otra').addEventListener('click',function(){$('#p2').hidden=true;$('#p1').hidden=false;$('#p1 input').focus()});

  /* ---- barra de abajo: entra cuando se va la cabecera y se quita al llegar al formulario ---- */
  if('IntersectionObserver' in window){var ve={};var o=new IntersectionObserver(function(x){x.forEach(function(e){ve[e.target.id]=e.isIntersecting});$('.ig-b').classList.toggle('on',!ve.arriba&&!ve.demo&&!window.__hecho)},{rootMargin:'0px 0px -25% 0px'});o.observe($('#arriba'));o.observe($('#demo'))}
})();
'''


def escena():
    s = ';'.join(f'--{k}:{v}%' for k, v in zip(('x', 'y', 'an', 'al'), CARTEL['movil']))
    g = ';'.join(f'--{k}:{v}%' for k, v in zip(('x', 'y', 'an', 'al'), CARTEL['ancho']))
    css = f'.rot{{{s}}}@media (min-width:900px){{.rot{{{g}}}}}'
    return css, f'''<div class="esc" aria-hidden="true"><picture><source media="(min-width:900px)" srcset="{A}/oficina-noche-ancho.jpg"><img src="{A}/oficina-noche-movil.jpg" alt="" width="780" height="900" fetchpriority="high"></picture>
<div class="rot"><span>Tu negocio</span></div></div>'''


def aviso(sala, tit, txt, hora, on=False):
    return f'<div{" class=on" if on else ""}><div class="av-i"><i><img src="{A}/sala-{sala}.webp" alt="" loading="lazy" width="640" height="640"></i><div><b>{E(tit)}</b><span>{E(txt)}</span></div><time>{hora}</time></div></div>'


GWB_CSS = '''
.gw{margin-top:56px}.gw-m{position:relative;overflow:hidden;border-radius:24px;background:#0a0a0a;aspect-ratio:390/676;max-width:430px;margin:0 auto;box-shadow:0 0 0 1px rgba(255,255,255,.13)}
.gw-v{position:absolute;left:0;top:5.917%;width:100%;height:68.67%;object-fit:cover}.gw-c{position:absolute;left:0;top:0;width:100%;height:auto}
.gw-t{margin-top:22px}.gw-t b{display:block;font-size:16px;color:var(--sky);margin-top:10px}.gw-t span{display:block;font-size:17.5px;line-height:1.45;color:var(--ink-soft);margin-top:4px;max-width:46ch}.gw-t a{display:inline-block;margin-top:14px;padding:6px 0;font-weight:700}
@media (min-width:900px){.gw{margin-top:84px}.gw-m{aspect-ratio:1440/680;max-width:none}.gw-v{left:4%;top:0;height:132.35%}.gw-t{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:0 44px;align-items:center;margin-top:30px}.gw-t b{margin-top:0}}
'''
GWB_JS = r'''
(function(){var m=document.querySelector('.gw-m');if(!m||(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)||(navigator.connection&&navigator.connection.saveData)||!('IntersectionObserver' in window))return;var v=null;
new IntersectionObserver(function(x){if(x[0].isIntersecting){if(!v){v=document.createElement('video');v.className='gw-v';v.muted=true;v.loop=true;v.playsInline=true;v.setAttribute('muted','');v.setAttribute('playsinline','');v.src='/assets/ig/gwb-web-'+(matchMedia('(min-width:900px)').matches?'ancho':'movil')+'.mp4';v.style.opacity=0;v.addEventListener('playing',function(){v.style.opacity=1});m.insertBefore(v,m.querySelector('.gw-p').nextSibling)}var p=v.play();if(p&&p.catch)p.catch(function(){})}else if(v)v.pause()},{rootMargin:'200px 0px'}).observe(m)})();
'''


def caso_gwb(cifra, titulo, texto, utm):
    """La portada nueva de Global Watch Buyers en movimiento: la película del reloj con la web de verdad encima (captura sin fondo)."""
    return f'''<div class="gw"><div class="gw-m" role="img" aria-label="La portada nueva de Global Watch Buyers, con un reloj de oro en 3D que se abre pieza a pieza"><picture class="gw-p"><source media="(min-width:900px)" srcset="{A}/gwb-web-ancho.jpg"><img class="gw-v" src="{A}/gwb-web-movil.jpg" alt="" loading="lazy" width="640" height="768"></picture><picture><source media="(min-width:900px)" srcset="{A}/gwb-web-ancho-capa.webp"><img class="gw-c" src="{A}/gwb-web-movil-capa.webp" alt="" loading="lazy" width="780" height="1400"></picture></div>
<div class="gw-t"><strong>{cifra}</strong><div><b>{titulo}</b><span>{texto}</span></div><a href="https://globalwatchbuyers.com/es?utm_source={utm}&amp;utm_medium=zenia&amp;utm_campaign=caso" target="_blank" rel="noopener">Ver su web</a></div></div>'''


def pagina(red):
    ig = red == 'ig'
    nom_red, perfil = ('Instagram', 'https://www.instagram.com/zeniapartners/') if ig else ('TikTok', 'https://www.tiktok.com/@fabrizziozelada85')
    wa = E(b.wa(f'Hola, vengo de {nom_red}. Mi negocio es: '))
    css_c, esc = escena()
    a, o = PRECIOS['agente'], PRECIOS['oficina']
    t0 = NOCHE['taller'][2]
    filas = ''.join(f'<li style="--i:{i};--co:{COL[p]}"><time>{h}</time><div><b>{E(p)}</b><p>{E(x)}</p></div></li>' for i, (h, p, x) in enumerate(t0))
    datos = json.dumps({'a': A, 'c': COL, 'n': {k: [v[1], v[2]] for k, v in NOCHE.items()}}, ensure_ascii=False).replace('</', '<\\/')
    hecho = f'''<div class="hecho" role="status" tabindex="-1" hidden><b>Recibido. Ya estamos con ello.</b><p>En menos de 48 horas te llega la demo a tu WhatsApp. Mientras, en {nom_red} contamos ideas de negocio con sus números.</p><a class="btn b-white" href="{perfil}" rel="noopener">Seguir a Zenia{ARR}</a></div>'''
    dudas = [('¿Sirve para mi negocio?', 'Si tus clientes te escriben, preguntan precios o piden cita, sí. Ya trabajamos con relojes de lujo, vinos, estudios en Europa y asuntos públicos, y está preparada para talleres, clínicas, autoescuelas, academias y compraventas. La mejor respuesta es tu demo: la pruebas y lo ves.'),
             ('¿Y si se equivoca?', 'Trabaja con tu información: tus precios, tus horarios y tus normas, y la revisas tú antes de activarla. Lo que no sabe no se lo inventa: lo pasa a una persona de tu equipo con la conversación entera.'),
             ('¿Tengo que cambiar de número?', FAQ['¿Tengo que cambiar de número de WhatsApp?']),
             ('¿Cuánto tarda en estar funcionando?', 'La demo, 48 horas. Con tu visto bueno, lo dejamos funcionando en pocos días. Lo que más puede alargarlo es la verificación del número de WhatsApp con Meta, que no depende de nosotros.'),
             ('¿Mis clientes notan que es una IA?', FAQ['¿Se nota que es una IA?'])]
    return f'''<!DOCTYPE html>
<html lang="es" class="nojs" data-ver="{red}-noche">
<head>
<meta charset="UTF-8">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Zenia · La plataforma con IA que lleva tu negocio</title>
<meta name="description" content="Contesta, agenda, vende y hace seguimiento, también cuando duermes. Escribe el nombre de tu negocio y pruébala en 48 horas.">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#06080E">
<link rel="icon" type="image/svg+xml" href="/assets/icons/favicon.svg">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Zenia">
<meta property="og:title" content="La plataforma con IA que lleva tu negocio">
<meta property="og:description" content="Contesta, agenda, vende y hace seguimiento, también cuando duermes. Pruébala en 48 horas.">
<meta property="og:url" content="https://zeniapartners.com/{red}">
<meta property="og:image" content="https://zeniapartners.com{A}/og.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('consent', 'default', {{ analytics_storage: 'denied' }});
</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-HP0VQSEL68"></script>
<script>gtag('js', new Date()); gtag('config', 'G-HP0VQSEL68', {{ send_page_view: true, page_title: 'Bio landing' }});</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="/assets/z3/z3.css?v={V}">
<style>{CSS}{GWB_CSS}{css_c}</style>
<script>document.documentElement.classList.replace("nojs","js")</script>
</head>
<body>
<a class="skip" href="#main">Ir al contenido</a>
<header class="nav"><div class="w"><a class="brand" href="/es/" aria-label="Zenia, inicio"><img src="/assets/z3/zenia-logo-oscuro.png" alt="Zenia" width="480" height="130"></a><span style="flex:1"></span><a class="btn b-white" href="#demo">Pide tu demo</a></div></header>
<main id="main">
<section class="ig-h" id="arriba" aria-labelledby="h-ig">
<div class="ig-t w">
<h1 id="h-ig">La plataforma con IA que lleva tu negocio.</h1>
<p class="ig-l">Contesta, agenda, vende y hace seguimiento. También cuando duermes.</p>
<form class="paso" id="p1" novalidate><label for="ng">Escribe el nombre de tu negocio y mira el cartel</label>
<div class="caja una"><input id="ng" name="negocio" type="text" autocomplete="organization" placeholder="Taller Pérez" maxlength="60" required enterkeyhint="go"><button class="btn b-luz" type="submit">Quiero mi demo{ARR}</button></div>
<p class="mal" role="alert" hidden></p><small>En 48 horas, con tu información. Sin compromiso.</small></form>
<form class="paso" id="p2" novalidate hidden><p class="et">¿A qué WhatsApp mandamos la demo de <span data-nombre="tu negocio">tu negocio</span>?<button class="otra" type="button">Cambiar nombre</button></p>
<div class="caja"><input name="contacto" type="tel" inputmode="tel" autocomplete="tel" placeholder="+34 600 000 000" maxlength="60" aria-label="Tu WhatsApp" required><input name="extra" type="text" placeholder="Tu web o tu ciudad (opcional)" maxlength="80" aria-label="Tu web, Instagram o ciudad, opcional"><button class="btn b-luz" type="submit">Enviarme la demo{ARR}</button></div>
<p class="mal" role="alert" hidden></p><small>Solo usamos estos datos para preparar tu demo y escribirte. <a href="/privacy/">Privacidad</a></small></form>
{hecho}
</div>
{esc}
<div class="av"><div class="av-c">{aviso('respuestas', 'Respuestas', 'Contestado en 8 segundos: precio y hueco.', '23:47', True)}{aviso('agenda', 'Agenda', 'Cita cerrada: sábado a las 10:00.', '23:49')}{aviso('seguimiento', 'Seguimiento', 'Lucía no volvió a escribir. Ya tiene tu mensaje.', '10:02')}{aviso('informes', 'Informes', 'El resumen de la noche, en tu móvil.', '09:05')}</div><p>Avisos de ejemplo.</p></div>
</section>
<section class="ig-c f-black" id="clientes" aria-labelledby="h-cl"><div class="w"><h2 id="h-cl">Ya trabajan con sistemas montados por Zenia</h2>
<ul><li><img src="/assets/z3/gwb-sello.svg" alt="" height="44">Global Watch Buyers</li><li><img src="/assets/z3/ts-logo.png" alt="" height="44">Throwin’ Salt</li><li><img src="/cases/img/migrafacil-mark.png" alt="" height="44">Migrafácil</li><li><img src="/cases/img/croian-mark.svg" alt="" height="44">Croian &amp; Hein</li><li><img src="/cases/img/cicero-mark.svg" alt="" height="44">Cicero</li></ul></div></section>
<section class="no f-navy sec" id="noche" aria-labelledby="h-no"><div class="w"><div class="no-t">
<h2 id="h-no">Una noche en <span data-nombre="tu negocio">tu negocio</span>.</h2>
<p class="lead">Elige el tuyo y mira lo que pasa mientras descansas.</p>
<div class="sec-b" role="group" aria-label="Tu sector">{''.join(f'<button type="button" data-k="{k}" aria-pressed="{"true" if k == "taller" else "false"}">{E(v[0])}</button>' for k, v in NOCHE.items())}</div></div>
<div><ol class="li" aria-live="polite">{filas}</ol><p class="ig-n">Una noche de ejemplo. La tuya sale de tus precios, tus horarios y tus normas.</p></div></div></section>
<section class="pu f-bone sec" id="puestos" aria-labelledby="h-pu"><div class="w">
<h2 id="h-pu" data-r>No es solo WhatsApp. Es la oficina entera.</h2>
<p class="lead" data-r="2">Cada puesto es un agente de IA con un trabajo concreto. Empiezas por uno y sumas los que quieras.</p>
<ul class="gr">{''.join(f'<li data-r="{i % 2 + 1}"><img src="{A}/sala-{k}.webp" alt="La sala de {E(n)} en la oficina de IA" loading="lazy" width="640" height="640"><b>{E(n)}</b><span>{E(t)}</span></li>' for i, (k, n, t) in enumerate(PUESTOS))}</ul>
<p class="cen"><a class="btn b-osc" href="#demo">Quiero la mía{ARR}</a></p></div></section>
<section class="pb f-black sec" id="pruebas" aria-labelledby="h-pb"><div class="w">
<h2 id="h-pb" data-r>Ya mueve negocios de verdad.</h2>
<div class="re"><img src="{A}/reel-gimnasio.webp" alt="El vídeo del gimnasio para arreglar tu coche" loading="lazy" width="720" height="900" data-r><div data-r="2"><strong>+1 millón</strong><p>de reproducciones en Instagram con un solo vídeo, el del gimnasio para arreglar tu coche. También lo hicimos con IA, en casa.</p></div></div>
{caso_gwb('33 países', 'Global Watch Buyers', 'Su web nueva, montada por nosotros. El reloj es 3D y se abre pieza a pieza. Le escriben vendedores de relojes de lujo de 33 países, a cualquier hora.', 'instagram' if ig else 'tiktok')}
<ul class="ot"><li data-r><strong>2 M$</strong><b>Throwin’ Salt</b><span>en relojes de lujo publicados en eBay desde un WhatsApp.</span></li><li data-r="2"><strong>525.000 €</strong><b>Migrafácil</b><span>de demanda que nadie atendía, encontrada al leer 941 comentarios con IA. No son ventas.</span></li></ul>
<p class="ig-n" style="margin-top:34px"><a href="/es/casos.html">Ver cada caso con sus cifras</a></p></div></section>
<section class="px f-bone sec" id="precio" aria-labelledby="h-px"><div class="w">
<h2 id="h-px" data-r>Primero la pruebas. Luego decides.</h2>
<ol><li data-r><b>Hoy</b><span>Nos dejas el nombre de tu negocio y tu WhatsApp. Un minuto, sin llamadas.</span></li><li data-r="2"><b>En 48 horas</b><span>Te llega un enlace y la pruebas como si fueras tu cliente. No cuesta nada.</span></li><li data-r="3"><b>Si te gusta</b><span>Un ingeniero de Zenia la conecta a lo tuyo y se queda ajustándola cada semana.</span></li></ol>
<div class="pl"><div data-r><h3>Un puesto</h3><p>El agente de WhatsApp: contesta con tu información, cierra la cita y la apunta en tu CRM. Para una sede.</p><strong>{a['mes']} €<small>/mes</small></strong><em>+ {E(euros(a['alta']))} de puesta en marcha</em></div>
<div data-r="2"><h3>La oficina</h3><p>Hasta cuatro puestos conectados: respuestas, agenda, seguimiento y la memoria de cada cliente.</p><strong>{o['mes']} €<small>/mes</small></strong><em>+ {E(euros(o['alta']))} de puesta en marcha</em></div></div>
<p class="ig-n">El primer mes de cuota es gratis. Precios sin IVA, con un mínimo de tres meses. Contenido, SEO, informes y facturas van a medida, con el precio cerrado después de la demo.</p></div></section>
<section class="du f-black sec" id="dudas" aria-labelledby="h-du"><div class="w"><h2 id="h-du">Lo que todos preguntan.</h2><div class="ds">{''.join(f'<details><summary>{E(q)}</summary><p>{E(r)}</p></details>' for q, r in dudas)}</div></div></section>
<section class="fin f-blue sec" id="demo" aria-labelledby="h-fin"><div class="w"><div>
<div class="car" aria-hidden="true"><div class="rot"><span>Tu negocio</span></div></div>
<h2 id="h-fin">¿Lo encendemos?</h2>
<p class="lead">En 48 horas pruebas la tuya desde el móvil. Si no te convence, no pasa nada.</p></div>
<div><form id="pf" novalidate><label>Nombre de tu negocio<input name="negocio" type="text" autocomplete="organization" placeholder="Taller Pérez" maxlength="60" required></label>
<label>Tu WhatsApp<input name="contacto" type="tel" inputmode="tel" autocomplete="tel" placeholder="+34 600 000 000" maxlength="60" required></label>
<label><span>Tu web, Instagram o ciudad <i>(opcional)</i></span><input name="extra" type="text" placeholder="tallerperez.com" maxlength="80"></label>
<p class="mal" role="alert" hidden></p>
<button class="btn b-white" type="submit">Quiero mi demo{ARR}</button>
<small>Solo usamos estos datos para preparar tu demo y escribirte. <a href="/privacy/">Privacidad</a></small></form>
{hecho}
<a class="btn b-line" data-directo target="_blank" rel="noopener" href="{wa}">{WA_ICO}Prefiero escribir por WhatsApp</a></div></div></section>
<section class="id f-black sec" id="ideas" aria-labelledby="h-id"><div class="w"><h2 id="h-id">¿Aún no tienes negocio?</h2><p class="lead">Empieza por una idea con sus números.</p>
<ul><li><a href="/cuentas/"><img src="{A}/idea-gimnasio.webp" alt="" loading="lazy" width="760" height="400"><div><b>Un gimnasio para arreglar tu coche</b><span>Lo que cuesta montarlo, a cuánto se paga la hora y qué puede salir mal.</span></div></a></li>
<li><a href="/relojes/"><img src="{A}/idea-relojes.webp" alt="" loading="lazy" width="760" height="400"><div><b>Una plataforma de relojes</b><span>Cómo trae, tasa y vende relojes de lujo sin tener un local.</span></div></a></li></ul></div></section>
</main>
<footer class="ig-p f-black"><div class="w"><span>© 2026 Zenia Partners · Madrid</span><a href="/es/">La web completa</a><a href="/privacy/">Privacidad</a><a href="{perfil}" rel="noopener">{'@zeniapartners' if ig else 'Zenia en TikTok'}</a></div></footer>
<div class="ig-b"><a class="btn b-luz" href="#demo">Pide tu demo en 48 h{ARR}</a><a class="btn wa" href="{wa}" target="_blank" rel="noopener" aria-label="Escríbenos por WhatsApp" data-directo>{WA_ICO}</a></div>
<!-- Cada solicitud y cada clic a WhatsApp se registran con la página de origen (/ig o /tiktok, más ?p=… si lo hay) en el registro de leads de Zenia. -->
<script type="application/json" id="ig-data">{datos}</script>
<script>{JS}{GWB_JS}</script>
<script src="/assets/z3/z3.js?v={V}" defer></script>
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "eceeed460f6d465bba3b970417d5f6b0"}}'></script>
</body>
</html>
'''


if __name__ == '__main__':
    for red in ('ig', 'tiktok'):
        d = os.path.join(RAIZ, *(['v3'] if PREVIEW else []), red)
        os.makedirs(d, exist_ok=True)
        h = pagina(red)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(h)
        print(os.path.relpath(d, RAIZ), len(h) // 1024, 'KB')
