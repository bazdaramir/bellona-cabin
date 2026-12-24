// Turn rendered PNGs into what the site serves.   node scripts/frames.mjs [film|cabins|all] [--force] [--preview = leave out final frames]
// Frame files are named after their moment (film/plan.py: 12 ticks per base interval), so frames may be closer together where the camera turns fast.
// Final frames win; missing ones fall back to the preview render so the site always runs.
import sharp from 'sharp'
import { readdir, mkdir, stat, writeFile, rm } from 'node:fs/promises'
import { existsSync } from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
const web = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), renders = path.resolve(web, '../renders'), pub = path.join(web, 'public')
const what = process.argv[2] ?? 'all', force = process.argv.includes('--force'); sharp.concurrency(2)
const LAST = { desktop: 239 * 12, mobile: 149 * 12 }
const SETS = { desktop: { w: 1920, h: 1080, avif: 68, webp: 82, full: true } /* user: trees fully clear, size is no concern */, mobile: { w: 900, h: 1600, avif: 50, webp: 72 } }
const fresh = async (src, dst) => !force && existsSync(dst) && (await stat(dst)).mtimeMs > (await stat(src)).mtimeMs
const pool = async (jobs, n = 4) => { let i = 0; await Promise.all(Array.from({ length: n }, async () => { while (i < jobs.length) await jobs[i++]() })) }
const save = async (src, dst, q, resize) => {
  for (const f of ['avif', 'webp']) { const out = `${dst}.${f}`; if (await fresh(src, out)) continue; let im = sharp(src).removeAlpha(); if (q.full) im = im.sharpen({ sigma: .6, m1: .5, m2: 1.2 }); if (resize) im = im.resize({ ...resize, fit: 'cover', kernel: 'lanczos3' }); await (f === 'avif' ? im.avif({ quality: q.avif, effort: q.full ? 4 : 5, chromaSubsampling: q.full ? '4:4:4' : '4:2:0' }) : im.webp({ quality: q.webp, effort: 4, smartSubsample: true })).toFile(out) }
}
const pngs = async d => (existsSync(d) ? (await readdir(d)).filter(f => /^\d{4}\.png$/.test(f)).sort() : [])
if (what !== 'cabins') {
  const meta = {}
  for (const [k, s] of Object.entries(SETS)) {
    const fin = path.join(renders, 'final', k), prev = path.join(renders, 'preview', k), a = process.argv.includes('--preview') ? [] : await pngs(fin), b = await pngs(prev), names = [...new Set([...a, ...b])].sort(), dst = path.join(pub, 'film', k); await mkdir(dst, { recursive: true })
    for (const f of await readdir(dst)) if (!names.includes(f.slice(0, 4) + '.png')) await rm(path.join(dst, f))
    await pool(names.map(f => () => save(path.join(a.includes(f) ? fin : prev, f), path.join(dst, f.slice(0, 4)), s))); meta[k] = { w: s.w, h: s.h, last: LAST[k], ticks: names.map(f => +f.slice(0, 4)) }
    for (const e of ['avif', 'webp']) { let t = 0; for (const f of names) t += (await stat(path.join(dst, f.slice(0, 4) + '.' + e))).size; console.log(`${k} ${e}: ${names.length} frames (${a.length} final), ${(t / 1e6).toFixed(1)} MB, ${(t / 1e3 / Math.max(1, names.length)).toFixed(0)} KB each`) }
  }
  await writeFile(path.join(web, 'src/film.json'), JSON.stringify(meta) + '\n')
}
if (what !== 'film') {
  const src = path.join(renders, 'cabins'), dst = path.join(pub, 'cabins'); await mkdir(dst, { recursive: true }); let t = 0
  for (const f of existsSync(src) ? (await readdir(src)).filter(f => f.endsWith('.png')) : []) { const n = f.slice(0, -4), p = path.join(src, f); await save(p, path.join(dst, n), { avif: 68, webp: 82, full: true }); await save(p, path.join(dst, n + '-m'), { avif: 64, webp: 80, full: true }, n === 'night' ? { width: 900, height: 1400 } : { width: 900, height: 1100 }); t++ }
  const share = path.join(src, 'night.png'); if (existsSync(share)) await sharp(share).resize(1200, 630, { fit: 'cover' }).jpeg({ quality: 84, mozjpeg: true }).toFile(path.join(pub, 'share.jpg')); console.log('cabin stills:', t)
}
