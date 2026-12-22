"""Terrain, valley, three mountain ranges and a scattered forest (Geometry Nodes instances)."""
from lib import *
import camera
LIB = os.path.join(ROOT, "film", "build", "library.blend")
R_ = np.random.default_rng(7); _P = R_.permutation(512); _P = np.concatenate([_P, _P, _P]); _G = R_.normal(size=(512, 2)); _G /= np.linalg.norm(_G, axis=1)[:, None]
def pn(x, y):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); xf, yf = x - xi, y - yi; xi &= 511; yi &= 511; u, v = xf ** 3 * (xf * (xf * 6 - 15) + 10), yf ** 3 * (yf * (yf * 6 - 15) + 10)
    g = lambda a, b, fx, fy: (_G[_P[_P[(xi + a) & 511] + ((yi + b) & 511)]] * np.stack([fx, fy], -1)).sum(-1)
    n0 = g(0, 0, xf, yf) * (1 - u) + g(1, 0, xf - 1, yf) * u; n1 = g(0, 1, xf, yf - 1) * (1 - u) + g(1, 1, xf - 1, yf - 1) * u; return (n0 * (1 - v) + n1 * v) * 1.5
def fbm(x, y, o=5, g=.5):
    s = 0; a = 1; f = 1
    for i in range(o): s = s + a * pn(x * f + i * 17.3, y * f - i * 9.1); a *= g; f *= 2.03
    return s
def talus(Z, r, na, seed, lo=.50, hi=1.25, it=110):
    """Rock that is too steep falls: relax a polar height grid toward a noisy angle of repose, so peaks have real shoulders and gullies."""
    nr = len(r); Z = Z.reshape(nr, na).copy(); a = np.arange(na) * 2 * np.pi / na; X = r[:, None] * np.sin(a); Y = r[:, None] * np.cos(a); L = lo + (hi - lo) * ss(-.35, .45, fbm(X * .0016 + seed, Y * .0016, 5)); dr = np.diff(r)[:, None]; da = (r * 2 * np.pi / na)[:, None]
    for _ in range(it):
        d = Z[1:] - Z[:-1]; e = np.sign(d) * np.maximum(np.abs(d) - np.minimum(L[1:], L[:-1]) * dr, 0) * .24; Z[1:] -= e; Z[:-1] += e
        q = np.roll(Z, -1, 1); d = q - Z; e = np.sign(d) * np.maximum(np.abs(d) - L * da, 0) * .24; Z += e; Z -= np.roll(e, 1, 1)
    return Z.ravel()
def ridged(x, y, o=9, g=.46, p=1.35):
    x, y = x + .5 * fbm(x * .7 + 5, y * .7, 4), y + .5 * fbm(x * .7, y * .7 + 9, 4); s = 0; a = 1; f = 1; w = 1
    for i in range(o): n = np.clip(1 - np.abs(pn(x * f + i * 31.7, y * f + i * 11.9)) * 1.7, 0, 1) ** p; s = s + a * n * w; w = np.clip(n * 1.8, .3, 1); a *= g; f *= 2.13
    return s
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def H(x, y):
    """Ground height. Level where the cabin stands, valley to -Y, rising slope to +Y."""
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y); d = np.hypot(np.maximum(np.abs(x) - 5.5, 0), np.maximum(np.abs(y + 1) - 8, 0))
    z = .55 * fbm(x * .055, y * .055, 4) * ss(0, 12, d) + .09 * fbm(x * .45, y * .45, 3) * ss(0, 3, d)
    v = np.maximum(-y - 21 + 4 * fbm(x * .02, 3.3 + 0 * x, 2), 0); z = z - 46 * (1 - np.exp(-(v / 95) ** 1.35)) * (1 - .35 * ss(60, 260, np.abs(x)))
    u = np.maximum(y - 24, 0); z = z + 46 * (1 - np.exp(-(u / 170) ** 1.3)); z = z + ss(30, 130, np.abs(x)) * 14 * (1 - ss(0, 90, v))
    return z + ss(24, 140, r) * 5 * fbm(x * .016, y * .016, 4) + ss(200, 700, r) * 38 * fbm(x * .0035 + 4, y * .0035, 4)
