import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { C, fa } from './fa'
import { h } from './state'
import { clip } from './player'
import points from './points.json'
import sets from './film.json'

type Kind = 'desktop' | 'mobile'
const TINY = 'data:image/avif;base64,AAAAIGZ0eXBhdmlmAAAAAGF2aWZtaWYxbWlhZk1BMUIAAADybWV0YQAAAAAAAAAoaGRscgAAAAAAAAAAcGljdAAAAAAAAAAAAAAAAGxpYmF2aWYAAAAADnBpdG0AAAAAAAEAAAAeaWxvYwAAAABEAAABAAEAAAABAAABGgAAAB0AAAAoaWluZgAAAAAAAQAAABppbmZlAgAAAAABAABhdjAxQ29sb3IAAAAAamlwcnAAAABLaXBjbwAAABRpc3BlAAAAAAAAAAIAAAACAAAAEHBpeGkAAAAAAwgICAAAAAxhdjFDgQ0MAAAAABNjb2xybmNseAACAAIAAYAAAAAXaXBtYQAAAAAAAAABAAEEAQKDBAAAACVtZGF0EgAKCBgANogQEAwgMg8f8D///8WfhwB8+ErK42A='
const avif = () => new Promise<boolean>(r => { const i = new Image(); i.onload = () => r(i.width > 0); i.onerror = () => r(false); i.src = TINY })
export const kindNow = (): Kind => (innerWidth / innerHeight < 0.8 ? 'mobile' : 'desktop')
export const saver = () => { const c = (navigator as any).connection; return !!c?.saveData || /(^|-)2g/.test(c?.effectiveType ?? '') }
export const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches
let extP: Promise<string> | null = null
export const ext = () => (extP ??= avif().then(a => (a ? 'avif' : 'webp')))
export const frameURL = (k: Kind, i: number, e: string) => `${import.meta.env.BASE_URL}film/${k}/${String(sets[k].ticks[i]).padStart(4, '0')}.${e}`
/** Frames are not evenly spaced in time: more of them where the camera turns fast. timeOf: frame -> 0..1, frameAt: 0..1 -> fractional frame. */
const timeOf = (k: Kind, i: number) => sets[k].ticks[i] / sets[k].last
export const frameAt = (k: Kind, p: number) => { const T = sets[k].ticks, x = p * sets[k].last; let a = 0, b = T.length - 1; if (x >= T[b]) return b; while (b - a > 1) { const m = (a + b) >> 1; if (T[m] <= x) a = m; else b = m } return a + (x - T[a]) / (T[b] - T[a]) }

