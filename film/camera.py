"""The flight. One unbroken path, arc-length timed. Pure numpy, so forest.py can keep it clear."""
import numpy as np, math
def _cr(P, n=60):
    """Centripetal Catmull-Rom through P, densely sampled, plus the sample index of every control point."""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []; idx = [0]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; t0 = 0; t1 = t0 + np.linalg.norm(b - a) ** .5; t2 = t1 + np.linalg.norm(c - b) ** .5; t3 = t2 + np.linalg.norm(d - c) ** .5
        t = np.linspace(t1, t2, n, endpoint=False)[:, None]
        A1 = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b; A2 = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c; A3 = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
        B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3; o.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2); idx.append(idx[-1] + n)
    return np.vstack([np.vstack(o), P[-1:]]), idx
def _pchip(x, y, q):
    x, y = np.array(x, float), np.array(y, float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1): m[i] = 0 if d[i - 1] * d[i] <= 0 else 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i])
    k = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1); s = (q - x[k]) / h[k]
    return (1 + 2 * s) * (1 - s) ** 2 * y[k] + s * (1 - s) ** 2 * h[k] * m[k] + s * s * (3 - 2 * s) * y[k + 1] + s * s * (s - 1) * h[k] * m[k + 1]
def _smooth(a, s):
    r = int(s * 3); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); p = np.concatenate([2 * a[0] - a[r:0:-1], a, 2 * a[-1] - a[-2:-r - 2:-1]]); return np.convolve(p, k, "valid")
ring = lambda deg, R, z: (R * math.sin(math.radians(deg)), -R * math.cos(math.radians(deg)), z)
CFG = {
 "desktop": dict(N=240, res=(1920, 1080),
   P=[(-17, -57.5, 14), (-13.5, -45.5, 12.2), (-8, -33.5, 10), (-.5, -24.6, 8.3), ring(24, 21, 7.4), ring(60, 21.4, 6.6), ring(95, 21.8, 6.4), ring(130, 21.8, 7.8), ring(165, 22, 9.4), ring(200, 22, 9.8), ring(235, 21.6, 8.6), ring(270, 20.8, 7.0), ring(305, 19.2, 5.7), ring(337, 16.6, 5.0), (.2, -14.6, 4.1), (1.0, -10.6, 2.75), (.62, -7.2, 2.18), (.55, -4.5, 2.10), (.36, -2.6, 2.05), (-.25, -.7, 1.98), (-.95, 1.0, 1.92), (-1.25, 2.2, 1.88)],
   key=[(0, 0), (4, .195), (13, .690), (17, .888), (21, 1.)],
   look=[(0, (13.5, 2, 9.5)), (.08, (9.5, 0, 7.2)), (.18, (2.2, 0, 5.4)), (.26, (0, 0, 5.4)), (.62, (0, 0, 5.3)), (.74, (.5, -4.5, 2.8)), (.82, (.5, 0, 2.05))],
   yaw_end=[(.865, 0), (.905, 26), (.95, 92), (1., 149)], pitch_end=-2.5, lens=[(0, 35), (.12, 35), (.22, 29.5), (.66, 29.5), (.80, 33), (.94, 28), (1, 28)], clear=1.5),
 "mobile": dict(N=150, res=(900, 1600),
   P=[(-13, -58.5, 14), (-10.5, -46, 12.2), (-6.5, -34, 10), (0, -26, 8.6), ring(24, 22, 7.6), ring(60, 21.4, 6.8), ring(95, 21.2, 6.6), ring(130, 21.6, 8), ring(165, 22, 9.6), ring(200, 22, 9.8), ring(235, 21.6, 8.6), ring(270, 20.6, 7.2), ring(305, 19.4, 6.0), ring(337, 17.6, 5.2), (.3, -15, 4.2), (1.0, -10.8, 2.8), (.62, -7.2, 2.18), (.55, -4.5, 2.10), (.30, -2.6, 2.05), (-.4, -.7, 2.0), (-1.25, 1.1, 1.95), (-1.75, 2.45, 1.92)],
   key=[(0, 0), (4, .195), (13, .675), (17, .885), (21, 1.)],
   look=[(0, (0, 0, 9.2)), (.08, (0, 0, 7.4)), (.18, (0, 0, 5.4)), (.26, (0, 0, 4.4)), (.62, (0, 0, 4.3)), (.72, (.5, -4.5, 2.9)), (.82, (.5, 0, 2.1))],
   yaw_end=[(.865, 0), (.905, 26), (.95, 90), (1., 144)], pitch_end=-3., lens=[(0, 30), (.8, 30), (.94, 21), (1, 21)], clear=1.5)}
