// node web/test/jalali.mjs : checks our calendar against the platform's Persian calendar
import fs from 'fs'; import { stripTypeScriptTypes } from 'module'
const src = stripTypeScriptTypes(fs.readFileSync(new URL('../src/fa.ts', import.meta.url), 'utf8')).replace(/import data.*/, 'const data = {}')
const m = await import('data:text/javascript,' + encodeURIComponent(src)); let bad = 0
const f = new Intl.DateTimeFormat('en-u-ca-persian-nu-latn', { year: 'numeric', month: 'numeric', day: 'numeric', timeZone: 'UTC' })
for (let i = 0; i < 9000; i++) { const jd = 2459000 + i, dt = new Date((jd - 2440588) * 864e5), p = Object.fromEntries(f.formatToParts(dt).map(x => [x.type, x.value])), j = m.d2j(jd)
  if (+p.month !== j.m || +p.day !== j.d || +p.year !== j.y || m.j2d(j.y, j.m, j.d) !== jd || m.weekday(jd) !== (dt.getUTCDay() + 1) % 7) bad++ }
console.log('mismatches in 9000 days:', bad, '| today:', m.longLabel(m.today())); process.exit(bad ? 1 : 0)
