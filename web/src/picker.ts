import { C, fa, MONTHS, WD, d2j, j2d, monthLen, weekday, today, longLabel, taken, rangeFree, fill } from './fa'
import { S, set, h } from './state'
const B = C.booking
/** Jalali range picker. Right-to-left grid; arrows move by day and week, PageUp/PageDown by month. */
export function picker(opts: { cabin?: () => string | null; onDone?: () => void } = {}) {
  const t0 = today(); let a = S.in, b = S.out, base = d2j(a ?? t0), focus = a ?? t0, hover: number | null = null
  const el = h(`<div class="pick"><p class="pick-hint" role="status" aria-live="polite"></p><div class="pick-nav"><button type="button" class="ico" data-p aria-label="${B.prev}"><svg viewBox="0 0 24 24"><path d="m9 5 7 7-7 7"/></svg></button><button type="button" class="ico" data-n aria-label="${B.next}"><svg viewBox="0 0 24 24"><path d="m15 5-7 7 7 7"/></svg></button></div><div class="pick-months"></div><div class="pick-foot"><button type="button" class="lnk" data-c>${B.clear}</button>${opts.onDone ? `<button type="button" class="btn" data-ok>${B.done}</button>` : ''}</div></div>`)
  const box = el.querySelector('.pick-months')!, hint = el.querySelector('.pick-hint')!, cab = () => opts.cabin?.() ?? null
  const shift = (y: number, m: number, k: number) => { const n = y * 12 + (m - 1) + k; return { y: Math.floor(n / 12), m: (n % 12) + 1 } }
  const full = (d: number) => { const c = cab(); return !!c && taken(c, d) }
  const off = (d: number) => d < t0 || (a !== null && b === null && d > a ? !!cab() && !rangeFree(cab()!, a, d) : full(d))
  function month(y: number, m: number) {
    const s = j2d(y, m, 1), n = monthLen(y, m), pad = weekday(s); let rows = '', row = '<td></td>'.repeat(pad), k = pad
    for (let i = 0; i < n; i++) {
      const d = s + i, end = b ?? (a !== null && hover !== null && hover > a ? hover : null), sel = d === a || d === b, mid = a !== null && end !== null && d > a && d < end, dis = off(d) && !sel
      row += `<td class="${mid ? 'mid' : ''}${d === a && end ? ' st' : ''}${d === end && a !== null ? ' en' : ''}"><button type="button" data-d="${d}" tabindex="${d === focus ? 0 : -1}" ${dis ? 'aria-disabled="true"' : ''} aria-pressed="${sel}" ${d === t0 ? 'aria-current="date"' : ''} aria-label="${longLabel(d)}${full(d) && d >= t0 ? `، ${B.full}` : ''}">${fa(i + 1)}</button></td>`
      if (++k % 7 === 0) { rows += `<tr>${row}</tr>`; row = '' }
    }
    if (row) rows += `<tr>${row}${'<td></td>'.repeat((7 - (k % 7)) % 7)}</tr>`
    return `<table><caption>${MONTHS[m - 1]} ${fa(y)}</caption><thead><tr>${WD.map(w => `<th scope="col" abbr="${w}">${w[0]}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table>`
  }
  function draw(refocus = false) {
    const two = shift(base.y, base.m, 1), jn = d2j(t0); box.innerHTML = month(base.y, base.m) + month(two.y, two.m)
    if (!box.querySelector('[tabindex="0"]')) box.querySelector<HTMLElement>('button:not([aria-disabled])')?.setAttribute('tabindex', '0')
    el.querySelector<HTMLButtonElement>('[data-p]')!.disabled = base.y * 12 + base.m <= jn.y * 12 + jn.m
    hint.textContent = a === null ? B.hintIn : b === null ? B.hintOut : `${longLabel(a)} تا ${longLabel(b)}، ${fa(b - a)} ${B.nights}`
    if (refocus) box.querySelector<HTMLElement>(`[data-d="${focus}"]`)?.focus()
  }
  function move(d: number) {
    d = Math.max(t0, d); focus = d; const j = d2j(d), i = j.y * 12 + j.m, c = base.y * 12 + base.m, span = matchMedia('(max-width: 760px)').matches ? 0 : 1
    if (i < c) base = { ...j }; else if (i > c + span) base = { ...shift(j.y, j.m, -span), d: 1 }
    if (a !== null && b === null) hover = d; draw(true)
  }
  function choose(d: number) {
    if (off(d)) { if (a !== null && b === null && d > t0 && d <= a && !full(d)) { a = d; focus = d; hover = null; return commit() } if (a !== null && b === null && d > a) hint.textContent = B.blocked; return }
    focus = d; if (a === null || b !== null || d <= a) { a = d; b = null; hover = null } else { b = d; hover = null } commit()
  }
  const commit = () => { set({ in: a, out: b }); draw(true) }
  el.addEventListener('click', e => { const t = (e.target as HTMLElement).closest<HTMLElement>('button'); if (!t) return
    if (t.dataset.d) choose(+t.dataset.d); else if ('p' in t.dataset) { base = { ...shift(base.y, base.m, -1), d: 1 }; draw() } else if ('n' in t.dataset) { base = { ...shift(base.y, base.m, 1), d: 1 }; draw() } else if ('c' in t.dataset) { a = b = hover = null; commit() } else if ('ok' in t.dataset) opts.onDone?.() })
  el.addEventListener('mouseover', e => { const d = (e.target as HTMLElement).closest<HTMLElement>('[data-d]')?.dataset.d; if (!d || a === null || b !== null || +d === hover) return; hover = +d
    box.querySelectorAll<HTMLElement>('[data-d]').forEach(x => { const v = +x.dataset.d!, td = x.parentElement!; td.classList.toggle('mid', v > a! && v < hover!); td.classList.toggle('st', v === a && hover! > a!); td.classList.toggle('en', v === hover && hover! > a!) }) })
  el.addEventListener('keydown', e => { const d = (e.target as HTMLElement).dataset?.d; if (!d) return; const j = d2j(+d), m: Record<string, number> = { ArrowLeft: +d + 1, ArrowRight: +d - 1, ArrowDown: +d + 7, ArrowUp: +d - 7, Home: +d - weekday(+d), End: +d + 6 - weekday(+d), PageDown: +d + monthLen(j.y, j.m), PageUp: +d - monthLen(...(Object.values(shift(j.y, j.m, -1)) as [number, number])) }; if (e.key in m) { e.preventDefault(); move(m[e.key]) } })
  draw(); return { el, refresh: () => { a = S.in; b = S.out; draw() }, focus: () => box.querySelector<HTMLElement>('[tabindex="0"]')?.focus() }
}
export const resultsLine = (n: number, g: number) => fill(B.results, { n, g })
