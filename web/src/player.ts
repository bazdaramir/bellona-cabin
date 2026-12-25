/** The film between its frames: a 60 fps video of the same flight, one video frame per tick of the film clock. It plays inside the opening stage, exactly over the canvas. */
const FPS = 60, dir = `${import.meta.env.BASE_URL}video/`
/** AV1 where the device decodes it without effort, H.264 everywhere else. */
const pick = async () => { try { const r = await navigator.mediaCapabilities.decodingInfo({ type: 'file', video: { contentType: 'video/mp4; codecs="av01.0.09M.08"', width: 1920, height: 1080, bitrate: 12e6, framerate: FPS } }); if (r.supported && r.smooth && r.powerEfficient) return 'film-av1.mp4' } catch { /* old browser */ } return 'film.mp4' }
const once = (v: HTMLVideoElement, ev: string, ms: number) => new Promise<void>(ok => { const end = () => { clearTimeout(k); v.removeEventListener(ev, end); ok() }, k = window.setTimeout(end, ms); v.addEventListener(ev, end) })
export function clip(v: HTMLVideoElement, last: number) {
  let src: Promise<void> | null = null
  /** Nothing is downloaded before the visitor reaches for the button. */
  const prime = () => (src ??= pick().then(f => { v.src = dir + f; v.preload = 'auto'; v.load() }))
  v.addEventListener('error', () => { src = null })
  return {
    prime,
    /** Resolves true once the picture at p (0..1) is running. */
    async run(p: number, wanted: () => boolean) {
      await prime(); if (v.readyState < 1) await once(v, 'loadedmetadata', 9000); if (v.readyState < 1 || !wanted()) return false
      const t = p * last / FPS; if (Math.abs(v.currentTime - t) > .004) { v.currentTime = t; await once(v, 'seeked', 9000) }
      if (v.readyState < 4 && wanted()) await once(v, 'canplaythrough', 9000)   // start when the browser expects to get through without a stop
      if (!wanted() || v.readyState < 2) return false
      try { await v.play() } catch { return false }
      if ('requestVideoFrameCallback' in v) await Promise.race([new Promise(r => v.requestVideoFrameCallback(r)), new Promise(r => setTimeout(r, 400))])
      return true
    },
    at: () => Math.min(1, v.currentTime * FPS / last),
    /** seconds already downloaded ahead of the picture; Infinity once the rest is here */
    ahead: () => { const b = v.buffered, t = v.currentTime; for (let i = 0; i < b.length; i++) if (b.start(i) <= t + .1 && b.end(i) >= t) return b.end(i) >= v.duration - .2 ? Infinity : b.end(i) - t; return 0 }
  }
}
