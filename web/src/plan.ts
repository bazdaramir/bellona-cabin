import { C, fa } from './fa'
import type { Cabin } from './state'
const R = C.cabinPage.rooms
/** Drawn from the same dimensions the 3D model is built from. Front (deck, big window) is at the bottom. */
export function plan(c: Cabin) {
  const { w, d, storeys } = c.plan, k = 34, dk = c.id === 'mist' ? 2.6 : c.id === 'oak' ? 3.4 : 4, W = w * k, D = d * k, m = 46, x0 = m, y0 = 26, X = (v: number) => x0 + (v + w / 2) * k, Y = (v: number) => y0 + (d / 2 - v) * k
  const t = (x: number, y: number, s: string) => `<text x="${x}" y="${y}">${s}</text>`, win = (a: number, b: number, y: number) => `<path class="wn" d="M${X(a)} ${y}H${X(b)}"/>`, wc = c.id === 'mist' ? [.62, 2] : c.id === 'oak' ? [.55, 2.7] : [.7, 3.4], dr = c.id === 'mist' ? -1.55 : c.id === 'oak' ? -2.25 : -2.9, cy = c.id === 'mist' ? .2 : c.id === 'oak' ? -.25 : -.6, by = d * .5 - d * .27
  const dims = `<path class="dm" d="M${X(-w / 2)} ${Y(-d / 2 - dk) + 16}H${X(w / 2)}M${X(-w / 2) - 18} ${Y(d / 2)}V${Y(-d / 2)}"/>` + t(X(0), Y(-d / 2 - dk) + 34, `${fa(w)} ${C.cabinPage.metres}`) + `<text transform="translate(${X(-w / 2) - 25} ${Y(0)}) rotate(-90)">${fa(d)} ${C.cabinPage.metres}</text>`
  const svg = (label: string, inner: string) => `<figure><svg viewBox="0 0 ${W + m * 2} ${D + dk * k + 74}" role="img" aria-label="${C.cabinPage.plan} ${c.name}، ${label}">${inner}</svg><figcaption>${label}</figcaption></figure>`
  const wall = `<rect class="wl" x="${X(-w / 2)}" y="${Y(d / 2)}" width="${W}" height="${D}"/>`
  const ground = svg(C.cabinPage.ground, `<rect class="dk" x="${X(-w / 2) - 14}" y="${Y(-d / 2)}" width="${W + 28}" height="${dk * k}"/>${wall}<rect class="fr" x="${X(w / 2) - .72 * k}" y="${Y(cy + 1.1)}" width="${.72 * k + 20}" height="${2.2 * k}"/>${win(wc[0] - wc[1] / 2, wc[0] + wc[1] / 2, Y(-d / 2))}<path class="op" d="M${X(dr - .48)} ${Y(-d / 2)}H${X(dr + .48)}"/><path class="th" d="M${X(dr - .48)} ${Y(-d / 2)}v${-.96 * k}a${.96 * k} ${.96 * k} 0 0 1 ${.96 * k} ${.96 * k}M${X(-w / 2)} ${Y(by)}H${X(w / 2)}M${X(.3)} ${Y(by)}V${Y(d / 2)}"/>${t(X(-.4), Y(-d * .12), R.living)}${t(X(w / 2) - 42, Y(cy + 1.35), R.fire)}${t(X(-w / 4 + .1), Y(d / 2 - d * .13), storeys > 1 ? R.kitchen : R.bed)}${t(X(w / 4 + .1), Y(d / 2 - d * .13), R.bath)}${t(X(.6), Y(-d / 2 - dk / 2), R.deck)}${t(X(dr), Y(-d / 2) + 20, R.door)}${dims}`)
  const loft = storeys > 1 ? svg(C.cabinPage.loft, `${wall}<path class="th" d="M${X(-w / 2)} ${Y(d * .11)}H${X(w / 2)}M${X(0)} ${Y(d * .11)}V${Y(d / 2)}"/><path class="vd" d="M${X(-w / 2)} ${Y(d * .11)}L${X(w / 2)} ${Y(-d / 2)}M${X(w / 2)} ${Y(d * .11)}L${X(-w / 2)} ${Y(-d / 2)}"/>${win(-1, 1, Y(-d / 2))}${win(-.6, .6, Y(d / 2))}${t(X(-w / 4), Y(d * .3), R.bed)}${t(X(w / 4), Y(d * .3), R.bed)}${t(X(0), Y(-d * .2), R.void)}`) : ''
  return ground + loft
}
