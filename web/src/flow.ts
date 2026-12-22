import { C, fa, en, money, longLabel, rangeFree } from './fa'
import { S, set, on, h, esc, nights, cabin, price } from './state'
import { picker, resultsLine } from './picker'
import { stepper } from './bar'
import { still } from './film'
const F = C.flow, B = C.booking, P = C.cabinPage, img = (id: string) => `${import.meta.env.BASE_URL}cabins/${id}-1-m`
export const pic = (base: string, alt: string, cls = '', extra = 'loading="lazy"') => `<picture><source type="image/avif" srcset="${base}.avif"><img src="${base}.webp" alt="${alt}" class="${cls}" decoding="async" ${extra}></picture>`
export const priceBox = () => { const c = cabin(S.cabin), n = nights(); if (!c) return ''; const p = price(c)
  return `<dl class="sum"><div><dt>${P.perNight}</dt><dd>${money(c.price)} ${P.toman}</dd></div>${n ? `<div><dt>${fa(n)} ${B.nights}</dt><dd>${money(p.stay)}</dd></div><div><dt>${P.cleaning}</dt><dd>${money(p.clean)}</dd></div><div class="tot"><dt>${P.total}</dt><dd>${money(p.total)} ${P.toman}</dd></div>` : ''}</dl><p class="smp"><i>${C.sample}</i> ${P.sampleNote}</p>` }