/** Keeps every downloaded frame compressed, and only a small window around the playhead decoded. */
class Reel {
  n: number; w: number; hgt: number; blobs: (Blob | null)[]; bmp = new Map<number, ImageBitmap>(); lite = new Map<number, ImageBitmap>(); busy = new Set<number>(); want = 0; dir = 1; dead = false; hold = false; loaded = 0; onframe = () => {}
  constructor(public kind: Kind, public e: string) { const s = sets[kind]; this.n = s.ticks.length; this.w = s.w; this.hgt = s.h; this.blobs = Array(this.n).fill(null) }
  order() {
    const n = this.n, seen = new Set<number>(), o: number[] = [], add = (i: number) => { if (i < n && !seen.has(i)) { seen.add(i); o.push(i) } }
    add(0); for (let i = 0; i < n; i += 8) add(i); add(n - 1); for (let i = 0; i < n; i += 4) add(i)
    for (let i = 0; i < n; i += saver() ? 2 : 1) add(i); return o
  }
  async load() {
    const q = this.order(), first = q.shift()!; await this.get(first); await this.decode(first)
    const worker = async () => {
      while (q.length && !this.dead) {
        if (this.hold) { await new Promise(r => setTimeout(r, 250)); continue }   // the video is playing: leave it the whole connection
        // inside each pass, prefer what the visitor is about to see
        const pass = q.slice(0, 24); let b = 0; if (this.loaded > this.n / 4) pass.forEach((f, k) => { if (Math.abs(f - this.want) < Math.abs(pass[b] - this.want)) b = k })
        const i = q.splice(b, 1)[0]; if (!this.blobs[i]) await this.get(i); if (i % 8 === 0) await this.small(i); this.pump()
      }
    }
    await Promise.all(Array.from({ length: 6 }, worker))
  }
  async get(i: number) { for (let t = 0; t < 3; t++) try { const r = await fetch(frameURL(this.kind, i, this.e)); if (!r.ok) throw r.status; const b = await r.blob(); if (this.dead) return; if (!this.blobs[i]) this.loaded++; this.blobs[i] = b; return } catch { await new Promise(r => setTimeout(r, 400 * (t + 1))) } }
  /** the frames around i first, ahead of the queue */
  near(i: number) { this.want = i; for (const d of [0, 1, -1, 2]) if (i + d >= 0 && i + d < this.n && !this.blobs[i + d]) this.get(i + d).then(() => this.pump()); this.pump() }
  async small(i: number) { const b = this.blobs[i]; if (b && !this.dead) this.lite.set(i, await createImageBitmap(b, { resizeWidth: Math.round(this.w / 4), resizeQuality: 'medium' })) }
  async decode(i: number) {
    const b = this.blobs[i]; if (!b || this.bmp.has(i) || this.busy.has(i)) return
    this.busy.add(i); try { const m = await createImageBitmap(b); if (this.dead) m.close(); else { this.bmp.set(i, m); this.onframe() } } catch { /* keep nearest */ } finally { this.busy.delete(i) }
  }
  pump() {
    const [a, b] = this.kind === 'mobile' ? [3, 6] : [4, 9], lo = this.want - (this.dir > 0 ? a : b), hi = this.want + (this.dir > 0 ? b : a)
    for (const [k, m] of this.bmp) if (k < lo - 2 || k > hi + 2) if (this.bmp.size > 1) { m.close(); this.bmp.delete(k) }
    if (this.busy.size > 3) return
    const c: number[] = []; for (let i = Math.max(0, lo); i <= Math.min(this.n - 1, hi); i++) if (this.blobs[i] && !this.bmp.has(i) && !this.busy.has(i)) c.push(i)
    c.sort((x, y) => Math.abs(x - this.want) - Math.abs(y - this.want)).slice(0, 4 - this.busy.size).forEach(i => this.decode(i).then(() => this.pump()))
  }
  pick(i: number): [number, ImageBitmap] | null {
    let r: [number, ImageBitmap] | null = null, d = 1e9
    for (const [k, m] of this.bmp) if (Math.abs(k - i) < d) { d = Math.abs(k - i); r = [k, m] }
    if (d > 5) for (const [k, m] of this.lite) if (Math.abs(k - i) < d - 3) { d = Math.abs(k - i); r = [k, m] }
    return r
  }
  destroy() { this.dead = true; for (const m of [...this.bmp.values(), ...this.lite.values()]) m.close(); this.bmp.clear(); this.lite.clear(); this.blobs = [] }
}

