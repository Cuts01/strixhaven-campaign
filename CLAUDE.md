# Instrucciones para Claude: campaña Strixhaven · Año 0

Este repo guarda **un solo archivo de datos**, `campaign.json`, que lee la app de hojas de personaje DnDSheet (https://cuts01.github.io/DnDSheet/). Las apps de los jugadores bajan este archivo desde `main` cada vez que se abren con internet. Lo que cambies aquí les llega en unos minutos, así que **cada cambio tiene que dejar el archivo válido**.

El DM te va a pedir cosas como "agrega un examen de GEN 101 el astres de la semana 4", "cambia el horario del club de debate" o "sube el DC de las clases a 4". Haz el cambio en `campaign.json`, valida y sube a `main`.

## Reglas que no se rompen

1. **No cambies `campaign.id`** (`strixhaven-4565-ano0`) ni el `id` de nada que ya exista (cursos, clubes, equipos, trabajos, turnos, eventos). Los jugadores guardan esos ids en su horario; si cambian, pierden lo que eligieron. Para "renombrar" algo, cambia `name`, no el `id`.
2. **Ids nuevos únicos**: sigue el estilo de los existentes (`GEN130`, `c41`, `t5`, `j10`, `j10_0_1`, `ev-examen-gen101-s4`).
3. **No borres** cursos, clubes ni trabajos que alguien pueda tener elegidos, salvo que el DM lo pida explícitamente.
4. Los textos van en **español**. Los términos de D&D van en **inglés** (Student Die, Long Rest, spell attacks...). En `clubs[].skills` usa exactamente los nombres de skills de 5e en inglés: Acrobatics, Animal Handling, Arcana, Athletics, Deception, History, Insight, Intimidation, Investigation, Medicine, Nature, Perception, Performance, Persuasion, Religion, Sleight of Hand, Stealth, Survival (y textos como "Constitution saving throws" si no es una skill).
5. **El repo es público.** No guardes secretos de DM, giros de trama ni nada que los jugadores no deban ver.
6. Antes de subir, corre la validación (abajo). Si falla, arréglalo; no subas un archivo inválido.
7. Commits en `main` con un mensaje claro en español, por ejemplo `Agrega examen de GEN 101 (semana 4)`.

## Cómo está armado `campaign.json`

```
{ "format": "dndsheet-campaign", "version": 1, "campaign": { ... } }
```

Dentro de `campaign`:

| Campo | Qué es |
|---|---|
| `name`, `dm` | Nombre de la campaña y del DM. |
| `notes` | Resumen de reglas que ven los jugadores ("Detalles y house rules"). Texto con `\n` para saltos de línea. |
| `strixhaven` | Siempre `true`. |
| `calendar.dayNames` | Los 10 días de la semana (decena): Lunes, Martes, Arcanes, Astres, Miércoles, Jueves, Viernes, Dracones, Sábado, Domingo. |
| `calendar.start` | Fecha del día 1 de la semana 1: `{ "day": 11, "month": 9, "year": 4565 }` (11 de septiembre de 4565 AR). |
| `calendar.monthDays` | 30 (los meses tienen 30 días). |
| `calendar.term` | Texto del período, ej. "Año 0 · primer semestre, otoño de 4565 AR". |
| `calendar.week`, `calendar.day` | Día "de hoy" inicial. Cada jugador lo mueve en su app; no hace falta tocarlo. |
| `calendar.bands` | Filas de la cuadrícula "Mi decena" (en pantallas anchas): `{ "label", "hint", "start", "end" }` en minutos. Lo que pasa dentro de una franja sale en ella. Son las mismas del selector de horario (Temprano, Mañana, Comida, Tarde, Clubes, Nocturna, Noche). |
| `events` | Eventos del calendario: `{ "id", "week", "day", "title", "notes" }`. |
| `catalog` | Todo lo que se elige: reglas, cursos, clubes, equipos, trabajos y guía. |

### Días, semanas y fechas

- `day` va de **1 a 10** en el orden de `dayNames` (1 = Lunes, 3 = Arcanes, 4 = Astres, 8 = Dracones, 10 = Domingo).
- `week` empieza en **1**. La semana 1 empieza el **11 de septiembre**. Con meses de 30 días: semana 1 = 11 al 20 de septiembre, semana 2 = 21 al 30 de septiembre, semana 3 = 1 al 10 de octubre, y así (cada semana son 10 días).
- Para pasar una fecha a semana y día: cuenta los días desde el 11 de septiembre (ese es el día 0), `week = floor(n / 10) + 1`, `day = n % 10 + 1`. Ejemplo: 8 de octubre → n = 27 → semana 3, día 8 (Dracones).

### Horarios

Las horas van en **minutos desde las 0:00**: 9:00 = 540, 10:30 = 630, 14:00 = 840, 18:00 = 1080, 20:00 = 1200. Si algo termina después de medianoche, `end` puede pasar de 1440.

Cada horario es un bloque `{ "day": 1-10, "start": minutos, "end": minutos }`, y `end` tiene que ser mayor que `start`.

### `catalog.rules`

| Campo | Qué controla |
|---|---|
| `minElectives`, `maxElectives` | Optativas mínimas y máximas (ahora 1 y 3). |
| `maxLevel2` | Máximo de optativas de Nivel 2.º año (ahora 3 = sin límite real). |
| `maxClubs`, `maxJobs` | Clubes y trabajos máximos (3 y 1). |
| `teamCountsAsClub` | Si el equipo de Mage Tower ocupa un lugar de club. |
| `jobUsesClubSlot` | Si el trabajo ocupa un lugar de club. |
| `scholarshipReplacesJob` | Si la beca impide tener trabajo. |
| `teamGivesDie`, `teamPerk` | Si Mage Tower da Student Die y qué da en su lugar. |
| `teamScholarship`, `otherScholarship` | Textos de las becas. |
| `classDC`, `collegeDC`, `level2DC`, `checkDice` | Pruebas menores: DC de Estudios Generales, de las optativas de colegio y de Nivel 2.º año, y dados. **Ahora en `0` y `""`: las reglas de evaluación están ocultas (ver abajo).** |
| `prepPoints`, `ppStep`, `ppMax` | Puntos de Preparación: si están activos (`true`), cada éxito da PP y cada `ppStep` PP suman +1 al final, hasta `ppMax`. **Ahora `false` / `0`: ocultos.** |
| `finalDC`, `collegeFinalDC`, `level2FinalDC` | DC de los exámenes finales. **Ahora en `0`: ocultas.** |
| `studyDice` | Dados de estudio del sistema anterior. Vacío (`[]`) porque ahora se usan PP. |
| `pay` | Texto del pago de los trabajos. |

### `catalog.courses[]`

`{ "id", "code", "name", "college", "required", "level2", "desc", "room", "prof", "blocks": [ ... ] }`

- `required: true` = obligatoria (sale sola en el horario de todos). Las optativas van con `false`.
- `level2: true` = optativa de Nivel 2.º año (usa `level2DC`).
- `college`: Estudios Generales, Lorehold, Prismari, Quandrix, Silverquill o Witherbloom.

### `catalog.clubs[]`

`{ "id", "name", "category", "when", "where", "sponsor", "skills": [ ... ], "desc", "president", "vice", "yearEvent", "blocks": [ ... ], "events": [ { "day", "text" } ] }`

- `when` es el texto que leen los jugadores; `blocks` es lo que se dibuja en el calendario. Si cambias uno, cambia el otro.
- `events` son cosas sin hora fija que se repiten cada semana (partidos del sábado, funciones del domingo).

### `catalog.teams[]` (Mage Tower)

`{ "id", "name", "college", "when", "coach", "mascot", "captain", "vice", "desc", "blocks", "events" }`

### `catalog.jobs[]`

`{ "id", "name", "desc", "positions": [ ... ], "boss", "when", "shifts": [ { "id", "label", "day", "start", "end" } ] }`

- Cada turno es por día. Un turno sin hora fija lleva `"start": null, "end": null` (sale como "hora a convenir").

### `catalog.guide[]`

`{ "title", "text", "image" }`: secciones de la guía. `text` con `\n` para separar párrafos. `image` es opcional, una ruta dentro del repo como `images/mapa-campus.png` (sube la imagen a `images/`).

### `catalog.maps[]`

`{ "title", "image", "text", "places": [ { "key", "name", "desc" } ] }`: mapas que se ven en la pestaña Info de la app, uno a la vez, con zoom y la lista de lugares al lado.

- `image`: ruta dentro del repo. Usa imágenes que **ya tengan los números o letras dibujados** (la app no dibuja marcadores): `documentos/mapas/Mapa_General.jpg`, `documentos/mapas/Mapa_Campus_Central.jpg` e `images/mapas/<colegio>.jpg`.
- `places`: un lugar por número o letra del mapa (`key` es "1", "A" o "·" para los que no tienen número).
- Si cambian los mapas de `documentos/mapas-de-colegios/` o `documentos/mapas/`, vuelve a sacar las imágenes con números y las listas con `scripts/mapas/render_maps.py` (instrucciones dentro del script) y actualiza `maps`.

### `catalog.news[]`

`{ "date", "text" }`: **avisos del Strixhaven Star**, el periódico de los alumnos. Salen en Campaña > Inicio (tarjeta «Novedades») y en el recuadro del Strixhaven Star del Panel del Alumno (`scripts/panel/gen.py` las lee de aquí). Decisión del DM (2-dic): son **noticias del mundo**, no un registro de cambios: el almuerzo del comedor, los próximos partidos o eventos de los equipos, fiestas grandes, feriados... Van en orden de fecha, la más próxima primero; `date` es la fecha del mundo ("Sábado 19 sep.", "Cada día") y `text` empieza por un titular y dos puntos ("Mage Tower, jornada 1: ..."). **No pongas aquí qué se cambió en la app ni en los documentos.** Nada solo-DM, nada de ganchos de aventura y ningún nombre de líder oculto. Si cambian las fechas o los eventos, actualiza también el número completo en `documentos/strixhaven-star/strixhaven-star.html`.

### `catalog.docs[]`

`{ "title", "desc", "path", "group" }`: documentos para alumnos que **la app muestra dentro, con su propio estilo**, como tarjetas desplegables. `path` es la ruta del `.html` en el repo. `group` es la pestaña de Campaña donde sale: `inicio`, `horario`, `calendario`, `clubes`, `gente` (Relaciones) o `mapas`.

La app lee el HTML y se queda con el contenido: títulos, párrafos, listas, tablas, listas de definición (`dl`), tarjetas (`article`) e imágenes (`img` con ruta relativa al documento). Descarta estilos, scripts, `svg`, formularios, la cabecera con el `h1` y el pie. Para que un documento se vea bien en la app:

- Escribe el contenido en HTML normal, no lo generes con JavaScript.
- Lo que solo sirve en papel o en la página suelta (hojas para rellenar, firmas, avisos de "desliza el mapa") va con la clase `no-print`, `print-only`, `hint` o dentro de `<section class="form">`, y la app lo quita. Los registros interactivos van con clases que empiecen por `trk-`.
- Cada documento nuevo de `documentos/` que deban ver los jugadores va también aquí. Si quitas o mueves uno, actualiza su `path`.
- No van aquí el selector de horario ni el planificador (la app tiene los suyos), ni el Mapa del Campus ni «Campus de los colegios» (sus mapas, lugares y textos ya están en `maps`; decisión del DM, 2-dic: en la app la información de cada colegio sale solo en el mapa de ese colegio, con cómo se llega, caras conocidas y clases del Año 0 en su `text`).

### Panel del Alumno

La app ya no muestra `documentos/panel-del-alumno/panel-del-alumno.html`: tiene sus mismas pestañas (Inicio, Horario, Calendario, Clubes, Relaciones, Mapas) con los datos de este archivo y los documentos de `docs`. El panel sigue sirviendo para abrirlo suelto en el navegador; regenéralo como dice la sección de `documentos/`.

### `catalog.leaders` (líderes ocultos)

```
"leaders": { "revealed": [], "clubs": { "c0": { "president": "<base64>", "vice": "<base64>" } }, "teams": { "t0": { "captain": "<base64>", "vice": "<base64>" } } }
```

- Nombres de presidencia y vicepresidencia de cada club y de capitanía y cocapitanía de cada equipo de Mage Tower, en **base64 de UTF-8** (`python3 -c "import base64;print(base64.b64encode('Nombre'.encode()).decode())"`). No es un secreto de verdad: solo evita que se lean de un vistazo en el JSON público.
- Cada alumno ve los de los clubes y el equipo que eligió. Para que el DM los haga visibles a todos, añade a `revealed`: `"*"` (todos), `"c3"` (los dos de ese club), `"c3.president"`, `"c3.vice"`, `"t1.captain"` o `"t1.vice"`.
- Las claves son los `id` de `clubs` y `teams`. Si cambia un líder, cambia el base64 aquí **y** en el selector de horario (se genera desde la carpeta del DM; `revealed` también va en su `revelados.json`), y regenera el panel.
- La app necesita la versión de DnDSheet que lee `leaders` (`withLeaders` y `knownFromChoices` en `src/lib/rules/schedule.ts`); las versiones anteriores lo ignoran y no muestran ningún líder.

### `catalog.dayTypes`

10 textos, uno por día: "Clases", "Sin clase" o "Libre".

### Reglas de evaluación ocultas

Decisión del DM (7-dic): **las reglas de evaluación (dados, DC, Puntos de Preparación, cómo se califica el final) no se publican** hasta que el DM las revele, cuando lleguen las evaluaciones. Mientras tanto, en este repo solo van las **fechas** de evaluación (`documentos/evaluacion/`, `documentos/tareas/`, eventos). No pongas reglas, dados ni DC en `notes`, `guide`, `events`, `rules` ni en `documentos/`. La versión completa la guarda el DM fuera del repo.

## Qué NO va en este archivo

Lo personal de cada jugador vive en su app: su horario elegido, college, relaciones, notas, Student Dice usados, dinero, el día actual. No lo agregues aquí.

## Validar antes de subir

```
npm install
npm run validate
```

Tiene que terminar con `✓ campaign.json válido`. También revisa que existan las imágenes de `maps` y `guide` y los archivos de `docs`. GitHub corre la misma revisión en cada push (pestaña **Actions**).

## Ejemplos

Agregar un examen el astres de la semana 4:

```json
{ "id": "ev-examen-gen101-s4", "week": 4, "day": 4, "title": "Examen de GEN 101 (Fisiologías Mágicas), 9:00", "notes": "" }
```

Agregar una optativa nueva de Quandrix, martes y jueves de 11:00 a 12:30:

```json
{ "id": "QUA135", "code": "QUA 135", "name": "...", "college": "Quandrix", "required": false, "level2": false,
  "desc": "...", "room": "...", "prof": "...", "blocks": [ { "day": 2, "start": 660, "end": 750 }, { "day": 6, "start": 660, "end": 750 } ] }
```

## Carpeta `documentos/`

Guarda las versiones **para alumnos** de los documentos de la campaña (HTML y PDF), una carpeta por documento, listadas en el `README.md`. No son leídas por la app. Reglas:

- Solo material que los jugadores puedan ver: nada de notas del DM, motivaciones, secretos, ganchos de trama ni fichas de personajes.
- **Nada de PNJ** (directorios de alumnos o profesores, galería, descripciones, dónde se les ve, rumores). La única excepción es `documentos/npcs-conocidos/`, que el DM va llenando poco a poco: añade a alguien solo cuando el DM lo pida, con lo que el DM indique que se revela.
- Los nombres que ya salen en `campaign.json` (profesores de cada curso, patrocinadores de clubes, entrenadores) se pueden quedar. Decisión del DM (1-dic): la presidencia y vicepresidencia de los clubes y la capitanía y cocapitanía de Mage Tower **solo se ven en lo que el alumno elige**; el resto queda oculto hasta que el DM los presente o diga que sean visibles. Por eso `president`, `vice` y `captain` de cada club o equipo van **vacíos** y los nombres viven en `catalog.leaders`, en base64 (ver abajo): la app, el selector de horario (`documentos/cursos/selector-de-horario.html`) y el Panel solo los muestran en lo que el alumno eligió, más los que el DM revela en `catalog.leaders.revealed`. Decisión del DM (7-dic): quien lleva los clubes, el equipo y el trabajo que elige cada alumno (presidencia, vicepresidencia, capitanía, patrocinio, entrenador y jefatura) le sale como conocido en Relaciones. Decisión del DM (2-dic): cada jugador ve **solo la información de sus clubes** (y de Mage Tower solo si lo eligió): no hay hoja con todos los clubes en `documentos/` ni en `catalog.docs`; el Panel tiene «Mis clubes», que lee lo marcado en Mi horario.
- Al añadir o quitar un documento, actualiza la tabla del `README.md`.
- No subas PDF de libros oficiales (copyright).
- `documentos/panel-del-alumno/panel-del-alumno.html` junta todos los documentos en una página con pestañas. Si cambias cualquier documento, `campaign.json` (notas, guía o eventos) o `npcs-conocidos/`, regenéralo con `python3 scripts/panel/gen.py documentos campaign.json documentos/panel-del-alumno/panel-del-alumno.html`. Para añadir un documento al panel, añádelo a `FRAMES` en `scripts/panel/gen.py` y su botón en `scripts/panel/tpl.html`. Todo debe verse dentro del panel: nada de enlaces que abran pestañas nuevas.
