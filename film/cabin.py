"""The cabin, inside and out. build(cfg) is parametric so the three rentable cabins are real variations.
Axes: +Z up, front gable faces -Y (valley), +X is south (chimney), -X is north."""
from lib import *
import materials
HERO = dict(name="oak", W=7., D=9., FZ=.62, WH=2.85, RZ=8.1, EAVE=.75, OF=1.55, OB=.85, r=.150, storeys=2, seed=11, win_c=.55, win_w=2.7, win_z=(1.17, 3.02), door_c=-2.25, chim_y=-.25, deck=3.4, tone=1.)
MIST = dict(HERO, name="mist", W=5.2, D=6.2, WH=2.35, RZ=6.5, OF=1.3, storeys=1, seed=23, win_c=.62, win_w=2.0, win_z=(1.17, 2.62), door_c=-1.55, chim_y=.2, deck=2.6, tone=.8)
PEAK = dict(HERO, name="peak", W=8.4, D=11.2, WH=3.0, RZ=9.3, OF=1.9, storeys=2, seed=37, win_c=.7, win_w=3.4, win_z=(1.17, 3.15), door_c=-2.9, chim_y=-.6, deck=4.0, tone=.62)

def spans(a, b, cuts):
    s = [(a, b)]
    for c0, c1 in cuts: s = [q for x, y in s for q in ((x, min(y, c0)), (max(x, c1), y)) if q[1] - q[0] > .06]
    return s