STEPS = (-2.25, -8.7)
def path_xy(s): return STEPS[0] - 1.1 * s * .42 - 1.5 * np.sin(s * .20), STEPS[1] - s * .95
_ps = np.stack(path_xy(np.linspace(0, 17, 120)), 1)
def path_d(x, y): return np.sqrt(((np.stack([x, y], -1)[..., None, :] - _ps) ** 2).sum(-1)).min(-1)

def polar(name, coll, r0, r1, nr, na, zf, power=None, center=(0, 0), relax=None):
    q = np.linspace(0, 1, nr); r = r0 + (r1 - r0) * (q if power is None else (np.exp(power * q) - 1) / (np.exp(power) - 1)); a = np.arange(na) * 2 * np.pi / na
    X = (r[:, None] * np.sin(a)).ravel() + center[0]; Y = (r[:, None] * np.cos(a)).ravel() + center[1]; Z = zf(X, Y); Z = Z if relax is None else talus(Z, r, na, relax); i, j = np.meshgrid(np.arange(nr - 1), np.arange(na), indexing="ij"); j2 = (j + 1) % na
    F = np.stack([i * na + j, i * na + j2, (i + 1) * na + j2, (i + 1) * na + j], -1).reshape(-1, 4)[:, ::-1]
    me = bpy.data.meshes.new(name); me.vertices.add(len(X)); me.vertices.foreach_set("co", np.stack([X, Y, Z], 1).astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update(calc_edges=True)
    o = bpy.data.objects.new(name, me); coll.objects.link(o); return o, X, Y, Z
def attr(o, name, v): o.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32))

def ground_mat():
    m, n, out = newmat("ground"); g = n("ShaderNodeNewGeometry").outputs["Position"]; A = lambda k: n("ShaderNodeAttribute", attribute_name=k).outputs["Fac"]
    def layer(aid, s, rot, key="diff", color=True):
        a = tex(n, texpath(aid, key), n("ShaderNodeMapping", i={0: g, 2: (0, 0, rot), 3: (s, s, s)}).outputs[0], color); return a
    nb = n.noise(.23, 5, g); nf = n.noise(2.1, 5, g); swap = n.ramp(n.noise(.8, 4, g), [(.44, 0.), (.56, 1.)])
    def two(aid, s, key="diff", color=True): return n.mix(swap, layer(aid, s, .3, key, color), layer(aid, s * .73, 1.9, key, color))
    gr = n("ShaderNodeHueSaturation", i={"Color": two("forrest_ground_01", .5), "Hue": .532, "Saturation": 1.40, "Value": .33}).outputs[0]
    fo = n("ShaderNodeHueSaturation", i={"Color": two("mud_forest", .43), "Saturation": .85, "Value": 1.0}).outputs[0]; so = n("ShaderNodeHueSaturation", i={"Color": two("forest_ground_04", .3), "Saturation": .8, "Value": .75}).outputs[0]
    needles = n.mix(n.ramp(n.noise(3, 5, g), [(.45, 0.), (.65, .6)]), fo, (.105, .058, .028)); needles = n.mix(n.ramp(n.noise(.6, 5, g), [(.43, 0.), (.57, .92)]), needles, n.mix(.5, gr, (.040, .066, .016)))
    fm = n.math("ADD", A("forest"), n.math("MULTIPLY", n.math("SUBTRACT", nb, .5), 1.1)); fm = n.ramp(fm, [(.35, 0.), (.65, 1.)]); wear = n.math("ADD", A("wear"), n.math("MULTIPLY", n.math("SUBTRACT", nf, .5), .9)); wear = n.ramp(wear, [(.45, 0.), (.8, 1.)])
    dry = n.ramp(nb, [(.48, 0.), (.72, .35)]); c = n.mix(dry, gr, n.mix(.55, gr, (.060, .056, .022))); c = n.mix(fm, c, needles); c = n.mix(wear, c, so)
    c = n("ShaderNodeHueSaturation", i={"Color": c, "Value": n.math("ADD", .72, n.math("MULTIPLY", nf, .56))}).outputs[0]
    far = n("ShaderNodeMapRange", i={0: n("ShaderNodeVectorMath", operation="LENGTH", i={0: g}).outputs["Value"], 1: 60, 2: 170}).outputs[0]; c = n.mix(far, c, n.mix(n.noise(.12, 5, g), (.014, .022, .009), (.045, .052, .022)))
    c, ro, _ = add_snow(n, c, .92, .02); nm = n("ShaderNodeNormalMap", i={"Color": n.mix(fm, two("forrest_ground_01", .5, "nor_gl", False), two("mud_forest", .43, "nor_gl", False)), "Strength": 1.3})
    n.l.new(n("ShaderNodeBsdfPrincipled", i={"Base Color": c, "Roughness": ro, "Normal": n("ShaderNodeBump", i={"Height": nf, "Strength": .5, "Distance": .06, "Normal": nm}), "Specular IOR Level": .2}).outputs[0], out.inputs[0]); return m

