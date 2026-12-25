import '@fontsource-variable/estedad/wght.css'
import './style.css'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import Lenis from 'lenis'
import { C, fa, money, fill, label, rangeFree } from './fa'
import { S, on, h, cabin, nights, type Cabin } from './state'
import { film, ext, frameURL, frameAt, kindNow, still, steps } from './film'
import { bar, dateDialog } from './bar'
import { flow, priceBox } from './flow'
import { plan } from './plan'
import { sound } from './sound'
import { player } from './player'
gsap.registerPlugin(ScrollTrigger); gsap.ticker.lagSmoothing(0); history.scrollRestoration = 'manual'
const app = document.getElementById('app')!, base = import.meta.env.BASE_URL, P = C.cabinPage, calm = still()
const lenis = calm ? null : new Lenis({ lerp: 0.12 }); if (lenis) { lenis.on('scroll', ScrollTrigger.update); gsap.ticker.add(t => lenis.raf(t * 1000)) }
const go = (y: number, now = false) => lenis && !now ? lenis.scrollTo(y, { duration: 1.6, easing: t => 1 - Math.pow(2, -10 * t) }) : lenis ? lenis.scrollTo(y, { immediate: true, force: true }) : scrollTo(0, y)

const openFlow = flow(), openDates = dateDialog()
const cabImg = (id: string, i: number) => `${base}cabins/${id}-${i}`
const vis = (c: Cabin, i: number, cls = '', eager = false) => `<picture><source type="image/avif" media="(max-width: 760px)" srcset="${cabImg(c.id, i)}-m.avif"><source type="image/avif" srcset="${cabImg(c.id, i)}.avif"><img src="${cabImg(c.id, i)}.webp" width="1600" height="900" alt="${c.alts[i - 1]}" class="${cls}" decoding="async" ${eager ? '' : 'loading="lazy"'}></picture>`

/* ---------- home ---------- */
const jump = () => { go(F.el.offsetTop + F.el.offsetHeight - innerHeight); setTimeout(() => B.querySelector<HTMLElement>('button')?.focus({ preventScroll: true }), calm ? 60 : 1700) }
const watch = player(on => F.hold(on), () => go(F.el.offsetTop + F.el.offsetHeight - innerHeight, true))   // the video ends where the scrolled film ends, beside the fire
const F = film(jump, () => watch()), B = bar(() => { showResults(); go(document.getElementById('cabins')!.offsetTop - 20) }, () => openDates())
const skip = h(`<a class="skipfilm" href="#cabins">${C.skip}</a>`)
const home = h(`<main id="main"></main>`); const top = h(`<header class="top"><a class="logo" href="#">${C.brand}</a><nav aria-label="${C.nav.main}"><a href="#cabins">${C.nav.cabins}</a><a href="#day">${C.nav.day}</a><a href="#info">${C.nav.info}</a></nav><button type="button" class="res-b">${C.nav.book}</button></header>`); top.querySelector('.res-b')!.addEventListener('click', () => openFlow(S.cabin ?? undefined))
const intro = h(`<section class="intro" aria-label="${C.brand}"><p>${C.intro.split(' ').map(w => `<span>${w}</span>`).join(' ')}</p></section>`)
F.el.querySelector('.welcome')!.append(B)
const cabins = h(`<section id="cabins" class="cabins" aria-labelledby="cab-t"><div class="lead"><h2 id="cab-t">${steps(C.cabinsLines)}</h2><p class="res" role="status" aria-live="polite"></p></div>${C.cabins.map((c, i) => `
  <article class="cab c${i}" data-id="${c.id}"><a class="shot" href="#/cabin/${c.id}" aria-label="${P.view} ${c.name}">${vis(c, 1)}</a><div class="txt"><h3>${c.name}</h3><p class="line">${c.line}</p><dl class="spec"><div><dt>${P.guests}</dt><dd>${fill(P.upTo, { n: c.guests })}</dd></div><div><dt>${P.size}</dt><dd>${fa(c.area)} ${P.metres}</dd></div><div><dt>${P.price} <i>${C.sample}</i></dt><dd>${money(c.price)} ${P.toman}</dd></div></dl><p class="av"></p><a class="more" href="#/cabin/${c.id}">${P.view}</a></div></article>`).join('')}</section>`)