const scenes = C.film.scenes
/** A headline broken into lines that step sideways, like stairs. */
export const steps = (l: string[]) => l.map(x => `<span class="ln">${x}</span>`).join(' ')
export function film(jump: () => void, scroll: (y: number) => void) {
  const op = scenes[0], el = h(`
<section class="film" id="film" aria-label="${C.film.label}">
  <div class="stage">
    <canvas role="img" aria-label="${C.film.label}"></canvas><div class="stills" aria-hidden="true"></div><video class="vid" playsinline muted preload="none" aria-hidden="true" tabindex="-1"></video>
    <svg class="lines" aria-hidden="true"></svg>
    <div class="words">
      <div class="w open" data-i="0"><h1>${steps(op.lines!)}</h1><p class="sub">${op.sub}</p><div class="acts"><button class="btn" type="button" data-book>${op.button}</button><button class="btn ghost" type="button" data-play></button></div></div>
      ${scenes.slice(1).map((s, k) => `<div class="w ${s.id}" data-i="${k + 1}"><p class="say">${s.lines ? steps(s.lines) : s.text}</p></div>`).join('')}
      ${scenes[2].points!.map(p => `<span class="tag" data-k="${p.key}">${p.label}</span>`).join('')}
    </div>
    <button class="auto" type="button" data-play></button>
    <span class="cue" aria-hidden="true"></span>
  </div>
</section>`)
  const cv = el.querySelector('canvas')!, cx = cv.getContext('2d', { alpha: false })!, stage = el.querySelector<HTMLElement>('.stage')!, svg = el.querySelector('svg')!, words = [...el.querySelectorAll<HTMLElement>('.w')], tags = [...el.querySelectorAll<HTMLElement>('.tag')], cue = el.querySelector<HTMLElement>('.cue')!
  const lines = tags.map(() => { const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'); g.innerHTML = '<path fill="none"/><circle r="3"/>'; svg.append(g); return g })
  let reel: Reel | null = null, kind = kindNow(), target = 0, pos = 0, W = 0, H = 0, dirty = true, drawn = -1, shown = -1, speed = 0, mixed = '', last = performance.now(), visible = true, floor = 84, held = false
  /* ---- the flight by itself: the page moves on through the film, the visitor only watches ---- */
  const v = el.querySelector<HTMLVideoElement>('video')!, video = clip(v, sets.desktop.last), plays = [...el.querySelectorAll<HTMLButtonElement>('[data-play]')], CALM = 40 // seconds, where there is no video and the frames themselves move on
  let auto: '' | 'wait' | 'video' | 'frames' = '', run = 0, own = 0, frozen = 0
  const label = () => { const k = auto === 'wait' ? 'wait' : auto ? 'stop' : 'open'; plays.forEach(b => { b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${auto ? 'M7 5.5h3.4v13H7zM13.6 5.5H17v13h-3.4z' : 'M8 5.5v13l10.5-6.5z'}"/></svg><span>${C.film.player[k]}</span>` }); el.dataset.auto = auto }
  const follow = () => { scroll(el.offsetTop + pos * (el.offsetHeight - innerHeight)); own = scrollY }
  const stop = () => {
    if (!auto) return; const was = auto; auto = ''; run++; v.pause(); held = false; if (reel) reel.hold = false; label(); if (was === 'wait') return
    target = pos
    if (was === 'video') {   // hand the very same picture to the canvas, and keep it until the sharp frame is ready
      const s = sets[kind], k = Math.max(cv.width / s.w, cv.height / s.h); if (reel) { cx.imageSmoothingQuality = 'high'; cx.drawImage(v, (cv.width - s.w * k) / 2, (cv.height - s.h * k) / 2, s.w * k, s.h * k); frozen = performance.now() + 6000; reel.near(Math.round(frameAt(kind, pos))) }
      v.classList.remove('on')
    }
  }
  const fly = async () => {
    if (auto) return stop()
    const me = ++run; auto = 'wait'; if (pos > .985) { pos = target = 0; follow() } else target = pos; own = scrollY; label()
    if (kind === 'desktop') { held = true; if (reel) reel.hold = true; const ok = await video.run(pos, () => me === run); if (me !== run) { if (!auto) v.pause(); return } if (ok) { auto = 'video'; v.classList.add('on') } else { held = false; if (reel) reel.hold = false; auto = 'frames' } } else auto = 'frames'
    label()
  }
  const progress = { get value() { return pos } }, listeners = new Set<(p: number) => void>()
  const size = () => { const d = Math.min(devicePixelRatio || 1, 2), r = stage.getBoundingClientRect(); W = r.width; H = r.height; const s = sets[kind], cap = Math.max(1, Math.min(d, Math.max(s.w / W, s.h / H) * 2)); cv.width = Math.round(W * cap); cv.height = Math.round(H * cap); svg.setAttribute('viewBox', `0 0 ${W} ${H}`); dirty = true }
  /** frame coordinates (0..1) to stage pixels under cover fitting */
  const map = (x: number, y: number): [number, number] => { const s = sets[kind], k = Math.max(W / s.w, H / s.h); return [(W - s.w * k) / 2 + x * s.w * k, (H - s.h * k) / 2 + y * s.h * k] }
  const lerpP = (a: number[][], f: number) => { const i = Math.min(Math.floor(f), a.length - 1), j = Math.min(i + 1, a.length - 1), t = f - i; return a[i].map((v, k) => v + (a[j][k] - v) * t) }
  const fade = (p: number, a: number, b: number, first: boolean, end: boolean) => { const e = 0.018; return (first ? 1 : gsap.utils.clamp(0, 1, (p - a) / e)) * (end ? 1 : gsap.utils.clamp(0, 1, (b - p) / e)) }
  function place() {
    // each sentence goes where the cabin leaves room for its whole scene: beside it in steps, else above it, in steps or on one line
    const D = points[kind], pad = Math.max(20, Math.min(84, W * .05)), head = 76
    words.forEach((w, i) => {
      if (i === 0 || i === words.length - 1) return
      const s = scenes[i], a = Math.floor(s.from * (D.frames - 1)), b = Math.ceil(s.to * (D.frames - 1)), t = w.firstElementChild as HTMLElement; let l = 1e9, top = 1e9, r = -1e9
      for (let f = a; f <= b; f++) { const [x0, y0] = map(D.box[f][0], D.box[f][1]), [x1] = map(D.box[f][2], 0); l = Math.min(l, x0); top = Math.min(top, y0); r = Math.max(r, x1) }
      const put = (left: string, right: string, y: number) => { w.style.left = left; w.style.right = right; w.style.top = `${y}px`; w.style.bottom = 'auto' }
      w.classList.remove('one'); w.style.removeProperty('--k'); const tw = t.offsetWidth, th = t.offsetHeight, R = W - r - pad - 34, L = l - pad - 34
      if (R >= tw || L >= tw) { const y = Math.max(head, (H - th) * .56); if (R >= L || L < tw) put('auto', `${pad}px`, y); else put(`${pad}px`, 'auto', y); return }
      const fit = Math.min(1, (W - pad * 2) / tw); if (!s.points && fit > .7 && top - head >= th * fit + 8) { if (fit < 1) w.style.setProperty('--k', String(fit)); put('auto', `${pad}px`, head + (top - head - th * fit) * .4); return }
      w.classList.add('one'); const k = Math.min(1, (W - pad * 2) / t.offsetWidth, (top - 34) / t.offsetHeight); if (k < 1) w.style.setProperty('--k', String(k))
      put('auto', `${pad}px`, kind === 'mobile' ? head - 8 : Math.max(k < 1 ? 16 : 24, (top - t.offsetHeight) / 2 + 4)); floor = kind === 'mobile' ? head + t.offsetHeight : 84
    })
  }
  function overlay() {
    words.forEach((w, i) => { const s = scenes[i], o = fade(pos, s.from, s.to, i === 0, s.to === 1); w.style.opacity = String(o); w.style.visibility = o > 0.01 ? 'visible' : 'hidden'; w.style.setProperty('--y', `${(1 - o) * 14}px`) })
    cue.style.opacity = String(gsap.utils.clamp(0, 1, 1 - pos / 0.03))
    const s = scenes[2], base = fade(pos, s.from, s.to, false, false), D = points[kind], f = (shown < 0 ? pos : shown) * (D.frames - 1), bx = lerpP(D.box, f), [bl, bt] = map(bx[0], bx[1]), [br] = map(bx[2], bx[3])
    const placed: number[] = [], room = kind === 'mobile'
    tags.forEach((t, k) => {
      const [x, y, v] = lerpP((D.points as any)[t.dataset.k!], f), [px, py] = map(x, y), o = (room && (px < 0 || px > W) ? 0 : 1) * base * gsap.utils.clamp(0, 1, v * 2 - 1); t.style.opacity = String(o); lines[k].style.opacity = String(o); t.style.visibility = o > .01 ? 'visible' : 'hidden'; if (o < .01) return
      const tw = t.offsetWidth, th = t.offsetHeight, pad = 18, left = px < W / 2; let lx = left ? bl - 56 - tw : br + 56, ly = py - 60
      if (kind === 'mobile') { lx = left ? pad : W - pad - tw; ly = Math.min(bt - 44, py - 60) }
      lx = Math.max(pad, Math.min(W - pad - tw, lx)); ly = Math.max(floor, Math.min(H - 128, ly)); while (placed.some(q => Math.abs(q - ly) < th + 6)) ly -= th + 6; placed.push(ly)
      const ax = left ? lx + tw + 8 : lx - 8, ay = ly + th / 2; const inside = left ? ax > px - 8 : ax < px + 8, sx = inside ? lx + tw / 2 : ax, sy = inside ? ly + th + 4 : ay
      t.style.transform = `translate(${lx}px,${ly}px)`; lines[k].querySelector('path')!.setAttribute('d', inside ? `M${sx} ${sy}L${px} ${py}` : `M${sx} ${sy}H${left ? Math.min(px, sx + 26) : Math.max(px, sx - 26)}L${px} ${py}`); const c = lines[k].querySelector('circle')!; c.setAttribute('cx', String(px)); c.setAttribute('cy', String(py))
    })
  }
  function draw() {
    if (!reel) return
    const f = frameAt(kind, pos), i = Math.round(f); if (i !== reel.want) { reel.dir = i > reel.want ? 1 : -1; reel.want = i; reel.pump() }
    if (frozen) { if (performance.now() < frozen && !reel.bmp.has(i)) return; frozen = 0; dirty = true }
    const put = (m: ImageBitmap, o: number) => { const s = Math.max(cv.width / m.width, cv.height / m.height); cx.globalAlpha = o; cx.drawImage(m, (cv.width - m.width * s) / 2, (cv.height - m.height * s) / 2, m.width * s, m.height * s); cx.globalAlpha = 1 }
    cx.imageSmoothingQuality = 'high'
    // while it moves, mix the two frames around the playhead; as it comes to rest, settle on one clean frame
    const a = Math.floor(f), A = reel.bmp.get(a), B = reel.bmp.get(a + 1), go = gsap.utils.clamp(0, 1, (speed - .02) / .08), x = Math.round((i - a + (f - i) * go) * 32) / 32
    if (A && B && x > 0 && x < 1) { const key = a + ':' + x; if (key === mixed && !dirty) return; put(A, 1); put(B, x); mixed = key; drawn = i; shown = timeOf(kind, a) + (timeOf(kind, a + 1) - timeOf(kind, a)) * x; dirty = false; el.dataset.frame = String(i); return }
    const g = reel.pick(i); if (!g || (g[0] === drawn && !mixed && !dirty)) return
    put(g[1], 1); mixed = ''; drawn = g[0]; shown = timeOf(kind, drawn); dirty = false; el.dataset.frame = String(drawn)
  }
  const dt60 = (dt: number) => (dt > 0 ? 1 / (dt * 60) : 0)   // speed counts frames per 1/60 s, whatever the screen's refresh rate
  gsap.ticker.add(() => {
    const now = performance.now(), dt = Math.min(0.1, (now - last) / 1000); last = now
    if (auto && Math.abs(scrollY - own) > 48) stop()   // the visitor moved the page: it is theirs again
    if (auto === 'video') {
      pos = target = shown = v.ended ? 1 : video.at(); speed = 0; if (reel) reel.hold = held = video.ahead() < 15   // the video first, then the rest of the frames
      overlay(); listeners.forEach(l => l(pos)); follow(); if (v.ended) stop(); return
    }
    if (auto === 'frames') { target = Math.min(1, target + dt / CALM); if (pos > .9995) { pos = target = 1; follow(); stop() } else follow() }
    if (!visible && !frozen && !dirty && Math.abs(target - pos) < 1e-4) return
    const d = target - pos, was = pos; pos = Math.abs(d) < 1e-5 ? target : pos + d * (1 - Math.exp(-dt / 0.2)) // settles in about 0.6 s
    speed = reel ? Math.abs(frameAt(kind, pos) - frameAt(kind, was)) * dt60(dt) : 0
    draw(); overlay(); listeners.forEach(l => l(pos))
  })
  const start = async () => { reel?.destroy(); kind = kindNow(); el.dataset.kind = kind; drawn = shown = -1; mixed = ''; reel = new Reel(kind, await ext()); reel.hold = held; reel.want = Math.round(frameAt(kind, target)); reel.onframe = () => { dirty = dirty || drawn < 0 }; size(); place(); reel.load() }
  const reduced = async () => {   // six calm stills with fades instead of the flight
    el.classList.add('is-still'); kind = kindNow(); el.dataset.kind = kind; const e = await ext(), at = [0, .26, .45, .62, .8, 1], box = el.querySelector('.stills')!; box.innerHTML = ''
    const im = at.map((t, i) => { const m = new Image(); m.alt = ''; m.src = frameURL(kind, Math.round(frameAt(kind, t)), e); if (!i) m.className = 'on'; box.append(m); return m }); size(); place()
    listeners.add(p => { let b = 0; at.forEach((t, i) => { if (p >= (at[i - 1] ?? 0) + (t - (at[i - 1] ?? 0)) / 2) b = i }); im.forEach((m, i) => m.classList.toggle('on', i === b)); shown = at[b] })
  }
  const mount = () => {
    ScrollTrigger.create({ trigger: el, start: 'top top', end: 'bottom bottom', onUpdate: s => { if (!auto || auto === 'wait') target = s.progress }, onToggle: s => { visible = s.isActive } })
    still() ? reduced() : start(); let t = 0
    label(); plays.forEach(b => { b.addEventListener('click', fly); b.addEventListener('pointerenter', () => { if (kind === 'desktop') video.prime() }) })
    for (const e of ['wheel', 'touchmove'] as const) addEventListener(e, stop, { passive: true })
    addEventListener('keydown', e => { if (!auto) return; const b = (e.target as HTMLElement).closest?.('button, a'); if (e.key === 'Escape' || e.key === ' ' && !b) { e.preventDefault(); stop() } else if (/^(Arrow|Page|Home|End)/.test(e.key)) stop() })
    document.addEventListener('click', e => { const b = (e.target as HTMLElement).closest('a, button'); if (auto && b && !plays.includes(b as HTMLButtonElement)) stop() }, true); document.addEventListener('visibilitychange', () => { if (document.hidden) stop() })
    addEventListener('resize', () => { clearTimeout(t); t = window.setTimeout(() => { if (kindNow() !== kind) stop(); if (kindNow() !== kind) still() ? reduced() : start(); else { size(); place() } }, 120) })
    document.fonts?.ready.then(place)
  }
  el.querySelector('[data-book]')!.addEventListener('click', jump)
  return { el, mount, get auto() { return auto }, progress, onProgress: (f: (p: number) => void) => { listeners.add(f) }, get reel() { return reel }, fa }
}
