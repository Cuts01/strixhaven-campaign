# Genera el Panel del Alumno: una sola página con pestañas y TODO el contenido dentro (sin abrir pestañas nuevas).
# Uso: python3 gen.py <carpeta documentos/ del repo> <campaign.json> <salida.html>
# Solo usa documentos para alumnos (los del repo). Nunca añadir aquí material del DM ni PNJ fuera de NPC's conocidos.
import base64, html, json, pathlib, re, sys

DOCS_DIR = pathlib.Path(sys.argv[1])
CAMP = json.loads(pathlib.Path(sys.argv[2]).read_text())["campaign"]
OUT = pathlib.Path(sys.argv[3])
HERE = pathlib.Path(__file__).parent
e = html.escape

FECHA = "7 de diciembre de 2026"
# Avisos del Strixhaven Star (noticias del mundo, no cambios de la app): viven en campaign.json (catalog.news)
# para que la app y el panel muestren lo mismo. El número completo está en documentos/strixhaven-star/.
NEWS = [(n["date"], n["text"]) for n in CAMP["catalog"].get("news", [])]

# clave -> (archivo dentro de documentos/, modo) ; modo "auto" = alto según contenido, "app" = alto de pantalla con su propio scroll
FRAMES = {
    "mi-horario": ("cursos/selector-de-horario.html", "auto"),
    "catalogo": ("cursos/catalogo-de-cursos.html", "auto"),
    "inscripcion": ("cursos/inscripcion-ano-0.html", "auto"),
    "planificador": ("planificador/planificador-decenal.html", "auto"),
    "evaluacion": ("evaluacion/evaluacion.html", "auto"),
    "seguimiento": ("seguimiento/hoja-de-seguimiento.html", "auto"),
    "temario": ("temario/temario.html", "auto"),
    "tareas": ("tareas/tareas-de-cada-decena.html", "auto"),
    "decena": ("calendario-decenal/calendario-decenal.html", "auto"),
    "orrithia": ("calendario-de-orrithia/eventos-conocidos.html", "auto"),
    "becas": ("becas/becas-deportivas.html", "auto"),
    "npcs": ("npcs-conocidos/npcs-conocidos.html", "auto"),
    "mapas": ("mapas/mapa-del-campus.html", "auto"),
    "colegios": ("mapas-de-colegios/mapas-de-colegios.html", "auto"),
    "star": ("strixhaven-star/strixhaven-star.html", "auto"),
}

# Script que se mete en cada documento: avisa del alto, resuelve enlaces internos (#...) y recibe el tema claro/oscuro.
BRIDGE = """<script>(function(){
var key=%s;
function h(){var d=document.documentElement,b=document.body;if(!b)return d.scrollHeight;/* alto del contenido (no del marco), para que el marco también encoja cuando la hoja se acorta */var n=Math.ceil(b.getBoundingClientRect().bottom+window.scrollY+(parseFloat(getComputedStyle(b).marginBottom)||0)+(parseFloat(getComputedStyle(d).paddingBottom)||0));return n>0?n:Math.max(d.scrollHeight,b.scrollHeight);}
function send(){try{parent.postMessage({panel:1,key:key,height:h()},'*');}catch(_){}}
window.addEventListener('load',send);
try{new ResizeObserver(send).observe(document.documentElement);}catch(_){setInterval(send,1000);}
document.addEventListener('click',function(ev){
  var a=ev.target.closest&&ev.target.closest('a[href]');if(!a)return;
  var href=a.getAttribute('href')||'';
  if(href.charAt(0)==='#'){ev.preventDefault();var el=href.length>1&&document.getElementById(decodeURIComponent(href.slice(1)));
    if(el){var r=el.getBoundingClientRect();try{parent.postMessage({panel:1,key:key,scrollTo:r.top+window.scrollY},'*');}catch(_){}
      try{window.scrollTo({top:r.top+window.scrollY-12,behavior:'smooth'});}catch(_){}}
    return;}
  ev.preventDefault();
},true);
window.addEventListener('message',function(m){var d=m.data;if(d&&d.panelTheme!==undefined){
  if(d.panelTheme)document.documentElement.setAttribute('data-theme',d.panelTheme);else document.documentElement.removeAttribute('data-theme');}});
try{parent.postMessage({panel:1,key:key,ready:1},'*');}catch(_){}
})();</script>"""


