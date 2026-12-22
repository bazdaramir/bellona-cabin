import { C, fa, label } from './fa'
import { S, set, on, h } from './state'
import { picker } from './picker'
const B = C.booking
export function stepper(max = 6) {
  const el = h(`<div class="step" role="group" aria-label="${B.guests}"><button type="button" class="ico" data-k="-1" aria-label="${B.remove}"><svg viewBox="0 0 24 24"><path d="M6 12h12"/></svg></button><output aria-live="polite"></output><button type="button" class="ico" data-k="1" aria-label="${B.add}"><svg viewBox="0 0 24 24"><path d="M6 12h12M12 6v12"/></svg></button></div>`)
  const r = () => { el.querySelector('output')!.textContent = fa(S.guests); el.querySelector<HTMLButtonElement>('[data-k="-1"]')!.disabled = S.guests <= 1; el.querySelector<HTMLButtonElement>('[data-k="1"]')!.disabled = S.guests >= max }
  el.addEventListener('click', e => { const k = (e.target as HTMLElement).closest<HTMLElement>('[data-k]')?.dataset.k; if (k) set({ guests: Math.min(max, Math.max(1, S.guests + +k)) }) }); on(r); r(); return el
}
export function dateDialog() {
  const d = h<HTMLDialogElement>(`<dialog class="sheet" aria-label="${B.calendar}"></dialog>`); document.body.append(d); let p = picker({ onDone: () => d.close() })
  d.addEventListener('click', e => { if (e.target === d) d.close() })
  return (cab: () => string | null = () => null) => { p = picker({ cabin: cab, onDone: () => d.close() }); d.replaceChildren(p.el); d.showModal(); p.focus() }
}
export function bar(search: () => void, dates: () => void) {
  const el = h(`<form class="bar" aria-label="${B.title}"><button type="button" class="f" data-dt><span>${B.checkin}</span><b data-in></b></button><button type="button" class="f" data-dt><span>${B.checkout}</span><b data-out></b></button><div class="f g"><span>${B.guests}</span></div><button class="btn" type="submit">${B.search}</button></form>`)
  el.querySelector('.g')!.append(stepper()); const r = () => { el.querySelector('[data-in]')!.textContent = S.in ? label(S.in) : B.pick; el.querySelector('[data-out]')!.textContent = S.out ? label(S.out) : B.pick }
  el.querySelectorAll('[data-dt]').forEach(b => b.addEventListener('click', dates)); el.addEventListener('submit', e => { e.preventDefault(); S.in && S.out ? search() : dates() }); on(r); r(); return el
}
