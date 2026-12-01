"""
Saca las imágenes de los mapas de los colegios CON sus números (images/mapas/<colegio>.jpg)
y la lista de lugares de cada mapa (para catalog.maps[].places de campaign.json).

Úsalo cuando cambien documentos/mapas-de-colegios/ o documentos/mapas/:
  pip install playwright pillow && playwright install chromium
  npm i --no-save @fontsource/cinzel @fontsource/alegreya-sans-sc @fontsource/alegreya
  python3 scripts/mapas/render_maps.py . /tmp/mapas-lugares.json
Luego copia los "places" del JSON a los mapas de campaign.json.
"""
import json, os, sys, pathlib, io
from playwright.sync_api import sync_playwright
from PIL import Image

repo = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
out_dir = repo / 'images' / 'mapas'
out_dir.mkdir(parents=True, exist_ok=True)
F = os.environ.get('FONTS_DIR', 'node_modules/@fontsource')
css = ''
for fam, sub, w, st in [('Cinzel','cinzel','500','normal'),('Cinzel','cinzel','700','normal'),('Alegreya Sans SC','alegreya-sans-sc','500','normal'),('Alegreya Sans SC','alegreya-sans-sc','700','normal'),('Alegreya','alegreya','400','normal'),('Alegreya','alegreya','600','normal'),('Alegreya','alegreya','400','italic')]:
    css += f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{st};src:url(https://fonts.local/{sub}/{sub}-latin-{w}-{st}.woff2) format('woff2')}}\n"

EXTRACT = """
(sel) => [...document.querySelectorAll(sel)].map((fig) => {
  let el = fig.nextElementSibling;
  while (el && !el.matches('ul.legend2')) el = el.nextElementSibling;
  const sec = fig.closest('section');
  const h = sec ? sec.querySelector('h2') : null;
  const lead = sec ? [...sec.querySelectorAll(':scope > p.section-lead, :scope > p.access')].map((p) => p.innerText.trim()).join('\\n') : '';
  const places = el ? [...el.querySelectorAll(':scope > li')].map((li) => {
    const b = li.querySelector('b'), i = li.querySelector('i'), p = li.querySelector('p');
    const name = b ? b.innerText.trim() : '';
    const en = i ? i.innerText.trim() : '';
    return { key: li.querySelector('.k').innerText.trim(), name: en && en !== name && !name.includes(en) ? `${name} (${en})` : name, desc: p ? p.innerText.trim() : '' };
  }) : [];
  return { title: h ? h.innerText.trim() : '', lead, places };
})
"""

def route_fonts(page):
    page.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=css))
    page.route('https://fonts.gstatic.com/**', lambda r: r.abort())
    def font(r):
        name = r.request.url.split('fonts.local/')[1]
        r.fulfill(status=200, content_type='font/woff2', body=open(f'{F}/{name.split("/")[0]}/files/{name.split("/")[1]}', 'rb').read())
    page.route('https://fonts.local/**', font)

result = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={'width': 1800, 'height': 1200}, device_scale_factor=1)
    route_fonts(page)
    # Colegios: un mapa por sección
    page.goto((repo / 'documentos/mapas-de-colegios/mapas-de-colegios.html').as_uri())
    page.wait_for_load_state('networkidle')
    page.evaluate('document.fonts.ready')
    data = page.evaluate(EXTRACT, 'figure.mapbox')
    figs = page.query_selector_all('figure.mapbox svg')
    cols = []
    for d, svg in zip(data, figs):
        svg.evaluate("(s) => { s.style.width = '1600px'; s.style.height = 'auto'; s.style.maxWidth = 'none'; s.parentElement.style.overflow = 'visible'; s.parentElement.style.maxWidth = 'none'; }")
        png = svg.screenshot()
        slug = d['title'].lower()
        Image.open(io.BytesIO(png)).convert('RGB').save(out_dir / f'{slug}.jpg', quality=84, optimize=True, progressive=True)
        cols.append({**d, 'image': f'images/mapas/{slug}.jpg'})
    result['colleges'] = cols
    # Campus: solo las leyendas (las imágenes con números ya están en documentos/mapas)
    page.goto((repo / 'documentos/mapas/mapa-del-campus.html').as_uri())
    page.wait_for_load_state('networkidle')
    result['campus'] = page.evaluate(EXTRACT, 'figure.mapbox')
    b.close()
json.dump(result, open(sys.argv[2] if len(sys.argv) > 2 else 'mapas-lugares.json', 'w'), ensure_ascii=False, indent=1)
print([(c['title'], len(c['places'])) for c in result['colleges']], [len(c['places']) for c in result['campus']])