def data_uri(p: pathlib.Path) -> str:
    mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}[p.suffix[1:].lower()]
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def load(key, rel):
    p = DOCS_DIR / rel
    s = p.read_text()
    # La imagen numerada <figure class="appmap"> es solo para la app (el panel ya muestra el mapa con sus números)
    s = re.sub(r'\s*<figure class="appmap">.*?</figure>', "", s, flags=re.S)
    # imágenes locales -> data URI
    def rep(m):
        attr, val = m.group(1), m.group(2)
        if val.startswith(("http", "data:", "#")):
            return m.group(0)
        f = (p.parent / val)
        if f.exists() and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            return f'{attr}="{data_uri(f)}"'
        return m.group(0)
    s = re.sub(r'\b(src|href)="([^"]+)"', rep, s)
    s = s.replace('target="_blank"', "")
    bridge = BRIDGE % json.dumps(key)
    s = s.replace("</body>", bridge + "</body>") if "</body>" in s else s + bridge
    return s


docs = {k: load(k, rel) for k, (rel, _) in FRAMES.items()}
modes = {k: m for k, (_, m) in FRAMES.items()}

# ---- Inicio: reglas y guía (de campaign.json, que ya es público) ----
def paras(t):
    return "".join(f"<p>{e(x)}</p>" for x in t.split("\n") if x.strip())

DAYS = CAMP["calendar"]["dayNames"]
MONTHS = CAMP["calendar"]["monthNames"]
st = CAMP["calendar"]["start"]

def fecha(week, day):
    n = (week - 1) * 10 + (day - 1)
    d = st["day"] - 1 + n
    m = st["month"] - 1 + d // 30
    y = st["year"] + m // 12
    return f"{DAYS[day-1].lower()} {d % 30 + 1} de {MONTHS[m % 12]}" + ("" if y == st["year"] else f" de {y}")

evs = sorted([x for x in CAMP["events"] if not x["id"].startswith("ev-entrega-s")], key=lambda x: (x["week"], x["day"]))
def fecha_ev(x):
    # Las cinco fiestas van fuera de mes: en la app se apuntan en el domingo 30 anterior.
    if x["id"].startswith("ev-fiesta-"):
        return "tras el " + fecha(x["week"], x["day"]).split(" ", 1)[1]
    return fecha(x["week"], x["day"])
ev_html = '<li><time>cada dracones</time><span>Laboratorios y entrega de la decena: una prueba menor por curso (los viernes y dracones hay laboratorios; antes de un descanso, en la última clase)</span></li>' + "".join(f'<li><time>{e(fecha_ev(x))}</time><span>{e(x["title"])}</span></li>' for x in evs)
guide_html = "".join(
    f'<details class="acc"{" open" if i == 0 else ""}><summary>{e(g["title"])}</summary><div class="acc-b">{paras(g["text"])}</div></details>'
    for i, g in enumerate(CAMP["catalog"]["guide"]))
rules_html = "".join(f"<li>{e(x)}</li>" for x in CAMP["notes"].split("\n") if x.strip())
def headline(t):  # «Titular: resto» -> titular en negrita
    h, sep, rest = t.partition(": ")
    return f"<b>{e(h)}:</b> {e(rest)}" if sep and len(h) <= 60 else e(t)
news_html = "".join(f"<li><time>{e(f)}</time><span>{headline(t)}</span></li>" for f, t in NEWS)

# ---- Relaciones: personas de NPC's conocidos (nombre + subtítulo) ----
npc_src = (DOCS_DIR / "npcs-conocidos/npcs-conocidos.html").read_text()
known = []
for m in re.finditer(r'<h2[^>]*>([^<]+)</h2>\s*(?:<p class="linea">([^<]*)</p>)?', npc_src):
    known.append({"name": html.unescape(m.group(1).strip()), "tag": html.unescape((m.group(2) or "").strip())})
assert known, "no se encontraron personas en NPC's conocidos"

