# Strixhaven · Año 0

Datos y documentos de la campaña para los jugadores. Todo lo que hay aquí es **público**: no pongas secretos de DM.

## La app (DnDSheet)

`campaign.json` lleva los datos de la campaña para la app [DnDSheet](https://cuts01.github.io/DnDSheet/): calendario, cursos, clubes, equipos de Mage Tower, trabajos, reglas y guía.

**Para entrar:** abre este link (en el teléfono o en la laptop):

https://cuts01.github.io/DnDSheet/?campaign=https://github.com/Cuts01/strixhaven-campaign

La app agrega la campaña, la conecta a tu PJ y abre la pestaña **Campaña**, con las mismas secciones que el Panel del Alumno (Inicio, Horario, Calendario, Clubes, Relaciones y Mapas) más Ajustes. Si todavía no tienes PJ, créalo y queda conectado. Cada vez que abres la app con internet, revisa este repo y se actualiza sola. Tu horario, tus eventos y tu día actual no se tocan.

También puedes importar `campaign.json` en **Campaña > Ajustes > Importar campaña**.

## Documentos para alumnos

En la carpeta [`documentos/`](documentos/). Los `.html` se abren en el navegador (descárgalos y ábrelos) y los `.pdf` sirven para imprimir.

| Carpeta | Qué es |
|---|---|
| [`panel-del-alumno/`](documentos/panel-del-alumno/) | **Empieza aquí.** Todo lo de esta carpeta en una sola página con pestañas (Inicio, Horario y evaluación, Calendario, Clubes y becas, Relaciones, Mapas y campus de los colegios), más un registro de tus relaciones que se guarda en tu navegador. |
| [`strixhaven-star/`](documentos/strixhaven-star/) | The Strixhaven Star, el periódico de los alumnos: comedor, partidos, fiestas y feriados. Sus avisos salen también en Inicio. |
| [`calendario-decenal/`](documentos/calendario-decenal/) | La decena de 10 días, el calendario del curso 4565–4566 y qué días hay clase, cuáles no y cuáles son libres. |
| [`calendario-de-orrithia/`](documentos/calendario-de-orrithia/) | Fiestas, ferias y eventos conocidos de Orrithia a lo largo del año. |
| [`cursos/`](documentos/cursos/) | Catálogo de cursos, hoja de inscripción del Año 0 y el selector de horario interactivo. |
| [`evaluacion/`](documentos/evaluacion/) | Cómo se te evalúa: pruebas menores con 2d6, Puntos de Preparación y examen final con d20, más una hoja de seguimiento que se guarda en tu navegador. |
| [`seguimiento/`](documentos/seguimiento/) | Hoja de seguimiento: apunta cada prueba menor y cuenta tus Puntos de Preparación, el bonus del final y tus Student Dice (se guarda en tu navegador; también se imprime). |
| [`temario/`](documentos/temario/) | Temario del Año 0: el tema de cada curso, decena a decena (HTML y PDF). |
| [`tareas/`](documentos/tareas/) | Tareas de cada decena: qué se entrega o se hace en cada curso cada decena y qué día (sin temas). |
| [`planificador/`](documentos/planificador/) | Planificador decenal para apuntar clases, clubes, trabajo y estudio (A4 apaisado). |
| [`lideres-de-clubes/`](documentos/lideres-de-clubes/) | Qué hace cada club y equipo de Mage Tower (sin nombres de líderes). |
| [`becas/`](documentos/becas/) | Becas deportivas: quién las da, cuánto y qué piden. |
| [`mapas/`](documentos/mapas/) | Mapa del campus central y mapa general de Strixhaven, con los lugares numerados. |
| [`mapas-de-colegios/`](documentos/mapas-de-colegios/) | Los campus de los cinco colegios con los lugares numerados, qué hay en cada uno, dónde se da cada clase del Año 0 y el decanato. |
| [`npcs-conocidos/`](documentos/npcs-conocidos/) | La gente que vas conociendo. El DM lo va llenando poco a poco. |

## Para el DM

Edita `campaign.json` (a mano o pidiéndoselo a Claude; las instrucciones para Claude están en `CLAUDE.md`). Cada cambio que subas a `main` les llega a los jugadores en unos minutos.

Al subir un cambio, GitHub revisa que el archivo siga siendo válido (pestaña **Actions**). Si sale en rojo, la app de los jugadores ignora esa versión hasta que se arregle.

Los documentos de `documentos/` son copias de las versiones para alumnos. Los originales y sus generadores se quedan fuera del repo porque llevan notas del DM. El panel sí se genera aquí: `python3 scripts/panel/gen.py documentos campaign.json documentos/panel-del-alumno/panel-del-alumno.html`.
