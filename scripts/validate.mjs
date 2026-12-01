// Revisa que campaign.json siga siendo válido para la app DnDSheet.
// Uso: node scripts/validate.mjs   (en GitHub Actions corre solo en cada push)
import { existsSync, readFileSync } from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';

const fail = (msg) => {
  console.error(`✗ ${msg}`);
  process.exitCode = 1;
};
let data;
try {
  data = JSON.parse(readFileSync('campaign.json', 'utf8'));
} catch (e) {
  console.error(`✗ campaign.json no es JSON válido: ${e.message}`);
  process.exit(1);
}
const schema = JSON.parse(readFileSync('schema/campaign.schema.json', 'utf8'));
const ajv = new Ajv2020({ allErrors: true, strict: false });
if (!ajv.validate(schema, data)) for (const e of ajv.errors) fail(`${e.instancePath || '/'} ${e.message}`);

const c = data.campaign ?? {};
const cat = c.catalog ?? {};
const unique = (list, what) => {
  const seen = new Set();
  for (const x of list ?? []) {
    if (seen.has(x.id)) fail(`id repetido en ${what}: ${x.id}`);
    seen.add(x.id);
  }
};
unique(cat.courses, 'courses');
unique(cat.clubs, 'clubs');
unique(cat.teams, 'teams');
unique(cat.jobs, 'jobs');
unique((cat.jobs ?? []).flatMap((j) => j.shifts ?? []), 'shifts');
unique(c.events, 'events');
for (const x of [...(cat.courses ?? []), ...(cat.clubs ?? []), ...(cat.teams ?? [])])
  for (const b of x.blocks ?? []) if (b.end <= b.start) fail(`${x.id}: un bloque termina antes de empezar (${b.start}-${b.end})`);
// Imágenes de mapas y guía, y documentos: tienen que existir en el repo (o ser un link completo).
for (const [what, path] of [
  ...(cat.maps ?? []).map((m) => [`mapa "${m.title}"`, m.image]),
  ...(cat.guide ?? []).map((g) => [`guía "${g.title}"`, g.image]),
  ...(cat.docs ?? []).map((d) => [`documento "${d.title}"`, d.path]),
  ['panel', cat.panel]
])
  if (path && !/^https?:/.test(path) && !existsSync(path)) fail(`${what}: no existe el archivo ${path}`);
if (c.id !== 'strixhaven-4565-ano0') fail(`campaign.id cambió a "${c.id}": las apps de los jugadores no lo reconocerían`);

if (!process.exitCode)
  console.log(`✓ campaign.json válido: ${cat.courses?.length ?? 0} cursos, ${cat.clubs?.length ?? 0} clubes, ${cat.teams?.length ?? 0} equipos, ${cat.jobs?.length ?? 0} trabajos, ${c.events?.length ?? 0} eventos, ${cat.maps?.length ?? 0} mapas, ${cat.docs?.length ?? 0} documentos`);