# ---- Sugerencias para Relaciones: SOLO nombres que los jugadores ya ven (NPC's conocidos, campaign.json y los PJ) ----
PJ = ["Liora Rosethorn", "Bastian Everhart", "Barty", "Fern Berry", "Pispirus Nais", "Luka Doe"]
TITLES = r"^(Profesor(?:a|es|as)?|Decan(?:o|a|os|as)|Instructor(?:a)?|Entrenador(?:a)?)\s+"
people = {}
# Conocidos por elección (DM, 7-dic): quién lleva cada club, equipo y trabajo, para añadirlo a «Mis relaciones» del alumno
# que lo eligió. Las presidencias y capitanías ocultas se añaden en el navegador, desde los datos del selector.
CHOICE = None
bychoice = {}
def add(name, role):
    name = re.sub(r"\s+", " ", name).strip(" .;,")
    if len(name) < 3 or len(name) > 60 or not name[0].isupper():
        return
    if CHOICE:
        w = bychoice.setdefault(CHOICE, [])
        if [name, role] not in w:
            w.append([name, role])
    r = people.setdefault(name, [])
    if role not in r:
        r.append(role)
def staff(txt, role):
    for part in re.split(r"\s+·\s+ayudante:\s+", txt or ""):
        part = part.split(" · ")[0].split(";")[0]
        part = re.sub(TITLES, "", part.strip())
        for n in re.split(r"\s+[ye]\s+(?:la |el )?", part):
            n = re.split(r",| es | que | prepara ", n)[0]
            n = re.sub(TITLES, "", n.strip())
            add(n, role)
def student(txt, role):
    if not txt:
        return
    m = re.match(r"([^(]+?)\s*\(([^)]*)\)", txt)
    extra = ""
    if m:
        bits = [b for b in m.group(2).split(" · ") if b not in role]
        extra = " · " + " · ".join(bits) if bits else ""
    add(m.group(1) if m else txt, role + extra)
for k in known:
    add(k["name"], "NPC conocido · " + k["tag"] if k["tag"] else "NPC conocido")
for n in PJ:
    add(n, "Personaje jugador")
cat = CAMP["catalog"]
for c in cat["courses"]:
    parts = re.split(r"\s+·\s+ayudante:\s+", c.get("prof") or "")
    staff(parts[0], f"Profesorado · {c['code']}")
    for a in parts[1:]:
        staff(a, f"Ayudante · {c['code']}")
# Líderes ocultos: en las sugerencias solo van los que el DM reveló (catalog.leaders.revealed); el resto, solo a quien elige.
LEAD = cat.get("leaders") or {}
REV = set(LEAD.get("revealed") or [])
def unb64(x):
    return base64.b64decode(x).decode("utf-8") if x else ""
def lead(kind, id_, role, plain):
    if not ("*" in REV or id_ in REV or f"{id_}.{role}" in REV):
        return ""
    return plain or unb64(((LEAD.get(kind) or {}).get(id_) or {}).get(role, ""))
for c in cat["clubs"]:
    student(lead("clubs", c["id"], "president", c.get("president")), f"Presidencia · {c['name']}")
    student(lead("clubs", c["id"], "vice", c.get("vice")), f"Vicepresidencia · {c['name']}")
    CHOICE = c["id"]; staff(c.get("sponsor"), f"Patrocina · {c['name']}"); CHOICE = None
for t in cat["teams"]:
    student(lead("teams", t["id"], "captain", t.get("captain")), f"Capitanía · {t['name']}")
    student(lead("teams", t["id"], "vice", t.get("vice")), f"Cocapitanía · {t['name']}")
    CHOICE = t["id"]; staff(t.get("coach"), f"Entrena · {t['name']}"); CHOICE = None
for j in cat["jobs"]:
    # «Profesora Willowdusk; Morrow Pike es el jefe de cuadrilla», «Cleaner, el autómata…, y la treant Yedora»: todos los responsables
    CHOICE = j["id"]
    for seg in re.split(r";|,\s*y\s+", j.get("boss") or ""):
        staff(re.sub(r"^(?:la|el)\s+(?:treant\s+)?", "", seg.strip()), f"Jefatura · {j['name']}")
    CHOICE = None
# Decanato y profesores que ya salen en «Campus de los colegios» (tabla «El decanato y algún profesor conocido»)
COL = {"lor": "Lorehold", "pri": "Prismari", "qua": "Quandrix", "sil": "Silverquill", "wit": "Witherbloom"}
mc = (DOCS_DIR / "mapas-de-colegios/mapas-de-colegios.html").read_text()
for sec in re.finditer(r'<section class="college[^"]*" id="(\w+)"(.*?)</section>', mc, re.S):
    t = re.search(r'algún profesor conocido.*?<tbody>(.*?)</tbody>', sec.group(2), re.S)
    for who, cargo in re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td>", t.group(1) if t else ""):
        cargo = html.unescape(cargo).split(";")[0].strip()
        for n in re.split(r"\s+y\s+", html.unescape(who)):
            add(n.split(",")[0], f"{cargo} · {COL.get(sec.group(1), '')}".strip(" ·"))