def track(kind, N=None, M=1440):
    """-> positions, yaw, pitch (deg), lens, focus distance, sampled at N frames, t = f/(N-1). yaw 0 looks +Y, positive turns to +X."""
    c = CFG[kind]; N = N or c["N"]; S, ix = _cr(c["P"]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]); T = np.linspace(0, 1, M + 1)
    s = _pchip([k[1] for k in c["key"]], [L[ix[k[0]]] for k in c["key"]], T); s = np.clip(_smooth(s, M * .012), 0, L[-1]); s[-1] = L[-1]
    X = np.stack([_smooth(np.interp(s, L, S[:, i]), M * .004) for i in range(3)], 1)
    tg = np.stack([_pchip([k[0] for k in c["look"]], [k[1][i] for k in c["look"]], np.minimum(T, c["look"][-1][0])) for i in range(3)], 1); d = tg - X
    yaw = np.degrees(np.unwrap(np.arctan2(d[:, 0], d[:, 1]))); pit = np.degrees(np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1])))
    e = c["yaw_end"]; base = 360 * np.round(yaw[int(M * .84)] / 360); ye = _pchip([k[0] for k in e], [k[1] for k in e], np.clip(T, e[0][0], 1)) + base; w = np.clip((T - .80) / .06, 0, 1); w = w * w * (3 - 2 * w)
    yaw = yaw * (1 - w) + ye * w; pit = pit * (1 - w) + c["pitch_end"] * w; yaw, pit = _smooth(yaw, M * .010), _smooth(pit, M * .012)
    lens = _smooth(np.interp(T, [k[0] for k in c["lens"]], [k[1] for k in c["lens"]]), M * .02)
    foc = np.where(T < .84, np.linalg.norm(X - np.array([0, -3., 3]), axis=1), 5.); foc = _smooth(np.minimum(foc, 1e3), M * .02)
    q = np.linspace(0, 1, N); f = lambda a: np.interp(q, T, a); return np.stack([f(X[:, i]) for i in range(3)], 1), f(yaw), f(pit), f(lens), f(foc)
def add_camera(kind, sc, N=None):
    import bpy
    c = CFG[kind]; X, Y, P, Ln, Fo = track(kind, N); cam = bpy.data.cameras.new("cam_" + kind); o = bpy.data.objects.new("cam_" + kind, cam); sc.collection.objects.link(o)
    cam.sensor_width = 36; cam.sensor_height = 24; cam.sensor_fit = "AUTO"; cam.clip_start = .03; cam.clip_end = 20000; cam.dof.use_dof = True; cam.dof.aperture_fstop = 4.5; o.rotation_mode = "XYZ"
    for i in range(len(X)):
        o.location = X[i]; o.rotation_euler = (math.radians(90 + P[i]), 0, -math.radians(Y[i])); cam.lens = Ln[i]; cam.dof.focus_distance = Fo[i]
        o.keyframe_insert("location", frame=i); o.keyframe_insert("rotation_euler", frame=i); cam.keyframe_insert("lens", frame=i); cam.dof.keyframe_insert("focus_distance", frame=i)
    for a in (o.animation_data.action, cam.animation_data.action):
        for fc in a.fcurves:
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
    return o
if __name__ == "__main__":
    for k in CFG:
        X, Y, P, L, F = track(k); v = np.linalg.norm(np.diff(X, axis=0), axis=1) * (len(X) - 1)
        print(k, "speed m/unit", [int(x) for x in v[::len(v) // 16]], "max yaw step", np.abs(np.diff(Y)).max().round(2), "max pitch step", np.abs(np.diff(P)).max().round(2))
        for t in (0, .1, .18, .3, .45, .6, .68, .75, .86, .9, .95, 1): i = round(t * (len(X) - 1)); print("  t%.2f" % t, X[i].round(1), "yaw %.0f pitch %.1f lens %.0f R %.1f" % (Y[i], P[i], L[i], math.hypot(X[i][0], X[i][1])))
