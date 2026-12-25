import { C, fa } from './fa'
import { h } from './state'
const P = C.film.player, dir = `${import.meta.env.BASE_URL}video/`
const ICON = { play: '<path d="M8 5.5v13l10.5-6.5z"/>', pause: '<path d="M8 5.5v13M16 5.5v13"/>', again: '<path d="M5 12a7 7 0 1 0 2.4-5.3M7.6 3v4h4"/>', full: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>', x: '<path d="m6 6 12 12M18 6 6 18"/>' }
const svg = (k: keyof typeof ICON) => `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[k]}</svg>`
/** AV1 where the device decodes it without effort, H.264 everywhere else. */
const pick = async () => { try { const r = await navigator.mediaCapabilities.decodingInfo({ type: 'file', video: { contentType: 'video/mp4; codecs="av01.0.09M.08"', width: 1824, height: 1026, bitrate: 9e6, framerate: 60 } }); if (r.supported && r.smooth && r.powerEfficient) return 'film-av1.mp4' } catch { /* old browser */ } return 'film.mp4' }
const clock = (s: number) => `${fa(Math.floor(s / 60))}:${fa(String(Math.floor(s % 60)).padStart(2, '0'))}`
/** The whole flight as one video, over the page. Nothing is downloaded before the first click. */
export function player(hold: (on: boolean) => void, ended: () => void) {
  const d = h<HTMLDialogElement>(`<dialog class="player" aria-label="${P.title}"><video playsinline muted preload="none" aria-label="${C.film.label}"></video><p class="wait" role="status"></p><button type="button" class="ico px" aria-label="${P.close}">${svg('x')}</button><div class="pc" dir="ltr"><button type="button" class="ico pp"></button><input type="range" min="0" max="1000" value="0" step="1" aria-label="${P.seek}"><span class="tm"></span><button type="button" class="ico pf" aria-label="${P.full}">${svg('full')}</button></div></dialog>`)
  document.body.append(d); const v = d.querySelector('video')!, pp = d.querySelector<HTMLButtonElement>('.pp')!, r = d.querySelector('input')!, tm = d.querySelector('.tm')!, wait = d.querySelector('.wait')!, full = d.querySelector<HTMLButtonElement>('.pf')!
  let t = 0, raf = 0, slow = 0, bad = false; if (!document.fullscreenEnabled) full.hidden = true
  const icon = () => { const k = v.ended ? 'again' : v.paused ? 'play' : 'pause'; pp.innerHTML = svg(k); pp.setAttribute('aria-label', P[k]) }
  const show = () => { const n = v.duration || 0, p = n ? v.currentTime / n : 0; r.value = String(Math.round(p * 1000)); r.style.setProperty('--p', `${p * 100}%`); r.setAttribute('aria-valuetext', `${clock(v.currentTime)} ${P.of} ${clock(n)}`); tm.textContent = n ? `${clock(v.currentTime)} / ${clock(n)}` : '' }
  const tick = () => { show(); raf = d.open && !v.paused ? requestAnimationFrame(tick) : 0 }
  const wake = () => { d.classList.remove('idle'); clearTimeout(t); t = window.setTimeout(() => { if (!v.paused && !d.querySelector('.pc :focus-visible')) d.classList.add('idle') }, 2600) }
  const busy = (on: boolean) => { clearTimeout(slow); if (on) slow = window.setTimeout(() => { wait.textContent = P.wait }, 350); else wait.textContent = bad ? P.error : '' }
  /** Start only when the browser expects to reach the end without stopping, but never keep the visitor waiting for more than 12 s. */
  const ready = () => new Promise<void>(ok => { if (v.readyState >= 4) return ok(); const end = () => { clearTimeout(k); v.removeEventListener('canplaythrough', end); ok() }, k = window.setTimeout(end, 12000); v.addEventListener('canplaythrough', end) })
  const play = async () => { busy(true); await ready(); if (d.open) await v.play().catch(() => {}); busy(false) }
  const toggle = () => { v.paused ? play() : v.pause(); wake() }
  v.addEventListener('play', () => { icon(); wake(); if (!raf) tick() }); v.addEventListener('pause', () => { icon(); show(); d.classList.remove('idle') }); v.addEventListener('loadedmetadata', show); v.addEventListener('seeked', show)
  v.addEventListener('waiting', () => busy(true)); v.addEventListener('playing', () => busy(false)); v.addEventListener('error', () => { bad = true; busy(false) })
  v.addEventListener('ended', () => { icon(); show(); ended(); window.setTimeout(() => { if (v.ended && d.open) d.close() }, 900) })
  r.addEventListener('input', () => { if (v.duration) v.currentTime = +r.value / 1000 * v.duration; show(); wake() })
  pp.addEventListener('click', toggle); v.addEventListener('click', toggle); d.addEventListener('pointermove', wake); d.addEventListener('focusin', wake)
  d.querySelector('.px')!.addEventListener('click', () => d.close()); full.addEventListener('click', () => (document.fullscreenElement ? document.exitFullscreen() : d.requestFullscreen()).catch(() => {}))
  d.addEventListener('keydown', e => { wake(); if (e.target === r || (e.target as HTMLElement).tagName === 'BUTTON' && e.key === ' ') return; if (e.key === ' ' || e.key === 'k') { e.preventDefault(); toggle() } else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); v.currentTime = Math.max(0, Math.min(v.duration || 0, v.currentTime + (e.key === 'ArrowRight' ? 3 : -3))) } })
  d.addEventListener('close', () => { v.pause(); if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); document.documentElement.classList.remove('lock'); hold(false) })
  return async () => { document.documentElement.classList.add('lock'); hold(true); d.showModal(); icon(); pp.focus({ preventScroll: true }); wake(); if (!v.src || bad) { bad = false; busy(true); v.src = dir + await pick(); v.preload = 'auto'; v.load() } v.currentTime = 0; await play() }
}