def build(cfg, coll, interior=True):
    materials.build_all(cfg); C = cfg; W, D, FZ, WH, RZ, r = C["W"], C["D"], C["FZ"], C["WH"], C["RZ"], C["r"]; hw, hd = W / 2, D / 2
    rng = random.Random(C["seed"]); top = FZ + WH; sl = (RZ - top) / hw; ang = math.atan(sl); ex = hw + C["EAVE"]
    roof = lambda x: RZ - sl * abs(x)                      # underside of the roof boards
    y0, y1 = -hd - C["OF"], hd + C["OB"]; cy = C["chim_y"]; h = r * 1.86
    out = {}; J = lambda s: rng.gauss(0, s)
    wins = {"F": [(C["win_c"] - C["win_w"] / 2, C["win_c"] + C["win_w"] / 2, *C["win_z"])], "B": [(-.75, .75, 1.6, 2.85)] if W > 6 else [(-.6, .6, 1.55, 2.6)],
            "L": [(-D * .28 - .65, -D * .28 + .65, 1.55, 2.8), (D * .22 - .6, D * .22 + .6, 1.55, 2.8)], "R": [(D * .29 - .6, D * .29 + .6, 1.55, 2.8)]}
    door = (C["door_c"] - .48, C["door_c"] + .48, FZ - .05, FZ + 2.08)
    if W < 6: wins["L"] = wins["L"][:1]
    for k in wins: wins[k] = [(a, b, z0, min(z1, top - .22)) for a, b, z0, z1 in wins[k]]
    for k in "LR": wins[k] = [(a, b, z0, min(z1, top - .24 * sl - .20)) for a, b, z0, z1 in wins[k]]   # the head trim stays under the slope of the roof
    # ---------- log walls: courses overlap at notched corners, side walls half a course higher
    b = MB(C["seed"])
    for side in "FBLR":
        lr = side in "LR"; L = D if lr else W; pos = {"F": -hd, "B": hd, "L": -hw, "R": hw}[side]; z = FZ - .12 + (h / 2 if lr else 0); ops = list(wins[side]) + ([door] if side == "F" else [])
        while z < top - (.36 if lr else .02):
            cuts = [(a, c) for a, c, z0, z1 in ops if z0 - r * .45 < z < z1 + r * .45]; lim = 9. if lr else max(.0, (top - z - r - .10) / sl); e0, e1 = min(.34 + J(.05), lim), min(.34 + J(.05), lim)
            for s0, s1 in spans(-L / 2 - e0, L / 2 + e1, cuts):
                rr = r * (1 + J(.045)); p = lambda t: (pos + J(.006), t, z + J(.004)) if lr else (t, pos + J(.006), z + J(.004))
                b.log(p(s0), p(s1), rr)
            z += h
        # chinking core
        zt = top - .24
        for s0, s1 in spans(-L / 2, L / 2, [(a, c) for a, c, *_ in ops]): 
            c = (s0 + s1) / 2; b.box((pos, c, (FZ + zt) / 2 - .1) if lr else (c, pos, (FZ + zt) / 2 - .1), (.15, s1 - s0, zt - FZ + .2) if lr else (s1 - s0, .15, zt - FZ + .2), mat="chink", bev=.001)
        for a, c, z0, z1 in ops:
            for q0, q1 in ((FZ - .2, z0), (z1, zt)):
                if q1 - q0 > .05: b.box((pos, (a + c) / 2, (q0 + q1) / 2) if lr else ((a + c) / 2, pos, (q0 + q1) / 2), (.15, c - a, q1 - q0) if lr else (c - a, .15, q1 - q0), mat="chink", bev=.001)
    b.obj("logs", coll)
    # ---------- gables: board and batten, with a loft window
    b = MB(C["seed"] + 1); gw = {"F": (-1.0, 1.0, top + .62, top + 2.35) if W > 6 else (-.62, .62, top + .55, top + 1.75), "B": (-.6, .6, top + .8, top + 2.0) if W > 6 else (-.45, .45, top + .6, top + 1.5)}
    for side, pos, sg in (("F", -hd, -1), ("B", hd, 1)):
        g = gw[side]
        for lay, dy in ((0, .05), (1, -.04)):
            x = -hw - .1 + (.09 if lay else 0)
            while x < hw + .1:
                w = .17 + rng.random() * .05; xc = x + w / 2; zt = roof(max(abs(x), abs(x + w))) + .02 if x * (x + w) > 0 else roof(max(abs(x), abs(x + w)))
                for z0, z1 in spans(top - (.02 if lay else .10), max(roof(xc) - .04, top), [(g[2], g[3])] if g[0] < xc < g[1] else []):
                    if z1 - z0 > .08: b.box((xc, pos + sg * dy, (z0 + z1) / 2), (w - .006, .028, z1 - z0), mat="board", jit=.0015, bev=.004)
                    if not lay and z1 - z0 > .25: b.box((x, pos + sg * .078, (z0 + min(z1, roof(x))) / 2), (.045, .022, max(.1, min(z1, roof(x)) - z0)), mat="board", jit=.002, bev=.003)
                x += w
        b.beam((-hw + .02, pos + sg * .10, top - .06), (hw - .02, pos + sg * .10, top - .06), .10, .22, "trim")
    # ---------- roof frame
    n = Vector((sl, 0, 1)).normalized(); chx = lambda y, x: x > hw - .12 and abs(y - cy) < .72
    pr = .085; ys = [y0 + .10 + i * (y1 - y0 - .2) / round((y1 - y0) / .78) for i in range(round((y1 - y0) / .78) + 1)]
    for y in ys:
        for sg in (-1, 1):
            if sg > 0 and abs(y - cy) < .62: continue
            a, c = Vector((.03 * sg, y, RZ - .11)), Vector((sg * (ex - .04), y, roof(ex - .04) - .11))
            b.beam(a, c, .085, .17, "trim", up=(sg * sl, 0, 1), jit=.0015)
    b.log((0, y0 + .02, RZ - .30), (0, y1 - .02, RZ - .30), .12, "log")
    for sg in (-1, 1):
        for t in ((.5,) if W < 6 else (.36, .70)):
            x = sg * hw * t; b.log((x, y0 + .02, roof(x) - .33), (x, y1 - .02, roof(x) - .33), .105, "log")
        b.log((sg * (hw - .04), y0 + .02, top - .24), (sg * (hw - .04), y1 - .02, top - .24), .125, "log")
    # porch truss and posts
    yp = y0 + .35
    for sg in (-1, 1):
        b.log((sg * (hw - .04), yp, FZ), (sg * (hw - .04), yp, top - .34), .125, "log")
        b.beam((sg * hw, yp, top - .95), (sg * (hw - .8), yp, top - .10), .10, .12, "trim")
        b.beam((sg * (hw - .15), yp, top + .1), (sg * .1, yp, RZ - .55), .11, .16, "trim", up=(sg * sl, 0, 1))
        b.beam((sg * hw * .48, yp, top + .05), (0, yp, RZ - 1.5), .09, .12, "trim", up=(0, 1, 0))
    b.log((-hw + .02, yp, top - .06), (hw - .02, yp, top - .06), .13, "log"); b.beam((0, yp, top), (0, yp, RZ - .4), .13, .13, "trim", up=(0, 1, 0))
    # sheathing boards (visible as ceiling and under the eaves)
    SL = math.hypot(ex, sl * ex)
    for sg in (-1, 1):
        s = 0.
        while s < SL - .02:
            w = .155 + rng.random() * .05; w = min(w, SL - s); x = (s + w / 2) / SL * ex; zc = roof(x) + .012
            for a, c in spans(y0, y1, [(cy - .50, cy + .50)] if sg > 0 and x > hw else []):
                j = [a] + sorted(a + (c - a) * q for q in ([.3 + rng.random() * .12, .68 + rng.random() * .1] if c - a > 5 else [])) + [c]
                for p, q in zip(j, j[1:]): b.box((sg * x, (p + q) / 2, zc), (w - .004, q - p - .004, .024), (0, sg * ang, 0), "board", bev=.003, jit=.0008)
            s += w
        # barge boards, fascia, gutter
        for y in (y0 - .015, y1 + .015): b.beam((0, y, RZ - .05), (sg * (ex + .02), y, roof(ex + .02) - .05), .035, .25, "trim", up=(sg * sl, 0, 1))
        gx, gz = sg * (ex + .075), roof(ex) - .035; R = .065
        def gut(u, v, gx=gx, gz=gz, sg=sg): a = math.pi * (1 + u); y = y0 - .03 + (y1 - y0 + .06) * v; return (gx + R * math.cos(a), y, gz + R * math.sin(a) - .035 * v + .006 * math.sin(v * 21))
        b.grid(gut, 10, 24, "gutter"); 
        for i in range(12): y = y0 + .3 + i * (y1 - y0 - .6) / 11; b.box((gx - sg * .02, y, gz - .0), (.15, .02, .008), mat="iron", bev=.001)
        q = [Vector((gx, y1 - .25, gz - .09)), Vector((gx, y1 - .25, gz - .22)), Vector((sg * (hw + .24), y1 - .45, gz - .75)), Vector((sg * (hw + .24), y1 - .45, .25))]
        for a, c in zip(q, q[1:]): b.log(a, c, .038, "gutter", "gutter", None, seg=12, bend=0, rough=0, taper=0)
    b.obj("frame", coll)
    # ---------- split shakes, three loose layers, individually set
    b = MB(C["seed"] + 2); ex_ = .235; rows = int(SL / ex_)
    for sg in (-1, 1):
        for i in range(rows + 1):
            s0 = SL + .05 - i * ex_; y = y0 - .05 - rng.random() * .1; off = J(.008)
            while y < y1 + .05:
                w = .10 + rng.random() * .13; L = .52 + J(.015); s = s0 - L / 2 + off + J(.012); x = s / SL * ex
                if x < .02: s = .02 * SL / ex; x = .02
                if not (sg > 0 and x > hw - .08 and abs(y + w / 2 - cy) < .47 + w * .3 and x < hw + .95):
                    th = .016 + rng.random() * .013; lift = .055 + th / 2
                    b.box(Vector((sg * x, y + w / 2, roof(x))) + Vector((sg * sl, 0, 1)).normalized() * lift, (L, w - .006 - rng.random() * .006, th), Matrix.Rotation(sg * ang, 3, "Y") @ Matrix.Rotation(-.045 * sg + J(.008), 3, "Y") @ Matrix.Rotation(J(.012), 3, "Z") @ Matrix.Rotation(J(.012), 3, "X"), "shake", bev=.004)
                y += w
    y = y0 - .05
    while y < y1:   # ridge caps
        for sg in (-1, 1): b.box((sg * .085, y + .16, RZ + .095 - .085 * sl * .9), (.24, .36, .022), (0, sg * ang, 0), "shake", jit=.012)
        y += .24
    b.obj("shakes", coll)
    # ---------- stone: chimney, footing, breast
    b = MB(C["seed"] + 3)
    def course(z0, z1, x0, x1, ya, yb, mat="stone", faces="XxYy", big=1.):
        """Lay stones around a rectangular pier; x0/x1/ya/yb may be functions of z."""
        z = z0; f = lambda q, z: q(z) if callable(q) else q
        while z < z1 - .03:
            hh = min((.13 + rng.random() * .17) * big, z1 - z); zc = z + hh / 2; X0, X1, Y0, Y1 = (f(q, zc) for q in (x0, x1, ya, yb))
            for k in faces:
                along = (Y0, Y1) if k in "Xx" else (X0, X1); t = along[0] - rng.random() * .1
                while t < along[1]:
                    w = min((.18 + rng.random() ** 1.6 * .46) * big, along[1] + .02 - t); w = max(w, .09); c = t + w / 2; dp = .17 + J(.012); o = J(.013) - .055
                    pos = {"X": (X1 + o, c, zc), "x": (X0 - o, c, zc), "Y": (c, Y1 + o, zc), "y": (c, Y0 - o, zc)}[k]
                    b.stone(pos, (dp, w - .012, hh - .012) if k in "Xx" else (w - .012, dp, hh - .012), (J(.02), J(.02), J(.02)), mat, rough=.045, sharp=10., n=5); t += w
            z += hh
        zc = (z0 + z1) / 2; n_ = max(1, int((z1 - z0) / .25))
        for i in range(n_):
            za, zb = z0 + (z1 - z0) * i / n_, z0 + (z1 - z0) * (i + 1) / n_; m = (za + zb) / 2; X0, X1, Y0, Y1 = (f(q, m) for q in (x0, x1, ya, yb))
            b.box(((X0 + X1) / 2, (Y0 + Y1) / 2, m), (X1 - X0 - .03, Y1 - Y0 - .03, zb - za + .002), mat="mortar", bev=.001)
    zs = top - .55; tp = lambda z: min(max((z - zs) / .9, 0), 1); bw = .82 if W > 6 else .65
    ztop = roof(hw) + (2.9 if W > 6 else 2.3); ztop = RZ + .5
    course(-.5, ztop, hw + .08, lambda z: hw + 1.02 - .22 * tp(z), lambda z: cy - bw + (bw - .46) * tp(z), lambda z: cy + bw - (bw - .46) * tp(z), faces="XYyx")
    b.box((hw + .44, cy, ztop + .05), (.98, 1.16, .10), mat="stone", strips=None, jit=.004); b.box((hw + .44, cy, ztop + .13), (.80, .96, .07), mat="mortar")
    for dy in (-.2, .2): b.log((hw + .44, cy + dy, ztop + .1), (hw + .44, cy + dy, ztop + .46), .12, "clay", "soot", None, bend=0, rough=.02, taper=.1)
    out["smoke"] = (hw + .44, cy, ztop + .45)
    course(-.55, FZ - .16, -hw - .02, hw + .02, -hd - .02, hd + .02, big=1.45)
    if interior:   # fireplace breast and firebox (opening faces -X)
        X0 = hw - .72; X1 = hw - .16; ow, oh = .60, .92; hb = FZ + 1.42; by0, by1 = cy - 1.12, cy + 1.12
        for a, c in ((by0, cy - ow), (cy + ow, by1)): course(FZ, FZ + oh, X0, X1, a, c, "firestone", "xYy")
        course(FZ + oh + .16, hb, X0, X1, by0, by1, "firestone", "xYy"); b.stone((X0 + .10, cy, FZ + oh + .07), (.34, ow * 2 + .5, .20), mat="firestone", n=6, rough=.03, sharp=9)
        course(hb + .12, roof(hw - .20) - .22, lambda z: X0 + .10 + .02 * (z - hb), X1, lambda z: cy - .92 + .16 * min(1, (z - hb) / 1.5), lambda z: cy + .92 - .16 * min(1, (z - hb) / 1.5), "firestone", "xYy")
        b.box((X1 - .02, cy, FZ + oh / 2), (.10, ow * 2 + .1, oh + .2), mat="soot"); b.box(((X0 + X1) / 2, cy, FZ + oh + .12), (X1 - X0 - .1, ow * 2, .05), mat="soot")
        y = by0 - .1
        while y < by1 + .1: w = .3 + rng.random() * .22; b.stone((X0 - .28, y + w / 2, FZ + .035), (.66, w - .012, .13), mat="firestone", rough=.025, sharp=9); y += w
        out["fire"] = (X0 + .28, cy, FZ + .30)
    b.obj("stonework", coll)
    # ---------- joinery
    b = MB(C["seed"] + 4); G = MB(5); sashes = []
    def window(side, op, leaves=1, bars=(1, 1), big=False):
        a, c, z0, z1 = op; gable = z0 > top
        P = {"F": (lambda t, d, z: (t, -hd - d, z)), "B": (lambda t, d, z: (t, hd + d, z)), "L": (lambda t, d, z: (-hw - d, t, z)), "R": (lambda t, d, z: (hw + d, t, z))}[side]; lr = side in "LR"
        S = lambda t, d, z: (d, t, z) if lr else (t, d, z); dep = .20 if gable else .40; mid = (a + c) / 2; wd = c - a; ht = z1 - z0
        def bx(t, d, z, st, sd, sz, mt="trim", **k): b.box(P(t, d, z), S(st, sd, sz), mat=mt, jit=.0012, **k)
        for t in (a + .02, c - .02): bx(t, 0, (z0 + z1) / 2, .05, dep, ht + .04)
        bx(mid, 0, z1 - .02, wd, dep, .05); bx(mid, .03, z0 + .015, wd + .02, dep + .12, .055)
        for sd in (1, -1):
            o = sd * (dep / 2 + .012)
            for t in (a - .045, c + .045): bx(t, o, (z0 + z1) / 2, .125, .032, ht + .12)
            bx(mid, o, z1 + .075, wd + .30, .036, .15); bx(mid, o, z0 - .06, wd + .26, .036, .11)
        lw = (wd - .10) / leaves; zc = (z0 + z1) / 2; sh = ht - .11
        for i in range(leaves):
            b_ = MB(rng.randrange(999)); g_ = MB(1); hinge_l = i == 0; t0 = a + .05 + i * lw; o = (t0 if hinge_l else t0 + lw); dd = -.02; q = lambda t: t - o if big else t
            tgt, tg = (b_, g_) if big else (b, G); LP = (lambda t, d, z: (t, -d, z)) if big else P
            def sx(t, d, z, st, sd, sz, **k): tgt.box(LP(q(t), d, z), S(st, sd, sz), mat="trim", bev=.007, **k)
            for t in (t0 + .035, t0 + lw - .035): sx(t, dd, zc, .068, .048, sh)
            for z, zh in ((z0 + .085, .09), (z1 - .085, .07)): sx(t0 + lw / 2, dd, z, lw - .13, .046, zh)
            for k in range(1, bars[0] + 1): sx(t0 + lw * k / (bars[0] + 1), dd, zc, .028, .034, sh - .1)
            for k in range(1, bars[1] + 1): sx(t0 + lw / 2, dd, z0 + .08 + (ht - .16) * k / (bars[1] + 1), lw - .12, .036, .028)
            tg.box(LP(q(t0 + lw / 2), dd, zc), S(lw - .1, .005, sh - .08), mat="glass", bev=.0005)
            if big:
                hz = t0 + lw - .035 if hinge_l else t0 + .035
                tgt.box(LP(q(hz), dd - .05, zc - .05), (.018, .05, .12), mat="iron", bev=.004)
                for bb, nm in ((b_, "sash"), (g_, "sashglass")): x = bb.obj(f"{nm}{i}", coll, loc=(o, -hd, 0)); x["side"] = -1 if hinge_l else 1; sashes.append(x)
    window("F", wins["F"][0], 2, (1, 2), True)
    window("F", gw["F"], 2, (0, 1)); window("B", gw["B"], 2, (0, 1)); window("B", wins["B"][0], 2, (0, 1))
    for s in "LR":
        for w in wins[s]: window(s, w, 2, (0, 1))
    # door: ledged planks, straps, ring
    a, c, z0, z1 = door; mid = (a + c) / 2
    for t in (a, c): b.box((t, -hd, (z0 + z1) / 2), (.08, .40, z1 - z0), mat="trim"); b.box((t + (-.05 if t == a else .05), -hd - .215, (z0 + z1) / 2 + .03), (.14, .035, z1 - z0 + .1), mat="trim")
    b.box((mid, -hd, z1), (c - a + .1, .40, .08), mat="trim"); b.box((mid, -hd - .22, z1 + .10), (c - a + .42, .04, .17), mat="trim"); b.box((mid, -hd - .02, FZ + .02), (c - a, .46, .05), mat="deck")
    b.box((mid, -hd - .025, (z0 + z1) / 2 + .03), (c - a - .07, .018, z1 - z0 - .08), mat="trim")   # backing, no daylight between the planks
    n_ = 6; pw = (c - a - .09) / n_
    for i in range(n_): b.box((a + .045 + pw * (i + .5), -hd - .06, (z0 + z1) / 2 + .03), (pw - .004, .045, z1 - z0 - .12), mat="trim", bev=.005, jit=.0008)
    for z in (FZ + .3, FZ + 1.75): b.box((mid - .06, -hd - .092, z), (c - a - .28, .008, .05), mat="iron", taper=.5)
    for z in (FZ + .95,): b.box((c - .13, -hd - .095, z), (.05, .012, .2), mat="iron"); b.log((c - .13, -hd - .15, z - .07), (c - .13, -hd - .15, z + .07), .011, "iron", "iron", None, 8, 0, .1)
    b.obj("joinery", coll); G.obj("glass", coll); out["sashes"] = sashes
    # ---------- deck: boards with gaps and nails, joists, posts, balustrade, steps
    b = MB(C["seed"] + 5); dw = hw + 1.15; ya, yb = -hd - .16, -hd - C["deck"]; y = ya
    while y > yb:
        w = .138 + J(.003); j = [-dw + J(.02), -dw * .33 + rng.choice((-.6, 0, .6)), dw * .35 + rng.choice((-.6, 0, .6)), dw + J(.02)]
        for p, q in zip(j, j[1:]): b.box(((p + q) / 2, y - w / 2, FZ - .018 + J(.0016)), (q - p - .005, w - .009, .036), (J(.004), J(.0005), J(.0012)), "deck", bev=.005)
        for i in range(int(2 * dw / .62) + 1):
            for d in (.035, w - .04): b.log((-dw + .08 + i * .62 + J(.006), y - d, FZ - .004), (-dw + .08 + i * .62, y - d, FZ + .0025), .0045, "iron", "iron", None, 6, 0, .1, 0, 0)
        y -= w
    for i in range(int(2 * dw / .62) + 1): x = -dw + .08 + i * .62; b.box((x, (ya + yb) / 2, FZ - .115), (.06, ya - yb - .06, .15), mat="trim")
    for y in (yb + .08, yb + 1.6): b.beam((-dw, y, FZ - .27), (dw, y, FZ - .27), .12, .16, "trim")
    b.box((0, yb + .0, FZ - .12), (2 * dw, .035, .2), mat="deck")
    for x in np.linspace(-dw + .15, dw - .15, 5):
        for y in (yb + .08, yb + 1.6): b.log((x, y, -1.6), (x, y, FZ - .34), .09, "log"); b.stone((x, y, -.12), (.42, .42, .3), mat="stone")
    st = (door[0] - .22, door[1] + .22)
    def rail(p, q):
        p, q = Vector(p), Vector(q); L = (q - p).length; n_ = max(1, round(L / 1.45))
        for i in range(n_ + 1): c = p.lerp(q, i / n_); b.box((c.x, c.y, FZ + .5), (.095, .095, 1.05), mat="trim", jit=.004); b.box((c.x, c.y, FZ + 1.045), (.13, .13, .03), mat="trim", jit=.004)
        up = Vector((0, 0, 1)); b.beam(p + up * (FZ + .96), q + up * (FZ + .96), .115, .042, "trim"); b.beam(p + up * (FZ + .86), q + up * (FZ + .86), .04, .08, "trim"); b.beam(p + up * (FZ + .12), q + up * (FZ + .12), .04, .08, "trim")
        m = int(L / .125)
        for i in range(1, m): c = p.lerp(q, i / m); b.box((c.x + J(.003), c.y + J(.003), FZ + .49), (.032, .032, .70), mat="trim", jit=.006, bev=.004)
    yr = yb + .07; rail((-dw + .06, yr, 0), (st[0], yr, 0)); rail((st[1], yr, 0), (dw - .06, yr, 0))
    for sg in (-1, 1): rail((sg * (dw - .06), yr, 0), (sg * (dw - .06), ya - .1, 0))
    for i in range(3):
        z = FZ - .19 * (i + 1)
        for k in range(2): b.box(((st[0] + st[1]) / 2, yb - .16 - i * .30 - k * .145 + .07, z - .02), (st[1] - st[0] + .06, .138, .042), mat="deck", jit=.003)
    for x in (st[0] + .03, st[1] - .03): b.beam((x, yb + .02, FZ - .17), (x, yb - 1.0, FZ - .86), .05, .24, "trim")
    b.obj("deck", coll); out["deck"] = (dw, ya, yb, st)
    # ---------- yard: stacked firewood under the eave, splitting block
    b = MB(C["seed"] + 6)
    def split(c, L, R, axis, roll):
        """A quarter-split billet: two clean faces, bark on the back."""
        n_ = 7; P = [(0, 0)] + [(R * math.cos(a) * (1 + J(.03)), R * math.sin(a) * (1 + J(.03))) for a in np.linspace(0, rng.choice((1.35, 1.6, 2.4)), n_)]; ca, sa = math.cos(roll), math.sin(roll); cxm = R * .45
        V = []; 
        for e in (-L / 2 + J(.01), L / 2 + J(.01)):
            for x, z in P: x -= cxm; z -= cxm; X, Z = x * ca - z * sa, x * sa + z * ca; V.append((c[0] + e, c[1] + X, c[2] + Z) if axis == "x" else (c[0] + X, c[1] + e, c[2] + Z))
        m = len(P); F, U, M, S = [], [], [], []; u0, v0 = rng.random(), rng.random()
        for i in range(m):
            k = (i + 1) % m; F.append([i, k, k + m, i + m]); br = 0 < i < m - 1; w0, w1 = i / m * .3, (i + 1) / m * .3; U.append([(v0 + w0, u0), (v0 + w1, u0), (v0 + w1, u0 + L), (v0 + w0, u0 + L)] if br else [(u0, v0), (u0, v0 + R), (u0 + L, v0 + R), (u0 + L, v0)]); M.append("bark" if br else "split"); S.append(br)
        F += [list(range(m))[::-1], list(range(m, 2 * m))]; e = [(x / R * .75, z / R * .75) for x, z in P]; U += [e[::-1], e]; M += ["logend"] * 2; S += [False] * 2
        b.add(V, F, U, M, S)
    wx = -hw - .52; wy0, wy1 = -hd * .02 - .1, hd * .30 if W > 6 else hd * .7; wy0 = wins["L"][0][1] + .35; wy1 = (wins["L"][1][0] - .3) if len(wins["L"]) > 1 else hd - .3; zz = .02; row = 0
    b.beam((wx - .14, wy0 - .05, -.02), (wx - .14, wy1 + .05, -.02), .09, .09, "trim"); b.beam((wx + .14, wy0 - .05, -.02), (wx + .14, wy1 + .05, -.02), .09, .09, "trim")
    while zz < 1.35:
        y = wy0 + (row % 2) * .06 + J(.02)
        while y < wy1: R = .10 + rng.random() * .05; split((wx + J(.02), y + R * .5, zz + .085 + J(.012)), .42, R, "x", rng.random() * 6.28); y += R * 1.12
        zz += .125; row += 1
    for y in (wy0 - .1, wy1 + .1): b.log((wx, y, -.3), (wx, y, 1.5), .045, "bark")
    sx, sy = -hw - 2.7, -hd * .75; b.log((sx, sy, -.25), (sx + .02, sy, .46), .24, "bark", seg=24, rough=.07, strips=None); out["block"] = (sx, sy, .46)
    for i in range(16): a = rng.random() * 6.28; q = .45 + rng.random() * .9; split((sx + q * math.cos(a), sy + q * math.sin(a), .06), .4, .1 + rng.random() * .04, rng.choice("xy"), rng.random() * 6.28)
    b.obj("yard", coll)
    if interior: inside(C, coll, rng, roof, top, out, wins)
    out.update(dims=(W, D, FZ, WH, RZ, top), wins=wins, gable=gw, y=(y0, y1), door=door); return out

