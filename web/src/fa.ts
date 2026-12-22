import data from './content.fa.json'
export const C = data
export const fa = (v: string | number) => String(v).replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[+d])
export const en = (v: string) => v.replace(/[۰-۹]/g, d => String('۰۱۲۳۴۵۶۷۸۹'.indexOf(d))).replace(/[٠-٩]/g, d => String('٠١٢٣٤٥٦٧٨٩'.indexOf(d)))
export const money = (n: number) => fa(n.toString().replace(/\B(?=(\d{3})+$)/g, '٬'))
export const fill = (s: string, o: Record<string, string | number>) => s.replace(/\{(\w+)\}/g, (_, k) => fa(o[k]))

/* Jalali <-> Gregorian through a day number (Borkowski's algorithm). A "day" is an integer Julian day, so there is no timezone trouble. */
const div = (a: number, b: number) => Math.trunc(a / b), mod = (a: number, b: number) => a - div(a, b) * b
const BR = [-61, 9, 38, 199, 426, 686, 756, 818, 1111, 1181, 1210, 1635, 2060, 2097, 2192, 2262, 2324, 2394, 2456, 3178]
function cal(jy: number) {
  const gy = jy + 621; let lj = -14, jp = BR[0], jm = 0, jump = 0
  for (let i = 1; i < BR.length; i++) { jm = BR[i]; jump = jm - jp; if (jy < jm) break; lj += div(jump, 33) * 8 + div(mod(jump, 33), 4); jp = jm }
  let n = jy - jp; lj += div(n, 33) * 8 + div(mod(n, 33) + 3, 4); if (mod(jump, 33) === 4 && jump - n === 4) lj++
  const lg = div(gy, 4) - div((div(gy, 100) + 1) * 3, 4) - 150, march = 20 + lj - lg
  if (jump - n < 6) n = n - jump + div(jump + 4, 33) * 33
  let leap = mod(mod(n + 1, 33) - 1, 4); if (leap === -1) leap = 4
  return { leap, gy, march }
}
const g2d = (y: number, m: number, d: number) => { const x = div((y + div(m - 8, 6) + 100100) * 1461, 4) + div(153 * mod(m + 9, 12) + 2, 5) + d - 34840408; return x - div(div(y + 100100 + div(m - 8, 6), 100) * 3, 4) + 752 }
export const j2d = (y: number, m: number, d: number) => { const r = cal(y); return g2d(r.gy, 3, r.march) + (m - 1) * 31 - div(m, 7) * (m - 7) + d - 1 }
export function d2j(jd: number) {
  let j = 4 * jd + 139361631; j += div(div(4 * jd + 183187720, 146097) * 3, 4) * 4 - 3908; const i = div(mod(j, 1461), 4) * 5 + 308, gm = mod(div(i, 153), 12) + 1, gy = div(j, 1461) - 100100 + div(8 - gm, 6)
  let y = gy - 621; const r = cal(y); let k = jd - g2d(gy, 3, r.march)
  if (k >= 0) { if (k <= 185) return { y, m: 1 + div(k, 31), d: mod(k, 31) + 1 }; k -= 186 } else { y--; k += 179; if (r.leap === 1) k++ }
  return { y, m: 7 + div(k, 30), d: mod(k, 30) + 1 }
}
export const today = () => { const t = new Date(); return g2d(t.getFullYear(), t.getMonth() + 1, t.getDate()) }
export const monthLen = (y: number, m: number) => (m === 12 ? j2d(y + 1, 1, 1) : j2d(y, m + 1, 1)) - j2d(y, m, 1)
export const MONTHS = ['فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور', 'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند']
export const WD = ['شنبه', 'یکشنبه', 'دوشنبه', 'سه‌شنبه', 'چهارشنبه', 'پنجشنبه', 'جمعه']
export const weekday = (jd: number) => mod(jd + 2, 7)            // 0 = Saturday
export const label = (jd: number) => { const j = d2j(jd); return `${fa(j.d)} ${MONTHS[j.m - 1]}` }
export const longLabel = (jd: number) => { const j = d2j(jd); return `${WD[weekday(jd)]} ${fa(j.d)} ${MONTHS[j.m - 1]} ${fa(j.y)}` }

/* Sample availability: a fixed pattern per cabin, clearly labelled as sample data in the page. */
export const taken = (cabin: string, jd: number) => { const s = cabin.charCodeAt(0) * 7 + cabin.charCodeAt(1); const w = Math.floor((jd + s) / 5); return ((w * 2654435761) >>> 0) % 7 === 0 }
export const rangeFree = (cabin: string, a: number, b: number) => { for (let d = a; d < b; d++) if (taken(cabin, d)) return false; return true }