def mountain_mat(name, snowline, treeline, soft):
    """Forest below, rock on steep faces, snow above the line where it can lie."""
    m, n, out = newmat(name); ge = n("ShaderNodeNewGeometry"); g = ge.outputs["Position"]; z = n("ShaderNodeSeparateXYZ", i={0: g}).outputs[2]; nz = n("ShaderNodeSeparateXYZ", i={0: ge.outputs["Normal"]}).outputs[2]
    s = 1 / soft; a = n.noise(.9 * s, 7, g, .6); b = n.noise(7 * s, 6, g, .62); fz = n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", a, .5), soft * 1.4))
    rock = n.mix(b, (.050, .047, .044), (.250, .232, .212)); wood_ = n.mix(n.ramp(b, [(.35, 0.), (.7, 1.)]), (.014, .034, .009), (.052, .098, .024))
    st = n("ShaderNodeMapRange", i={0: n.math("ADD", nz, n.math("MULTIPLY", n.math("SUBTRACT", b, .5), .35)), 1: .55, 2: .74}).outputs[0]
    tl = n("ShaderNodeMapRange", i={0: fz, 1: treeline + soft * .35, 2: treeline - soft * .35}).outputs[0]; c = n.mix(n.math("MULTIPLY", tl, n("ShaderNodeMapRange", i={0: st, 1: 0., 2: .4}).outputs[0]), rock, wood_)
    ho = n("ShaderNodeAttribute", attribute_name="hollow").outputs["Fac"]; c = n.mix(n.ramp(ho, [(.30, .0), (.75, .55)]), c, n.mix(.5, c, (.020, .022, .022)))   # gullies are darker, ribs lighter
    sf = n.math("ADD", fz, n.math("MULTIPLY", n.math("SUBTRACT", ho, .55), soft * 2.6)); sn = n("ShaderNodeMapRange", i={0: sf, 1: snowline, 2: snowline + soft * .35}).outputs[0]; c = n.mix(n.math("MULTIPLY", sn, n("ShaderNodeMapRange", i={0: st, 1: .0, 2: .5, 3: .35, 4: 1.}).outputs[0]), c, (.74, .78, .84)); c, ro, _ = add_snow(n, c, .9, -.45)
    bp = n("ShaderNodeBump", i={"Height": n.math("ADD", b, a), "Strength": 1., "Distance": soft * .26}); n.l.new(n("ShaderNodeBsdfDiffuse", i={0: c, "Normal": bp}).outputs[0], out.inputs[0]); return m

