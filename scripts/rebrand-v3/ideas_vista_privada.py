#!/usr/bin/env python3
"""Copia suelta de una página de la serie para enseñarla en privado antes de subirla:  python3 scripts/rebrand-v3/ideas_vista_privada.py <clave> <carpeta de salida>
Mismos archivos que la web, con rutas relativas y sin analítica. El formulario no envía nada fuera de zeniapartners.com."""
import os, re, shutil, sys
k, out = sys.argv[1:3]; A = f"/assets/ideas/{k}/"; os.makedirs(out, exist_ok=True)
for f in ("assets/z3/z3.css", "assets/z3/zenia-logo-oscuro.png", f"assets/ideas/{k}/escena.mp4", f"assets/ideas/{k}/escena.jpg", "assets/ig/idea-gimnasio.webp"): shutil.copy(f, out)
h = open(f"ideas/{k}/index.html", encoding="utf-8").read(); d = re.search(r'name="description" content="([^"]*)"', h).group(1)
h = re.sub(r"/assets/z3/z3\.css\?v=\d+", "z3.css", h).replace("/assets/z3/zenia-logo-oscuro.png", "zenia-logo-oscuro.png").replace(A, "").replace("/assets/ig/idea-gimnasio.webp", "idea-gimnasio.webp")
h = re.sub(r'<script defer src="https://static\.cloudflareinsights[^\n]*</script>\n', "", h); h = re.sub(r'<link rel="(icon|canonical)"[^>]*>', "", h); h = re.sub(r'<meta (property="og:|name="twitter)[^>]*>', "", h)
h = h.replace(",viewport-fit=cover", "").replace('href="/', 'href="https://zeniapartners.com/')
h = h.replace("</title>", f'</title><meta name="claude:search" content="Página de una idea de negocio con calculadora. {d} Una segunda calculadora estima lo que un negocio pierde por contestar tarde. Fondo oscuro con una escena 3D de juguete. Vista previa: el formulario no envía nada.">', 1)
hot = '''<script type="module">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>'''
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(h.replace("</body>", hot + "\n</body>")); print("rutas:", sorted(set(re.findall(r'(?:src|href|data-v)="(?!https://fonts)([^"#][^"]*)"', h))))
