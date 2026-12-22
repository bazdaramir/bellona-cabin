import { C } from './fa'
export type Cabin = (typeof C.cabins)[number]
type S = { in: number | null; out: number | null; guests: number; cabin: string | null; name: string; phone: string; email: string; note: string }
export const S: S = { in: null, out: null, guests: 2, cabin: null, name: '', phone: '', email: '', note: '' }
const subs = new Set<() => void>()
export const on = (f: () => void) => { subs.add(f); return () => { subs.delete(f) } }
export const set = (p: Partial<S>) => { Object.assign(S, p); subs.forEach(f => f()) }
export const nights = () => (S.in && S.out ? S.out - S.in : 0)
export const cabin = (id: string | null) => C.cabins.find(c => c.id === id)
export const price = (c: Cabin) => { const n = nights(); return { n, stay: c.price * n, clean: C.cleaningFee, total: c.price * n + C.cleaningFee } }
export const h = <T extends HTMLElement = HTMLElement>(html: string) => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild as T }
export const esc = (s: string) => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!)