def scatter_group():
    g = bpy.data.node_groups.get("Scatter")
    if g: return g
    g = bpy.data.node_groups.new("Scatter", "GeometryNodeTree"); g.is_modifier = True; I = g.interface
    I.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); I.new_socket("Set", in_out="INPUT", socket_type="NodeSocketCollection"); I.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); n = NT(g)
    gi, go = n("NodeGroupInput"), n("NodeGroupOutput"); ci = n("GeometryNodeCollectionInfo", i={0: gi.outputs[1]}); ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    na = lambda nm, t: n("GeometryNodeInputNamedAttribute", data_type=t, i={0: nm}).outputs[0]; pts = n("GeometryNodeMeshToPoints", i={0: gi.outputs[0]})
    x = n("GeometryNodeInstanceOnPoints", i={0: pts.outputs[0], "Instance": ci.outputs[0]}); x.inputs["Pick Instance"].default_value = True
    n.l.new(na("idx", "INT"), x.inputs["Instance Index"]); n.l.new(na("rot", "FLOAT_VECTOR"), x.inputs["Rotation"]); n.l.new(na("scl", "FLOAT_VECTOR"), x.inputs["Scale"]); n.l.new(x.outputs[0], go.inputs[0]); return g
def scatter(name, coll, obs, X, Y, Z, idx, rot, scl):
    """obs: library objects. idx picks one per point (alphabetical order inside the collection)."""
    c = bpy.data.collections.new("set_" + name); order = sorted(obs, key=lambda o: o.name)
    for i, o in enumerate(order): q = bpy.data.objects.new(f"{name}_{i:02d}", o.data); c.objects.link(q)
    me = bpy.data.meshes.new(name); me.vertices.add(len(X)); me.vertices.foreach_set("co", np.stack([X, Y, Z], 1).astype(np.float32).ravel()); me.attributes.new("idx", "INT", "POINT").data.foreach_set("value", np.asarray(idx, np.int32))
    scl = np.asarray(scl); scl = np.repeat(scl[:, None], 3, 1) if scl.ndim == 1 else scl
    for k, v in (("rot", rot), ("scl", scl)): me.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(v, np.float32).ravel())
    o = bpy.data.objects.new("scatter_" + name, me); coll.objects.link(o); md = o.modifiers.new("Scatter", "NODES"); md.node_group = scatter_group(); md[[i for i in md.node_group.interface.items_tree if i.name == "Set"][0].identifier] = c; print("SCATTER", name, len(X), "of", len(order)); return o

def proxy_conifers(k=5):
    """Cheap far-away spruces: ragged stacked skirts, no alpha. Only used beyond about 130 m."""
    m, n, out = newmat("farfoliage"); oi = n("ShaderNodeObjectInfo").outputs["Random"]; c = n.mix(oi, (.014, .036, .012), (.040, .078, .022)); c, ro, _ = add_snow(n, c, .95, .05); n.l.new(n("ShaderNodeBsdfDiffuse", i={0: c}).outputs[0], out.inputs[0]); L = []
    for j in range(k):
        rg = random.Random(j + 50); V, F = [], []; tiers = 13; hh = 11 + rg.random() * 5; w = 2.7 + rg.random() * 1.2
        for t in range(tiers):
            q = t / tiers; z = hh * (.10 + .9 * q); rr = w * (1 - q) ** .8 * (.8 + rg.random() * .4) + .12; s = 11; b = len(V); V.append((rg.gauss(0, .05), rg.gauss(0, .05), z + hh / tiers * 1.7))
            for i in range(s * 2): a = 3.1416 * i / s + t; R = rr * ((.72 + rg.random() * .5) if i % 2 else (.32 + rg.random() * .2)); V.append((R * math.cos(a), R * math.sin(a), z - (rr * .38 if i % 2 else -.05) + rg.gauss(0, .10)))
            F += [(b, b + 1 + i, b + 1 + (i + 1) % (s * 2)) for i in range(s * 2)]
        me = bpy.data.meshes.new(f"far{j}"); me.from_pydata(V, [], F); me.materials.append(m); o = bpy.data.objects.new(f"far{j}", me); L.append(o)
    return L