# Personal del campus que nombra el Mapa del Campus («Lo lleva X», «Vida Estudiantil (Zoei)»)
mp = html.unescape(re.sub(r"<[^>]+>", " ", (DOCS_DIR / "mapas/mapa-del-campus.html").read_text()))
for m in re.finditer(r"L[oa] lleva ([A-ZÁÉÍÓÚ][^.]{1,40})\.", mp):
    add(m.group(1), "Personal del campus")
# Grupo de cada persona, para filtrar en «Mis relaciones»
TEACH = ("Profesor", "Ayudante", "Patrocina", "Entrena", "Decan")
STUD = ("Presidencia", "Vicepresidencia", "Capitanía", "Cocapitanía")
def group(name, roles):
    if "Personaje jugador" in roles:
        return "pj"
    staffish = any(r.startswith(("Jefatura", "Personal")) for r in roles)
    if staffish and not any(r.startswith(("Profesor", "Ayudante", "Decan")) for r in roles):
        return "personal"
    if any(r.startswith(TEACH) for r in roles):
        return "docente"
    return "alumno"
# une «Shaile» con «Shaile Talonrook»: un nombre de una palabra que empieza un nombre más largo
for short in [n for n in people if " " not in n]:
    longs = [n for n in people if n != short and n.startswith(short + " ")]
    if len(longs) == 1:
        for r in people.pop(short):
            if r not in people[longs[0]]:
                people[longs[0]].append(r)
def order(r):  # cargos de decanato primero, «Personal del campus» al final
    return sorted(r, key=lambda x: (not x.startswith("Decan"), x == "Personal del campus"))
suggest = [{"name": n, "tag": " / ".join(order(r)[:2]) + (" …" if len(r) > 2 else ""), "g": group(n, r)}
           for n, r in sorted(people.items(), key=lambda x: x[0].lower())]

# «Mis clubes»: datos de clubes y equipos del selector de horario; el panel solo muestra los que el alumno marcó en Mi horario
# (decisión del DM, 2-dic: cada uno ve solo la información de sus clubes, y Mage Tower solo si lo eligió).
_sel = (DOCS_DIR / "cursos/selector-de-horario.html").read_text()
_sd = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', _sel, re.S).group(1))
myclubs = {"clubs": [{k: c.get(k) for k in ("id", "n", "cat", "when", "where", "spon", "sk", "desc", "pres", "vice", "ev")} for c in _sd["clubs"]],
           "teams": [{k: c.get(k) for k in ("id", "n", "col", "when", "coach", "masc", "cap", "sub", "desc", "ev")} for c in _sd["teams"]],
           "jobs": [{"id": j["id"], "n": j["n"]} for j in _sd["jobs"]],
           "who": bychoice}
tpl = (HERE / "tpl.html").read_text()
page = (tpl.replace("%%FECHA%%", FECHA)
        .replace("%%NEWS%%", news_html)
        .replace("%%RULES%%", rules_html)
        .replace("%%GUIDE%%", guide_html)
        .replace("%%EVENTS%%", ev_html)
        .replace("%%TERM%%", e(CAMP["calendar"]["term"]))
        .replace("%%KNOWN%%", json.dumps(known, ensure_ascii=False).replace("<", "\\u003c"))
        .replace("%%SUGGEST%%", json.dumps(suggest, ensure_ascii=False).replace("<", "\\u003c"))
        .replace("%%MODES%%", json.dumps(modes))
        .replace("%%MYCLUBS%%", json.dumps(myclubs, ensure_ascii=False).replace("<", "\\u003c"))
        .replace("%%DOCS%%", json.dumps(docs, ensure_ascii=False).replace("<", "\\u003c")))
OUT.write_text(page)
from collections import Counter
print(OUT, f"{len(page)/1e6:.1f} MB", "conocidos:", [k["name"] for k in known], "sugerencias:", len(suggest), dict(Counter(x["g"] for x in suggest)))