const DAY = [['#DDE2D2', '#13201A'], ['#F1E8DA', '#13201A'], ['#CBD6BB', '#13201A'], ['#6E4425', '#F1E8DA'], ['#13201A', '#EBD9BC']]
const day = h(`<section id="day" class="day" aria-labelledby="day-t"><div class="pin"><div class="track"><h2 id="day-t">${steps(C.day.lines)}</h2>${C.day.moments.map((m, i) => `<article class="mo m${i}"><figure><img alt="" loading="lazy" decoding="async" data-t="${m.t ?? 0}" data-img="${m.img}"></figure><div><p class="hr">${m.time}</p><h3>${m.title}</h3><p>${m.text}</p></div></article>`).join('')}</div></div></section>`)
const info = h(`<section id="info" class="info" aria-labelledby="info-t"><h2 id="info-t">${C.info.title}</h2><div>${C.info.items.map((x, i) => `<div class="acc"><h3><button type="button" aria-expanded="false" aria-controls="acc${i}" id="acb${i}">${x.q}<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M12 5v14"/></svg></button></h3><div class="pan" id="acc${i}" role="region" aria-labelledby="acb${i}" inert><div><p>${x.a}</p></div></div></div>`).join('')}<p class="smp"><i>${C.sample}</i> ${P.sampleNote}</p></div></section>`)
const end = h(`<section class="end" aria-labelledby="end-t"><img alt="${C.closing.alt}" loading="lazy" decoding="async"><div><h2 id="end-t">${steps(C.closing.lines)}</h2><button type="button" class="btn">${C.closing.button}</button></div></section>`)
home.append(F.el, intro, cabins, day, info, end); const foot = h(`<footer class="foot"><p class="word" aria-hidden="true">${C.brand}</p><nav aria-label="${C.brand}"><a href="#cabins">${C.nav.cabins}</a><a href="#day">${C.nav.day}</a><a href="#info">${C.nav.info}</a></nav><p>${C.footer}</p></footer>`), page = h(`<div id="page" hidden></div>`)
app.append(h(`<a class="sr" href="#cabins">${C.nav.main}</a>`), top, skip, home, page, foot, sound(() => F.progress.value, () => !!page.hidden === false || scrollY > F.el.offsetHeight - innerHeight * 0.5))

skip.addEventListener('click', e => { e.preventDefault(); jump() }); end.querySelector('button')!.addEventListener('click', () => openFlow())
document.addEventListener('click', e => { const a = (e.target as HTMLElement).closest<HTMLAnchorElement>('a[href^="#"]'); if (!a || a === skip || a.getAttribute('href')!.startsWith('#/')) return; e.preventDefault(); const id = a.getAttribute('href')!.slice(1), to = () => { const t = id ? document.getElementById(id) : null; go(t ? t.offsetTop : 0); t?.querySelector<HTMLElement>('h2')?.setAttribute('tabindex', '-1'); t?.querySelector<HTMLElement>('h2')?.focus({ preventScroll: true }) }; if (!page.hidden) { location.hash = ''; setTimeout(to, 60) } else to() })
info.addEventListener('click', e => { const b = (e.target as HTMLElement).closest('button'); if (!b) return; const o = b.getAttribute('aria-expanded') !== 'true'; info.querySelectorAll('button').forEach(x => { const v = x === b && o; x.setAttribute('aria-expanded', String(v)); const p = document.getElementById(x.getAttribute('aria-controls')!)!; p.classList.toggle('open', v); p.inert = !v }); setTimeout(() => ScrollTrigger.refresh(), 520) })
function showResults() {
  const n = nights(); cabins.querySelector('.res')!.textContent = n ? fill(C.booking.results, { n, g: S.guests }) : ''
  C.cabins.forEach(c => { const el = cabins.querySelector(`[data-id="${c.id}"]`)!, small = c.guests < S.guests, ok = n && !small && rangeFree(c.id, S.in!, S.out!); el.querySelector('.av')!.textContent = !n ? '' : small ? fill(C.booking.tooMany, { g: S.guests }) : ok ? C.booking.free : C.booking.taken; el.classList.toggle('dim', !!n && !ok) })
}
on(showResults)
const setFrames = async () => { const e = await ext(), k = kindNow(); day.querySelectorAll<HTMLImageElement>('img').forEach(m => { m.src = m.dataset.img ? `${base}cabins/${m.dataset.img}${k === 'mobile' ? '-m' : ''}.${e}` : frameURL(k, Math.round(frameAt(k, +m.dataset.t!)), e) }); end.querySelector('img')!.src = `${base}cabins/night${k === 'mobile' ? '-m' : ''}.${e}` }

/* ---------- cabin page ---------- */
let back = 0
function cabinPage(c: Cabin) {
  page.innerHTML = `<main class="cp"><div class="hero">${vis(c, 1, 'shared', true)}<div class="ht"><a class="lnk" href="#cabins">${P.back}</a><h1 tabindex="-1">${c.name}</h1></div></div>
  <div class="cols"><div class="body"><p class="story">${c.story}</p><p class="meta"><span>${fill(P.upTo, { n: c.guests })}</span><span>${fa(c.area)} ${P.metres}</span><span>${c.beds}</span></p>
  <section aria-label="${P.gallery}" class="gal">${[2, 3].map(i => `<figure>${vis(c, i)}</figure>`).join('')}</section>
  <section><h2>${P.plan}</h2><div class="plans">${plan(c)}</div></section>
  <section><h2>${P.amenities}</h2><ul class="am">${c.amenities.map(a => `<li>${a}</li>`).join('')}</ul></section>
  <section><h2>${P.rules} <i>${C.sample}</i></h2><ul class="ru">${C.rules.map(a => `<li>${a}</li>`).join('')}</ul></section></div>
  <aside aria-label="${P.summary}"><div class="card"><h2>${P.summary}</h2><button type="button" class="f" data-dates><span>${C.booking.checkin}، ${C.booking.checkout}</span><b></b></button><div class="ps" aria-live="polite"></div><button type="button" class="btn" data-go>${P.book}</button></div></aside></div>
  <div class="stick"><div class="ps2"></div><button type="button" class="btn" data-go>${P.book}</button></div></main>`
  const upd = () => { if (page.hidden) return; const n = nights(); page.querySelector('[data-dates] b')!.textContent = S.in && S.out ? `${label(S.in)} تا ${label(S.out)}` : P.choose; page.querySelector('.ps')!.innerHTML = priceBox(); page.querySelector('.ps2')!.innerHTML = n ? `<b>${money(c.price * n + C.cleaningFee)}</b> ${P.toman} <i>${C.sample}</i>` : `<b>${money(c.price)}</b> ${P.perNight} <i>${C.sample}</i>` }
  S.cabin = c.id; page.hidden = false; upd(); off?.(); off = on(upd); page.querySelector('[data-dates]')!.addEventListener('click', () => openDates(() => c.id)); page.querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', () => openFlow(c.id)))
}
let off: (() => void) | undefined, was: string | null = null
function route(first = false) {
  const id = location.hash.match(/^#\/cabin\/(\w+)/)?.[1] ?? null, c = cabin(id); if (!first && (c?.id ?? null) === was) return
  const from = was, card = (x: string | null) => x ? cabins.querySelector<HTMLElement>(`[data-id="${x}"] img`) : null
  const swap = () => {
    if (c) { if (!was) back = scrollY; was = c.id; cabinPage(c); top.classList.remove('hush', 'solid'); home.hidden = true; skip.hidden = true; page.hidden = false; document.title = `${c.name} | ${C.brand}`; go(0, true); lenis?.resize() }
    else { was = null; off?.(); off = undefined; page.hidden = true; page.innerHTML = ''; home.hidden = false; skip.hidden = false; S.cabin = null; document.title = C.meta.title; ScrollTrigger.refresh(); lenis?.resize(); go(back, true) }
  }
  const a = c ? card(c.id) : page.querySelector<HTMLElement>('.shared'); if (!first && 'startViewTransition' in document && !calm && a) {
    a.style.viewTransitionName = 'cabin'; const v = (document as any).startViewTransition(async () => { a.style.viewTransitionName = ''; swap(); const b = c ? page.querySelector<HTMLImageElement>('.shared') : card(from) as HTMLImageElement; if (b) { b.loading = 'eager'; b.style.viewTransitionName = 'cabin'; await Promise.race([b.decode().catch(() => {}), new Promise(r => setTimeout(r, 400))]) } })
    v.finished.then(() => { document.querySelectorAll<HTMLElement>('[style*="view-transition-name"]').forEach(x => { x.style.viewTransitionName = '' }); page.querySelector<HTMLElement>('h1')?.focus({ preventScroll: true }) })
  } else if (c || !first) { swap(); if (!first) page.querySelector<HTMLElement>('h1')?.focus({ preventScroll: true }) }
}
addEventListener('hashchange', () => route())

/* ---------- motion ---------- */
F.mount(); setFrames(); let kind = kindNow(); addEventListener('resize', () => { if (kind !== kindNow()) { kind = kindNow(); setFrames() } })
F.onProgress(p => { skip.classList.toggle('gone', p > 0.9); top.classList.toggle('hush', p > 0.03 && p < 0.985 && page.hidden && scrollY < F.el.offsetHeight - innerHeight); B.toggleAttribute('inert', !(p > 0.925)); B.classList.toggle('up', p > 0.925) })
ScrollTrigger.create({ trigger: intro, start: 'top 60', endTrigger: end, end: 'top 60', onToggle: s => top.classList.toggle('solid', s.isActive) })
if (!calm) document.querySelectorAll<HTMLElement>('.cab .shot, .mo figure').forEach(x => { gsap.fromTo(x, { clipPath: 'inset(0% 0% 100% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.5, ease: 'expo.out', scrollTrigger: { trigger: x, start: 'top 82%' } }); gsap.fromTo(x.querySelector('img'), { scale: 1.12 }, { scale: 1, duration: 2, ease: 'expo.out', scrollTrigger: { trigger: x, start: 'top 82%' } }) })
if (!calm) document.querySelectorAll<HTMLElement>('.cab .txt, .lead, .end > div').forEach(x => { const t = gsap.from(x, { y: 34, opacity: 0, duration: 1.3, ease: 'expo.out', scrollTrigger: { trigger: x, start: 'top 88%' } }); x.addEventListener('focusin', () => t.progress(1), { once: true }) })   // opacity only: hidden parts must stay reachable by keyboard
if (!calm) gsap.fromTo(intro.querySelectorAll('span'), { opacity: .22 }, { opacity: 1, stagger: .1, ease: 'none', scrollTrigger: { trigger: intro.querySelector('p'), start: 'top 78%', end: 'bottom 52%', scrub: .6 } })
addEventListener('scroll', () => { if (!page.hidden) top.classList.toggle('solid', scrollY > innerHeight * .88 - 70) }, { passive: true })
const paint = (i: number) => { const [b, f] = DAY[i]; document.body.style.setProperty('--bg', b); document.body.style.setProperty('--ink', f) }, plain = () => { document.body.style.removeProperty('--bg'); document.body.style.removeProperty('--ink') }
const mm = gsap.matchMedia(), moments = [...day.querySelectorAll<HTMLElement>('.mo')], strip = '(min-width: 761px) and (min-height: 520px) and (prefers-reduced-motion: no-preference)'
mm.add(strip, () => {   // wide screens: the day passes sideways, morning to night, while the page is held still
  const track = day.querySelector<HTMLElement>('.track')!, dist = () => Math.max(0, track.scrollWidth - innerWidth); let now = -1
  day.classList.add('strip'); const size = () => { day.style.height = `${dist() + innerHeight}px` }; size(); ScrollTrigger.addEventListener('refreshInit', size)
  gsap.fromTo(track, { x: 0 }, { x: dist, ease: 'none', scrollTrigger: { trigger: day, start: 'top top', end: 'bottom bottom', scrub: true, invalidateOnRefresh: true } })
  ScrollTrigger.create({ trigger: day, start: 'top 45%', end: 'bottom 45%', onLeave: () => { now = -1; plain() }, onLeaveBack: () => { now = -1; plain() }, onUpdate: () => { let b = 0, d = 1e9; moments.forEach((m, i) => { const q = m.getBoundingClientRect(), v = Math.abs((q.left + q.right) / 2 - innerWidth * .5); if (v < d) { d = v; b = i } }); if (b !== now) paint(now = b) } })
  return () => { ScrollTrigger.removeEventListener('refreshInit', size); day.classList.remove('strip'); day.style.height = ''; gsap.set(track, { clearProps: 'transform' }); plain() }
})
mm.add(`not all and ${strip}`, () => { moments.forEach((m, i) => ScrollTrigger.create({ trigger: m, start: 'top 55%', end: 'bottom 55%', onToggle: s => { if (s.isActive) paint(i) }, onLeave: () => { if (i === 4) plain() }, onLeaveBack: () => { if (i === 0) plain() } })) })
route(true); (window as any).__film = F
