// The site's two copies of the film video.   node scripts/video.mjs   (needs ffmpeg; first: py film/video.py, which writes renders/video/master.mkv)
// AV1 for devices that decode it easily, H.264 for the rest. Both must stay under GitHub's 100 MB per file.
import { spawn } from 'node:child_process'
import { mkdir, stat } from 'node:fs/promises'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
const web = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), master = path.resolve(web, '../renders/video/master.mkv'), out = path.join(web, 'public/video'); await mkdir(out, { recursive: true })
const COPIES = { 'film-av1.mp4': ['-c:v', 'libsvtav1', '-preset', '7', '-crf', '38', '-svtav1-params', 'tune=0'], 'film.mp4': ['-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '14M', '-bufsize', '28M'] }
await Promise.all(Object.entries(COPIES).map(([f, codec]) => new Promise((ok, no) => {
  const p = spawn('ffmpeg', ['-v', 'error', '-y', '-i', master, '-vf', 'unsharp=3:3:0.35:3:3:0,format=yuv420p', ...codec, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', '60', '-movflags', '+faststart', '-an', path.join(out, f)], { stdio: ['ignore', 'inherit', 'inherit'] })
  os.setPriority(p.pid, os.constants.priority.PRIORITY_BELOW_NORMAL); p.on('exit', async c => { if (c) return no(new Error(f)); const mb = (await stat(path.join(out, f))).size / 1e6; console.log(f, mb.toFixed(1), 'MB', mb > 95 ? 'TOO BIG FOR GITHUB' : ''); ok() })
})))
