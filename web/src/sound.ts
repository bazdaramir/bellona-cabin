import { C } from './fa'
import { h } from './state'
/** Off until asked for. Four looping CC0 recordings, mixed by where the film is. Nothing is downloaded before the first click. */
const ramp = (a: number, b: number, x: number) => Math.min(1, Math.max(0, (x - a) / (b - a)))
const MIX: Record<string, (p: number, out: boolean) => number> = {
  birds: (p, o) => (o ? 0 : 0.8 * (1 - ramp(0.5, 0.66, p))),
  wind: (p, o) => (o ? 0 : 0.5 * (1 - 0.6 * ramp(0.62, 0.72, p)) * (1 - 0.9 * ramp(0.86, 0.92, p))),
  crickets: (p, o) => (o ? 0 : 0.6 * ramp(0.62, 0.74, p) * (1 - 0.7 * ramp(0.86, 0.93, p))),
  fire: (p, o) => (o ? 0.25 : 0.95 * ramp(0.84, 0.95, p))
}
export function sound(progress: () => number, past: () => boolean) {
  const b = h<HTMLButtonElement>(`<button type="button" class="snd" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 10v4M9 7v10M13 9v6M17 5v14M21 10v4"/></svg><span>${C.sound.off}</span></button>`)
  let ctx: AudioContext | null = null, on = false; const gains: Record<string, GainNode> = {}
  const mix = () => { if (!ctx || !on) return; const p = progress(), o = past(); for (const k in gains) gains[k].gain.setTargetAtTime(MIX[k](p, o), ctx.currentTime, 0.5) }
  const begin = async () => {
    ctx = new AudioContext(); const c = ctx
    await Promise.all(Object.keys(MIX).map(async k => { try { const a = await c.decodeAudioData(await (await fetch(`${import.meta.env.BASE_URL}sound/${k}.m4a`)).arrayBuffer()), s = c.createBufferSource(), g = c.createGain(); s.buffer = a; s.loop = true; g.gain.value = 0; s.connect(g).connect(c.destination); s.start(); gains[k] = g } catch { /* that layer stays silent */ } }))
  }
  b.addEventListener('click', async () => {
    on = !on; b.setAttribute('aria-pressed', String(on)); b.querySelector('span')!.textContent = on ? C.sound.on : C.sound.off
    if (on) { if (!ctx) await begin(); else await ctx.resume(); mix() } else if (ctx) { for (const k in gains) gains[k].gain.setTargetAtTime(0, ctx.currentTime, 0.15); setTimeout(() => { if (!on) ctx?.suspend() }, 700) }
  })
  document.addEventListener('visibilitychange', () => { if (ctx && on) document.hidden ? ctx.suspend() : ctx.resume() }); setInterval(() => { mix(); b.classList.toggle('gone', past() && !on) }, 250); return b
}