def load_lib():
    with bpy.data.libraries.load(LIB) as (a, b): b.objects = a.objects
    g = {}
    for o in b.objects: g.setdefault(o["group"], []).append(o)
    r = bpy.data.node_groups.get("Snow")   # every snow group must be the same datablock
    for x in [x for x in bpy.data.node_groups if x.name.startswith("Snow.")]: x.user_remap(r)
    return g

def jitter(r0, r1, step, rg, keep=lambda x, y: 1):
    n = int(r1 / step) + 1; i, j = np.meshgrid(np.arange(-n, n + 1), np.arange(-n, n + 1)); x = (i + rg.uniform(-.5, .5, i.shape)).ravel() * step; y = (j + rg.uniform(-.5, .5, i.shape)).ravel() * step; r = np.hypot(x, y); k = (r > r0) & (r < r1); x, y = x[k], y[k]; k = rg.random(len(x)) < keep(x, y); return x[k], y[k]
def rots(n, rg, tilt): return np.stack([rg.normal(0, tilt, n), rg.normal(0, tilt, n), rg.uniform(0, 6.283, n)], 1)

def build(coll, setting="hero", cams=("desktop", "mobile"), dims=(7, 9), density=1., block=None, views=(), close=0., alps=1.):
    rg = np.random.default_rng(21); lib = load_lib(); hw, hd = dims[0] / 2, dims[1] / 2
    g, X, Y, Z = polar("ground", coll, .0, 950, 330, 460, H, 5.2); r = np.hypot(X, Y); pd = path_d(X, Y); near = r < 60
    attr(g, "forest", ss(21, 30, r + 2.5 * fbm(X * .12, Y * .12, 3))); foot = np.hypot(np.maximum(np.abs(X) - hw - .2, 0), np.maximum(np.maximum(Y - hd - .2, -(Y + hd + 4.2)), 0)); attr(g, "wear", np.clip(1.15 * np.exp(-(foot / 1.0) ** 2) + .95 * np.exp(-(pd / .85) ** 2), 0, 1)); g.data.materials.append(ground_mat())
    # mountains: near forested hills, middle range, high snowy range. The valley notch stays low toward -Y.
    def rng_(r0, r1, h, f, o, base, notch, seed):
        def z(x, y):
            rr = np.hypot(x, y); a = np.arctan2(x, -y); q = (rr - r0) / (r1 - r0); env = np.sin(np.pi * np.clip(q, 0, 1)) ** .7; nn = ridged(x * f + seed, y * f - seed, o)
            if h > 1000:   # behind the first shot stand the long ridges from the other side, not a lone cone
                az = np.degrees(np.arctan2(x, y)); w = ss(-62, -42, az) * (1 - ss(78, 98, az)); c, s = np.cos(np.radians(200)), np.sin(np.radians(200)); u, v = x * c + y * s, -x * s + y * c; nn = nn * (1 - w) + w * ridged(u * f + seed, v * f - seed, o)
            nn = nn; return base + h * env * (nn - .35) * (1 - notch * np.exp(-(a / .55) ** 2))
        return z
    for nm, r0, r1, nr, na, hh, f, o, base, notch, sd, sl, tl, so in (("hills", 620, 1700, 90, 720, 120, .0019, 7, -20, .9, 3.1, 900, 700, 60), ("range", 1800, 4200, 125, 960, 430, .00050, 10, -40, .55, 8.7, 620, 330, 150), ("peaks", 4600, 9500, 180, 1250, 1650, .000145, 11, 160, .12, 1.9, 1330, 620, 300)):
        fz = rng_(r0, r1, hh * alps, f, o, base, notch, sd); hol = None
        if nm != "hills": import erode; fz, hol = erode.carved(nm, fz, r1 * 1.01, n=500000, seed=int(sd * 10))
        m, mx, my, _ = polar(nm, coll, r0, r1, nr, na, fz, relax=sd if nm == "hills" else None); attr(m, "hollow", np.full(len(mx), .5) if hol is None else hol(mx, my)); m.data.materials.append(mountain_mat(nm, sl, tl, so)); m.visible_shadow = False
    # wooded valley floor under everything, rising to the foot of the far peaks, so no sky shows below the horizon
    fl = lambda x, y: (lambda r: -58 + 26 * fbm(x * .0011 + 3, y * .0011, 5) + 250 * ss(3000, 4900, r))(np.hypot(x, y)); m, mx, *_ = polar("valley", coll, 560, 9600, 70, 420, fl, power=2.2); attr(m, "hollow", np.full(len(mx), .5)); m.data.materials.append(mountain_mat("valley", 1500, 1200, 90)); m.visible_shadow = False
    # ---- keep-outs
    P = np.vstack([camera.track(k, 400)[0] for k in cams]) if cams else np.zeros((0, 3)); t_ = np.tile(np.linspace(0, 1, 400), len(cams))
    def clear(x, y, top, rad):   # True where a trunk is too close to the flight path
        k = np.zeros(len(x), bool)
        for p in P: k |= (np.hypot(x - p[0], y - p[1]) < rad) & (top > p[2] - 1.5)
        return k
    def blocks(x, y, top, crown):   # True where a crown would hide the cabin
        k = np.zeros(len(x), bool); eyes = [(p, 1.) for p in P[(t_ < .19)][::6]] + [(np.array(v), 1.) for v in views]
        for p, _ in eyes:
            for tx in (-5.2, 0, 5.2):
                d = np.array([tx - p[0], 0 - p[1]]); L2 = d @ d; s = ((x - p[0]) * d[0] + (y - p[1]) * d[1]) / L2; ds = np.hypot(p[0] + s * d[0] - x, p[1] + s * d[1] - y); zl = p[2] + s * (2.0 - p[2]); k |= (s > .02) & (s < .97) & (ds < crown) & (top > zl - .3)
        return k
    gap = lambda x, y: np.maximum(np.exp(-((np.degrees(np.arctan2(x, y)) - 169) / 17) ** 2), .95 * np.exp(-((np.degrees(np.arctan2(x, y)) % 360 - 236) / 18) ** 2))     # notch for the rising sun
    clump = lambda x, y, f=.045: ss(-.38, .30, fbm(x * f, y * f, 3))
    edge = lambda x, y: np.hypot(x, y) + close + 3.2 * fbm(x * .07 + 9, y * .07, 3)
    # ---- big trees
    x, y = jitter(24 - close, 290, 3.3, rg, lambda x, y: density * (.30 + .62 * clump(x, y)) * ss(24.5, 33, edge(x, y)) * (1 - .93 * gap(x, y)) * (1 - .45 * ss(60, 150, np.hypot(x, y))))
    T = sorted(lib["tree"], key=lambda o: o.name); hts = np.array([o.dimensions.z for o in T]); s = np.clip(rg.normal(1.02, .19, len(x)), .55, 1.5) * (.66 + .34 * ss(27, 46, np.hypot(x, y))); p = np.array([.10, .10, .06, .04, .03, .04, .17, .16, .16, .14][:len(T)]); p /= p.sum(); idx = rg.choice(len(T), len(x), p=p); z = H(x, y); top = z + hts[idx] * s
    if len(P):   # close to the lens only the finely needled pines hold up
        Q = P[t_ < .22][::4]; nd = np.min(np.hypot(x[:, None] - Q[:, 0], y[:, None] - Q[:, 1]), 1); c_ = nd < 19; idx[c_] = np.where(idx[c_] % 3 == 0, 3 + idx[c_] % 3, 6 + idx[c_] % 4); top = z + hts[idx] * s
    k = ~clear(x, y, top, np.where(idx > 5, 4.2 * s, np.where(idx > 2, 3.7 * s, 2.0))) & ~blocks(x, y, top, np.where(idx > 5, 3.8 * s, 2.3)); x, y, s, idx, z = x[k], y[k], s[k], idx[k], z[k]; tr = (x, y); sc = np.stack([s * rg.uniform(.9, 1.12, len(x)), s * rg.uniform(.9, 1.12, len(x)), s], 1); scatter("tree", coll, T, x, y, z - .12, idx, rots(len(x), rg, .022), sc); trunks = np.stack([x, y], 1)
    fx, fy = jitter(278, 900, 7.5, rg, lambda x, y: density * (.25 + .75 * clump(x, y, .012)) * (1 - .55 * gap(x, y) * (np.hypot(x, y) < 260)) * (1 - .55 * ss(350, 900, np.hypot(x, y)))); fs = np.clip(rg.normal(1., .2, len(fx)), .5, 1.5); import broadleaf; scatter("far", coll, proxy_conifers() + broadleaf.far(), fx, fy, H(fx, fy) - .4, np.where(rg.random(len(fx)) < .30 + .45 * ss(-.1, .4, fbm(fx * .006, fy * .006, 3)), rg.integers(0, 5, len(fx)), rg.integers(5, 9, len(fx))), rots(len(fx), rg, .02), fs)
    # ---- young trees and saplings at the edge
    def put(name, r0, r1, step, keep, sm, sd, tilt, sink=.03, rad=1.0, minr=None, flat=False, group=None, chk=True, crown=1.4):
        obs = sorted(lib[group or name], key=lambda o: o.name); x, y = jitter(r0, r1, step, rg, keep); n = len(x); s = np.clip(rg.normal(sm, sd, n), sm * .45, sm * 1.8); idx = rg.integers(0, len(obs), n); z = H(x, y); dm = np.array([o.dimensions.z for o in obs]); k = np.ones(n, bool)
        if name == "young" and len(P): Q = P[t_ < .75][::6]; idx[np.min(np.hypot(x[:, None] - Q[:, 0], y[:, None] - Q[:, 1]), 1) < 11] = 2 + rg.integers(0, 3)   # the detailed one near the lens
        f = np.hypot(np.maximum(np.abs(x) - hw - .15, 0), np.maximum(np.maximum(y - hd - .1, -(y + hd + 3.7)), 0)); k &= f > rad
        if chk: top = z + dm[idx] * s; k &= ~clear(x, y, top, .8) & ~blocks(x, y, top, crown)
        x, y, s, idx, z = x[k], y[k], s[k], idx[k], z[k]; e = .25; ro = rots(len(x), rg, tilt)
        if flat: ro[:, 0] += np.arctan((H(x, y + e) - H(x, y - e)) / (2 * e)); ro[:, 1] -= np.arctan((H(x + e, y) - H(x - e, y)) / (2 * e)); ro = _euler(ro)
        scatter(name, coll, obs, x, y, z - sink * s, idx, ro, s); return x, y
    def _euler(ro):   # yaw first, then lean with the slope
        o = np.empty_like(ro)
        for i, (a, b, c) in enumerate(ro): o[i] = (Euler((a, b, 0)).to_matrix() @ Matrix.Rotation(c, 3, "Z")).to_euler()
        return o
    E = lambda x, y, a, b: ss(a, a + 4, edge(x, y)) * (1 - ss(b, b + 14, edge(x, y)))
    put("young", 21 - close, 95, 4.2, lambda x, y: density * (.55 * E(x, y, 22.5, 32) + .16) * (.25 + clump(x, y, .09)), .62, .22, .035, crown=2.)
    put("sapling", 17 - close, 48, 2.2, lambda x, y: density * .42 * E(x, y, 19, 27) * clump(x, y, .11), 1.35, .4, .05)
    put("fern", 14 - close, 52, .90, lambda x, y: density * (.80 * E(x, y, 18, 38) + .26) * clump(x, y, .16) * (path_d(x, y) > 1.0), 1.0, .28, .10, flat=True, rad=1.)
    put("shrub", 8, 46, 2.6, lambda x, y: density * (.62 * E(x, y, 18, 32) + .09) * (path_d(x, y) > 1.2), .75, .25, .08)
    gk = lambda x, y: (1 - .92 * np.exp(-(path_d(x, y) / .75) ** 2)) * (1 - .75 * ss(22, 30, edge(x, y)))
    put("grass", 0, 36, .185, lambda x, y: density * gk(x, y) * (.62 + .38 * ss(-.3, .25, fbm(x * .22, y * .22, 3))), 1.85, .55, .14, .015, .12, flat=True, chk=False)
    fk = lambda x, y: gk(x, y) * ss(.02, .30, fbm(x * .13 + 31, y * .13 - 12, 3)); put("flower", 4, 38, .62, lambda x, y: density * .62 * fk(x, y), 1.15, .28, .10, .004, .5, flat=True, chk=False)
    lib["dry"] = [o for o in lib["drygrass"] if "geo" not in o.name]; put("dry", 0, 40, .85, lambda x, y: density * gk(x, y) * .35 * ss(-.05, .35, fbm(x * .15 + 7, y * .15, 3)), 1.15, .35, .12, .015, .15, flat=True, chk=False)
    put("rock", 9, 60, 4.2, lambda x, y: density * (.10 + .32 * E(x, y, 21, 32)), .30, .20, .3, .22, 1.2, flat=True)
    put("pebble", 5, 34, 1.2, lambda x, y: density * (.22 + .4 * np.exp(-(path_d(x, y) / 1.6) ** 2)) * (path_d(x, y) > .55), .055, .03, .5, .2, .3, flat=True, group="rock", chk=False)
    put("stump", 20, 55, 9, lambda x, y: density * .30, .75, .2, .04, .06, 3., flat=True); put("deadwood", 22, 65, 6.5, lambda x, y: density * .34, 1.25, .4, .04, .0, 3., flat=True); put("branch", 14, 55, 1.5, lambda x, y: density * (.10 + .45 * ss(21, 29, edge(x, y))), 1., .35, .06, -.04, 1., flat=True)
    # fallen needles and cones
    m, n, out = newmat("needle"); oi = n("ShaderNodeObjectInfo").outputs["Random"]; c, ro, _ = add_snow(n, n.mix(oi, (.16, .075, .028), (.075, .040, .020)), .8, -.1); n.l.new(n("ShaderNodeBsdfDiffuse", i={0: c}).outputs[0], out.inputs[0]); lib["needles"] = []
    for j in range(3):
        V, F = [], []
        for i in range(46): a, L = rg.uniform(0, 6.28), rg.uniform(.02, .035); q = rg.normal(0, .17, 2); d = np.array([math.cos(a), math.sin(a)]) * L; w = np.array([-d[1], d[0]]) * .05; b = len(V); h1 = rg.uniform(.002, .014); V += [(*(q - d - w), h1), (*(q + d - w), .004), (*(q + d + w), .006), (*(q - d + w), h1)]; F.append((b, b + 1, b + 2, b + 3))
        me = bpy.data.meshes.new(f"needles{j}"); me.from_pydata(V, [], F); me.materials.append(m); lib["needles"].append(bpy.data.objects.new(f"needles{j}", me))
    put("needles", 16, 40, .5, lambda x, y: density * .75 * ss(20, 27, edge(x, y)), 1.2, .3, .02, -.004, 1., flat=True, chk=False)
    # stone path
    b = MB(77); s = .1
    while s < 16.5:
        px, py = path_xy(s); j = b.rng; w = .38 + j.random() * .26; ox = j.gauss(0, .10); b.stone((px + ox, py, float(H(px + ox, py)) + .012), (w * (1.1 + j.random() * .5), w, .13), (j.gauss(0, .035), j.gauss(0, .035), j.random() * 6.28), "pathstone", 6, .05, 3.4); 
        if j.random() < .45: b.stone((px + ox + .5 * j.choice((-1, 1)), py + .2, float(H(px, py)) + .0), (.24, .2, .1), (0, 0, j.random() * 6), "pathstone", 4, .07, 3.)
        s += w * .95 + .10 + j.random() * .06
    b.obj("path", coll); return dict(trunks=trunks, lib=lib)