/** dates, cabin, guest, review, confirmation. Nothing is sent or stored. */
export function flow() {
  const d = h<HTMLDialogElement>(`<dialog class="flow" aria-labelledby="flow-t"><div class="flow-in"><header><ol>${F.steps.map((s, i) => `<li data-s="${i}">${s}</li>`).join('')}</ol><button type="button" class="ico" data-x aria-label="${F.close}"><svg viewBox="0 0 24 24"><path d="m6 6 12 12M18 6 6 18"/></svg></button></header><div class="flow-b"></div><footer></footer></div></dialog>`)
  document.body.append(d); const body = d.querySelector<HTMLElement>('.flow-b')!, foot = d.querySelector('footer')!; let i = 0, err = ''
  const head = (t: string) => `<h2 id="flow-t" tabindex="-1">${t}</h2>`, msg = () => `<p class="err" role="alert">${err}</p>`
  const btns = (next: string, back = true) => { foot.innerHTML = `${back ? `<button type="button" class="lnk" data-b>${F.back}</button>` : '<span></span>'}<button type="button" class="btn" data-n>${next}</button>` }
  const views = [
    () => { body.innerHTML = head(F.datesTitle) + '<div class="slot"></div><div class="row"><span>' + B.guests + '</span></div>' + msg(); const p = picker({ cabin: () => S.cabin }); body.querySelector('.slot')!.append(p.el); body.querySelector('.row')!.append(stepper()); btns(F.next, false) },
    () => {
      body.innerHTML = head(F.cabinTitle) + `<p class="muted">${resultsLine(nights(), S.guests)}</p><div class="opts" role="radiogroup" aria-label="${F.cabinTitle}">${C.cabins.map(c => { const small = c.guests < S.guests, full = !rangeFree(c.id, S.in!, S.out!), no = small || full
        return `<label class="opt${no ? ' no' : ''}"><input type="radio" name="cab" value="${c.id}" ${no ? 'disabled' : ''} ${S.cabin === c.id && !no ? 'checked' : ''}>${pic(img(c.id), '')}<span><b>${c.name}</b><small>${small ? B.tooMany.replace('{g}', fa(S.guests)) : full ? B.taken : P.upTo.replace('{n}', fa(c.guests))}</small></span><span class="pr">${money(price(c).total)}<small>${P.toman} · ${C.sample}</small></span></label>` }).join('')}</div>` + msg()
      body.querySelectorAll('input').forEach(x => x.addEventListener('change', () => { S.cabin = x.value; err = ''; body.querySelector('.err')!.textContent = '' })); btns(F.next)
    },
    () => {
      const f = (k: 'name' | 'phone' | 'email' | 'note', l: string, a: string) => `<div class="fld"><label for="g-${k}">${l}</label>${k === 'note' ? `<textarea id="g-${k}" rows="3" maxlength="400">${esc(S.note)}</textarea>` : `<input id="g-${k}" ${a} value="${esc(S[k])}" aria-describedby="e-${k}">`}<p class="err" id="e-${k}" role="alert"></p></div>`
      body.innerHTML = head(F.guestTitle) + `<form novalidate>${f('name', F.name, 'autocomplete="name" required maxlength="80"')}${f('phone', F.phone, 'inputmode="tel" autocomplete="tel" dir="ltr" required maxlength="16"')}${f('email', F.email, 'type="email" autocomplete="email" dir="ltr" maxlength="120"')}${f('note', F.note, '')}<p class="muted">${F.private}</p></form>`
      for (const k of ['name', 'phone', 'email', 'note'] as const) body.querySelector<HTMLInputElement>('#g-' + k)!.addEventListener('input', e => { S[k] = (e.target as HTMLInputElement).value; body.querySelector('#e-' + k) && (body.querySelector('#e-' + k)!.textContent = '') })
      body.querySelector('form')!.addEventListener('submit', e => { e.preventDefault(); next() }); btns(F.next)
    },
    () => {
      const c = cabin(S.cabin)!; const line = (l: string, v: string, to: number) => `<div><dt>${l}</dt><dd>${v}</dd><dd><button type="button" class="lnk" data-go="${to}" aria-label="${F.edit} ${l}">${F.edit}</button></dd></div>`
      body.innerHTML = head(F.reviewTitle) + `<div class="rev">${pic(img(c.id), c.alts[0])}<dl class="facts">${line(F.steps[1], c.name, 1)}${line(B.checkin, longLabel(S.in!), 0)}${line(B.checkout, longLabel(S.out!), 0)}${line(B.guests, fa(S.guests), 0)}${line(F.name, esc(S.name), 2)}${line(F.phone, `<bdi dir="ltr">${fa(esc(S.phone))}</bdi>`, 2)}</dl>${priceBox()}</div>`; btns(F.confirm)
    },
    () => { body.innerHTML = `<div class="done"><svg viewBox="0 0 64 64" aria-hidden="true"><path d="M10 54 32 12l22 42"/><rect x="26" y="36" width="12" height="18"/></svg>${head(F.doneTitle)}<p>${F.doneText}</p></div>`; foot.innerHTML = `<span></span><button type="button" class="btn" data-x>${F.again}</button>` }
  ]
  function show(k: number) { i = k; const go = () => { views[k](); d.querySelectorAll('ol li').forEach((l, j) => { l.classList.toggle('on', j === k); l.classList.toggle('was', j < k); j === k ? l.setAttribute('aria-current', 'step') : l.removeAttribute('aria-current') }); d.querySelector('.flow-in')!.scrollTop = 0; body.classList.remove('in'); void body.offsetWidth; if (!still()) body.classList.add('in'); body.querySelector<HTMLElement>('h2')?.focus({ preventScroll: true }) }; go() }
  function next() {
    err = ''
    if (i === 0) { if (!S.in || !S.out) { err = B.needDates; body.querySelector('.err')!.textContent = err; return } const c = cabin(S.cabin); if (c && (c.guests < S.guests || !rangeFree(c.id, S.in, S.out))) S.cabin = null; return show(1) }
    if (i === 1) { if (!S.cabin) { body.querySelector('.err')!.textContent = F.cabinTitle; return } return show(2) }
    if (i === 2) { const bad: string[] = [], e = (k: string, t: string) => { body.querySelector('#e-' + k)!.textContent = t; body.querySelector('#g-' + k)!.setAttribute('aria-invalid', String(!!t)); if (t) bad.push(k) }
      e('name', S.name.trim().length < 3 ? F.nameErr : ''); e('phone', /^09\d{9}$/.test(en(S.phone).replace(/[\s-]/g, '')) ? '' : F.phoneErr); e('email', !S.email || /^\S+@\S+\.\S{2,}$/.test(S.email) ? '' : F.emailErr); if (bad.length) { body.querySelector<HTMLElement>('#g-' + bad[0])!.focus(); return } return show(3) }
    if (i === 3) { show(4); Object.assign(S, { name: '', phone: '', email: '', note: '' }) }
  }
  d.addEventListener('click', e => { const t = (e.target as HTMLElement).closest<HTMLElement>('button'); if (!t) return; if ('x' in t.dataset) d.close(); else if ('n' in t.dataset) next(); else if ('b' in t.dataset) show(i - 1); else if (t.dataset.go) show(+t.dataset.go) })
  d.addEventListener('close', () => { if (i === 4) { set({ in: null, out: null, cabin: null }); if (location.hash.startsWith('#/')) location.hash = ''; } document.documentElement.classList.remove('lock') })
  on(() => { if (d.open && i === 0) body.querySelector('.err') && (body.querySelector('.err')!.textContent = '') })
  return (c?: string) => { if (c) S.cabin = c; document.documentElement.classList.add('lock'); d.showModal(); const cb = cabin(S.cabin), ok = S.in && S.out && (!cb || (cb.guests >= S.guests && rangeFree(cb.id, S.in, S.out))); show(!ok ? 0 : cb ? 2 : 1) }
}
