# Zenia v2 · rebrand «producto» (14-nov-2026)

Pedido de Fabrizzio: «hagamos un rebrand como esta marca: ventia-latam.com» y «ataquemos nichos».
De Ventia se toma el ENFOQUE (producto a la vista, promesa de resultado, nichos, precio a medida,
demo como llamada a la acción), nunca su logo, textos ni clientes.

- `build.py <raíz> [--preview]`: genera la portada ES y las páginas /es/clinicas/, /es/talleres/,
  /es/autoescuelas/. Con --preview escribe en <raíz>/v2/ con noindex (NO commitear v2/).
- `z2.css`, `z2.js`: se copian a /assets/z2/ con ?v=<epoch>.
- `iconos-integraciones.json`: símbolos de la banda «Trabajamos sobre» de la portada anterior.
- Contenido: solo cifras de casos reales (GWB 831/33/10 de 12; Throwin' Salt 54/23/2 M$).
  Teléfono y panel = negocio de EJEMPLO, rotulado. Sin «10x», «-40 %», etc. de la portada anterior.
- Formulario «tu demo en 48 h»: beacon a gaia {site:zenia, kind:qualify, src:demo-form,
  model:"Ver mi demo", city:<web>} → aviso de lead por correo (notifier).
- **EN VIVO desde el 14-nov-2026** (commits 04e76b4 y 7e775c7): portada ES + 3 nichos, imágenes para
  compartir `assets/images/og-z2-*.jpg`, sitemap con los 3 nichos, GA4 sin cookies + Cloudflare.
  Inglés pendiente. El guard (`~/.zenia-seo-guard/inject_ctas.py`) ya no depende del botón flotante
  de esta portada (usa `~/.zenia-seo-guard/float_canon.html`).

- **14-nov-2026: portada EN** (`index.html`) con `build_en.py` (commit 35799ec). Regenerar todo:
  `python3 scripts/rebrand-v2/build.py . && python3 scripts/rebrand-v2/build_en.py .`
  La redirección de idioma va la primera en el <head> de index.html (no quitarla).

- **3-dic-2026: nichos /es/compraventas/ y /es/academias/** (sin publicar). Enfoque «un ingeniero de nuestro
  equipo dentro de tu negocio» (sección «Cómo trabajamos») en compraventas, academias, autoescuelas y talleres
  (las que llevan `lo_tuyo` en NICHOS). Bloque «Precio» con `PRECIOS` (390 € + 149 €/mes una sede; 590 € + 199 €
  con 2-3 sedes; Oficina de IA 1.490 € + 349 €/mes) detrás de `MOSTRAR_PRECIO`. La portada sigue con sus 3
  sectores en el WhatsApp y el CRM (`PORTADA_NICHOS`); los nichos nuevos solo entran como tarjetas y en el pie.
  El JSON-LD de la organización de la portada sale de `org-es.json` (copia del publicado).
  Imágenes og de los nichos nuevos: `python3 scripts/rebrand-v2/og_nichos.py .` (fuente en `og/`).
  OJO: `build.py` también reescribe `es/caso-migrafacil.html` con una descripción más larga que la recortada por
  el autofix de SEO; el 3-dic se dejó la publicada tal cual.
