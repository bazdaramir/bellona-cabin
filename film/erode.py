"""Water erosion for the far ranges: thousands of drops run down a height map, cut gullies and drop their load. Cached in film/build."""
import os, numpy as np, hashlib, time
from lib import ROOT

def drops(H, n, steps=70, seed=1, inertia=.06, cap=5., mins=.012, ero=.32, dep=.22, evap=.018, grav=6., batch=30000, lim=1.):
    S = H.shape[0]; H = H.ravel().astype(np.float64); rg = np.random.default_rng(seed); W0 = H.copy()
    for _ in range(max(1, n // batch)):
        x, y = rg.uniform(1, S - 3, (2, batch)); dx = np.zeros(batch); dy = np.zeros(batch); v = np.ones(batch); w = np.ones(batch); s = np.zeros(batch)
        for _ in range(steps):
            i, j = x.astype(int), y.astype(int); u, t = x - i, y - j; k = j * S + i; a, b, c, d = H[k], H[k + 1], H[k + S], H[k + S + 1]
            gx = (b - a) * (1 - t) + (d - c) * t; gy = (c - a) * (1 - u) + (d - b) * u; h = a * (1 - u) * (1 - t) + b * u * (1 - t) + c * (1 - u) * t + d * u * t
            dx = dx * inertia - gx * (1 - inertia); dy = dy * inertia - gy * (1 - inertia); L = np.hypot(dx, dy) + 1e-9; dx /= L; dy /= L; x2 = np.clip(x + dx, 1, S - 3); y2 = np.clip(y + dy, 1, S - 3)
            i2, j2 = x2.astype(int), y2.astype(int); u2, t2 = x2 - i2, y2 - j2; k2 = j2 * S + i2; h2 = H[k2] * (1 - u2) * (1 - t2) + H[k2 + 1] * u2 * (1 - t2) + H[k2 + S] * (1 - u2) * t2 + H[k2 + S + 1] * u2 * t2; dh = h2 - h
            C = np.maximum(-dh, mins) * v * w * cap; up = dh > 0; q = np.where(up, np.minimum(dh, s), np.where(s > C, (s - C) * dep, -np.minimum((C - s) * ero, np.maximum(-dh, 0)))); s = s - q
            H += np.clip(np.bincount(np.concatenate([k, k + 1, k + S, k + S + 1]), np.concatenate([q * (1 - u) * (1 - t), q * u * (1 - t), q * (1 - u) * t, q * u * t]), H.size), -.10, .06)
            v = np.sqrt(np.clip(v * v - dh * grav, .01, 25)); w *= 1 - evap; x, y = x2, y2
        H = slide(H.reshape(S, S), lim, 2).ravel()
    return H.reshape(S, S), W0.reshape(S, S)

def blur(A, n):
    for _ in range(n): P = np.pad(A, 1, mode="edge"); A = (P[1:-1, 1:-1] * 4 + P[2:, 1:-1] + P[:-2, 1:-1] + P[1:-1, 2:] + P[1:-1, :-2]) / 8
    return A

def slide(H, lim, it):
    """Loose rock slides where a face is steeper than lim (rise over run, in cells)."""
    for _ in range(it):
        for ax in (0, 1):
            d = np.diff(H, axis=ax); e = np.sign(d) * np.maximum(np.abs(d) - lim, 0) * .25
            if ax: H[:, 1:] -= e; H[:, :-1] += e
            else: H[1:] -= e; H[:-1] += e
    return H

def carved(tag, fn, half, S=1024, n=600000, lim=1.15, seed=1):
    """Sampler (x, y) -> height, hollow (0..1, high in gullies) for the height function fn over a square of +-half metres."""
    key = hashlib.md5(open(__file__, "rb").read() + repr((tag, half, S, n, lim, seed, float(fn(np.array([half * .61]), np.array([half * .37]))[0]))).encode()).hexdigest()[:10]; p = os.path.join(ROOT, "film", "build", f"range_{key}.npz"); c = 2 * half / (S - 1)
    if os.path.exists(p): d = np.load(p); Z, G = d["Z"], d["G"]
    else:
        t0 = time.time(); g = np.linspace(-half, half, S); X, Y = np.meshgrid(g, g); H = slide(fn(X.ravel(), Y.ravel()).reshape(S, S) / c, lim * .62, 160); H, _ = drops(H, n, seed=seed, lim=lim); H = slide(H, lim, 4)
        hol = blur(H, 14) - H; G = np.clip(.5 + hol / (np.percentile(np.abs(hol), 90) + 1e-9) * .5, 0, 1); Z = H * c; np.savez(p, Z=Z.astype(np.float32), G=G.astype(np.float32)); print("CARVED", tag, round(time.time() - t0, 1), "s", flush=True)
    def f(x, y, A=Z):
        u = np.clip((x + half) / c, 0, S - 1.001); v = np.clip((y + half) / c, 0, S - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j
        return A[j, i] * (1 - u) * (1 - v) + A[j, i + 1] * u * (1 - v) + A[j + 1, i] * (1 - u) * v + A[j + 1, i + 1] * u * v
    return f, lambda x, y: f(x, y, G)