def inside(C, coll, rng, roof, top, out, wins):
    W, D, FZ = C["W"], C["D"], C["FZ"]; hw, hd = W / 2, D / 2; b = MB(C["seed"] + 8); J = lambda s: rng.gauss(0, s); cy = C["chim_y"]; k = min(1., W / 7)
    x = -hw + .1
    while x < hw - .1:   # floor
        w = .165 + rng.random() * .02; c = [-hd + .1, -hd * .3 + J(.6), hd * .35 + J(.6), hd - .1]
        for p, q in zip(c, c[1:]): b.box((x + w / 2, (p + q) / 2, FZ - .012), (w - .003, q - p - .003, .024), mat="floor", strips=FLOOR, bev=.0025, scale=2.)
        x += w
    b.box((0, 0, FZ - .06), (W - .1, D - .1, .05), mat="soot"); b.box((0, 0, FZ + .06), (.001, .001, .001), mat="trim")
    for sx, sy, ln in ((-hw + .165, 0, "y"), (hw - .165, hd * .55, "y")): b.box((sx, sy, FZ + .06), (.03, D - .4 if sx < 0 else D * .4, .11), mat="oak", strips=FREE)
    ly = hd * .22; lz = FZ + 2.45
    if C["storeys"] > 1:   # loft
        for y in np.arange(ly, hd - .2, .85): b.log((-hw + .02, y, lz - .13), (hw - .02, y, lz - .13), .11, "log")
        x = -hw + .15
        while x < hw - .15: w = .17 + rng.random() * .02; b.box((x + w / 2, (ly + hd) / 2 - .05, lz), (w - .003, hd - ly - .1, .035), mat="floor", strips=FLOOR, bev=.003); x += w
        xm = hw - .2
        while roof(xm) < lz + 1.30: xm -= .04   # the rail stops under the slope of the roof
        b.beam((-xm, ly - .02, lz + .92), (xm, ly - .02, lz + .92), .07, .06, "oak", strips=FREE)
        for x in np.arange(-hw + .3, hw - .2, .14): q = min(.9, roof(abs(x)) - .34 - lz); q > .1 and b.box((x, ly - .02, lz + .01 + q / 2), (.03, .03, q), mat="oak", strips=FREE, jit=.003)
        s0, s1 = Vector((-hw + .75, hd - 1.0, FZ)), Vector((-hw + .75, ly + .05, lz)); b.beam(s0 + Vector((-.36, 0, 0)), s1 + Vector((-.36, 0, 0)), .05, .22, "oak", strips=FREE); b.beam(s0 + Vector((.36, 0, 0)), s1 + Vector((.36, 0, 0)), .05, .22, "oak", strips=FREE)
        for i in range(1, 11): c = s0.lerp(s1, i / 11); b.box(c, (.70, .25, .04), mat="oak", strips=FREE)
    for y in ((-hd * .52,) if W > 6 else (-hd * .2,)):   # tie beam
        b.log((-hw + .10, y, top - .32), (hw - .10, y, top - .32), .125, "log")
    # mantel, low table, shelf
    X0 = hw - .72; hb = FZ + 1.42; b.log((X0 + .04, cy - 1.25, hb + .05), (X0 + .04, cy + 1.25, hb + .05), .115, "oak", strips=FREE, rough=.06)
    tx, ty = .35 * k, cy - .55 * k; out["table"] = (tx, ty, FZ + .40); L = 1.25 * k
    b.grid(lambda u, v: (tx + (u - .5) * .62 * (1 + .10 * math.sin(v * 7 + 1)), ty + (v - .5) * L, FZ + .40 + .0), 8, 14, "oak", .7); b.grid(lambda u, v: (tx - (u - .5) * .60 * (1 + .10 * math.sin(v * 7 + 1)), ty + (v - .5) * L * .985, FZ + .335), 8, 14, "oak", .7)
    for sg in (-1, 1): b.grid(lambda u, v, sg=sg: (tx + sg * (.31 - .01 * u) * (1 + .10 * math.sin(v * 7 + 1)), ty + (v - .5) * L, FZ + .40 - .065 * (u if sg > 0 else u)), 2, 14, "bark", .5); b.box((tx, ty + sg * L * .498, FZ + .3675), (.62 * (1 + .10 * math.sin((.5 + sg * .5) * 7 + 1)), .015, .065), mat="oak", strips=FREE)
    for i in (-1, 1):
        for j in (-1, 1): b.log((tx + i * .2, ty + j * L * .36, FZ + .34), (tx + i * .26, ty + j * L * .42, FZ), .032, "oak", "oak", FREE, 12)
    shy = -hd + (1.55 if W > 6 else .95); sw = 1.5 if W > 6 else .9; sd = .27; xs = hw - .17 - sd / 2; levels = [FZ + .08, FZ + .46, FZ + .84, FZ + 1.22, FZ + 1.60]; out["shelf"] = (xs, shy, sw, levels)
    for y in (shy - sw / 2, shy + sw / 2): b.box((xs, y, FZ + .84), (sd, .035, 1.66), mat="oak", strips=FREE)
    for z in levels: b.box((xs, shy, z), (sd, sw, .032), mat="oak", strips=FREE)
    # rug with fringe and soft waves
    rx, ry = 2.0 * k, 2.6 * k; b.grid(lambda u, v: (tx - .02 + (u - .5) * rx, ty + (v - .5) * ry, FZ + .016 + .004 * math.sin(u * 9) * math.sin(v * 11)), 24, 30, "rug")
    # fire: logs on a grate, flame sheets
    fx, fy, fz = out["fire"]
    for i in range(4): b.beam((fx - .16 + i * .1, fy - .38, fz - .14), (fx - .16 + i * .1, fy + .38, fz - .14), .014, .014, "iron")
    for i in range(5): a = J(.2); y = J(.05); b.log((fx - .12 + .11 * (i % 3) + J(.01), fy - .33 + y, fz - .08 + .09 * (i // 3) + a * .1), (fx - .10 + .10 * (i % 3), fy + .33 + y, fz - .08 + .09 * (i // 3) - a * .1), .052 + rng.random() * .012, "ember", "ember", None, 12, .02, .06, .1, .15)
    for i in range(60): b.stone((fx + J(.12), fy + J(.24), FZ + .05 + rng.random() * .03), [.03 + rng.random() * .04] * 3, mat="ember", n=2)
    b.obj("interior", coll); f = MB(4)
    for i in range(9):
        a = rng.random() * 3.1416; w = .26 + rng.random() * .14; hh = .34 + rng.random() * .30; ox, oy = J(.06), J(.17)
        f.grid(lambda u, v: (fx + ox + math.cos(a) * (u - .5) * w + .03 * math.sin(v * 5 + i), fy + oy + math.sin(a) * (u - .5) * w, fz - .04 + v * hh), 6, 10, "flame")
    o = f.obj("flames", coll); o.visible_shadow = False
    out["loft"] = (ly, lz); out["sofa"] = (-hw + .78, cy - .35 * k); out["chair"] = (tx + .55, ty + 1.9 * k)
