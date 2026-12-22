"""Shared helpers: paths, a fast mesh builder with per-piece variation, and PBR materials."""
import bpy, os, math, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler, noise

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT, "assets", "textures"); MOD = os.path.join(ROOT, "assets", "models"); HDR = os.path.join(ROOT, "assets", "hdris")

# Image-space seams measured from the displacement maps, so a piece always gets one whole log / board.
def _strips(s, m): return [(1 - b + m, 1 - a - m) for a, b in zip(s, s[1:])]
LOGS = _strips([-.0088, .1709, .333, .4727, .6396, .8232, .9912], .012)
PLANKS = _strips([.0391, .1152, .1924, .2695, .3467, .4238, .5, .5762, .6533, .7305, .8076, .8848, .9629], .007)
FLOOR = _strips([.0342, .1113, .1885, .2656, .3428, .4199, .4971, .5742, .6514, .7266, .8047, .8809, .959], .006)
FREE = None

def args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

class MB:
    """Mesh builder. Every add() is one physical piece with its own random value 'rnd'."""
    def __init__(s, seed=1):
        s.v, s.f, s.uv, s.m, s.sm, s.r, s.n = [], [], [], [], [], [], 0
        s.mats = []; s.rng = random.Random(seed)
    def mi(s, name):
        if name not in s.mats: s.mats.append(name)
        return s.mats.index(name)
    def add(s, verts, faces, uvs, mat, smooth=False, rnd=None):
        rnd = s.rng.random() if rnd is None else rnd
        s.v.extend(map(tuple, verts)); k = s.n
        multi = isinstance(mat, (list, tuple)); sm = isinstance(smooth, (list, tuple))
        for i, (f, u) in enumerate(zip(faces, uvs)):
            s.f.append([a + k for a in f]); s.uv.extend(u)
            s.m.append(s.mi(mat[i] if multi else mat)); s.sm.append(smooth[i] if sm else smooth)
        s.r.extend([rnd] * len(verts)); s.n += len(verts)

    # ---- pieces ----
    def box(s, c, size, rot=None, mat="trim", strips=PLANKS, bev=.006, jit=0., scale=1.8, taper=0., rnd=None, off=None):
        """Chamfered board. Grain follows the longest side."""
        R = rot if isinstance(rot, Matrix) else (Euler(rot).to_matrix() if rot else Matrix.Identity(3))
        g = s.rng
        if jit: R = R @ Euler([g.gauss(0, jit) for _ in range(3)]).to_matrix()
        h = [x / 2 for x in size]; b = min(bev, min(h) * .6); c = Vector(c)
        ga = max(range(3), key=lambda i: size[i])
        P, idx = [], {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    sg = (sx, sy, sz)
                    for a in range(3):
                        p = [sg[i] * (h[i] - (0 if i == a else b)) for i in range(3)]
                        if taper and sg[ga] > 0:
                            for i in range(3):
                                if i != ga: p[i] *= 1 - taper
                        idx[(sg, a)] = len(P); P.append(p)
        F = []; ax = []
        def T(a, sa, x, sx, y, sy): g_ = [0, 0, 0]; g_[a] = sa; g_[x] = sx; g_[y] = sy; return tuple(g_)
        for a in range(3):
            x, y = (a + 1) % 3, (a + 2) % 3
            for sa in (-1, 1):
                q = [idx[(T(a, sa, x, i, y, j), a)] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                F.append(q if sa > 0 else q[::-1]); ax.append(a)
            for i in (-1, 1):
                for j in (-1, 1):   # edges parallel to a
                    q = [idx[(T(a, -1, x, i, y, j), x)], idx[(T(a, 1, x, i, y, j), x)], idx[(T(a, 1, x, i, y, j), y)], idx[(T(a, -1, x, i, y, j), y)]]
                    F.append(q if i * j < 0 else q[::-1]); ax.append(x if x != ga else y)
        for sg in {k[0] for k in idx}:
            q = [idx[(sg, a)] for a in range(3)]; F.append(q if sg[0] * sg[1] * sg[2] > 0 else q[::-1]); ax.append(0 if ga else 1)
        st = g.choice(strips) if strips else None
        u0 = g.random() if off is None else off; v0 = g.random()
        w = sorted([i for i in range(3) if i != ga], key=lambda i: -size[i])   # wide axis, thin axis
        U = []
        for f, a in zip(F, ax):
            l = []
            for i in f:
                p = P[i]
                if a == ga: u, t = p[w[1]] / scale, p[w[0]] / size[w[0]] + .5
                elif a == w[1]: u, t = p[ga] / scale, p[w[0]] / size[w[0]] + .5
                else: u, t = p[ga] / scale, p[w[1]] / size[w[0]] + .5 * size[w[1]] / size[w[0]]
                t = min(max(t, 0), 1)
                l.append((u + u0, st[0] + (st[1] - st[0]) * t if st else v0 + t * size[w[0]] / scale))
            U.append(l)
        s.add([c + R @ Vector(p) for p in P], F, U, mat, False, rnd)

    def beam(s, p0, p1, w, d, mat="trim", up=(0, 0, 1), **k):
        """Rectangular beam between two points: w across, d along 'up'."""
        p0, p1 = Vector(p0), Vector(p1); x = (p1 - p0); L = x.length; x.normalize()
        z = Vector(up); z = (z - x * z.dot(x)).normalized(); y = z.cross(x)
        s.box((p0 + p1) / 2, (L, w, d), Matrix((x, y, z)).transposed(), mat, **k)

    def log(s, p0, p1, r, mat="log", end="logend", strips=LOGS, seg=16, bend=.012, step=.28, taper=.04, rough=.035, scale=2.2, rnd=None):
        """Round log: uneven radius, slight bend, taper, knots, cracked ends."""
        g = s.rng; p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length; d.normalize()
        a = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0)); a = (a - d * a.dot(d)).normalized(); b = d.cross(a)
        n = max(2, int(L / step)); ph = [g.random() * 6.28 for _ in range(8)]; sd = g.random() * 100; tw = g.random() * 6.28
        bx, by = g.gauss(0, bend), g.gauss(0, bend); flip = g.random() < .5
        V, F, U, M, S = [], [], [], [], []
        for i in range(n + 1):
            t = i / n; tt = 1 - t if flip else t
            rr = r * (1 + taper * (.5 - tt)); edge = .97 if i in (0, n) else 1
            c = p0 + d * (L * t) + (a * bx + b * by) * math.sin(math.pi * t) + a * .003 * math.sin(L * 5 * t + ph[0]) + b * .003 * math.sin(L * 4 * t + ph[1])
            for j in range(seg):
                an = 6.2832 * j / seg
                k = 1 + rough * (noise.noise(Vector((math.cos(an) * 1.3 + sd, math.sin(an) * 1.3, L * t * 1.6))) + .4 * math.sin(2 * an + ph[2]) * .5 + .3 * math.sin(3 * an + ph[3]) * .5)
                V.append(c + (a * math.sin(an) + b * math.cos(an)) * rr * k * edge)
        st = g.choice(strips) if strips else (g.random(), 0); u0 = g.random()
        if not strips: st = (st[0], st[0] + math.pi * r / scale)
        def vv(j): x = ((j + .0) / seg * 2 + .5) % 2; x = 2 - x if x > 1 else x; return st[0] + (st[1] - st[0]) * x
        def vj(j):  # mirrored front/back, continuous
            x = (2 * j / seg + .5); x = abs(((x + 1) % 2) - 1); return st[0] + (st[1] - st[0]) * x
        for i in range(n):
            for j in range(seg):
                j2 = (j + 1) % seg
                F.append([i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j])
                ua, ub = u0 + L * i / n / scale, u0 + L * (i + 1) / n / scale
                U.append([(ua, vj(j)), (ua, vj(j + 1)), (ub, vj(j + 1)), (ub, vj(j))]); M.append(mat); S.append(True)
        for e in (0, 1):
            k = len(V); i = n if e else 0
            for j in range(seg): V.append(V[i * seg + j])
            q = list(range(k, k + seg)); q = q if e else q[::-1]
            F.append(q); U.append([(math.cos(6.2832 * (x - k) / seg + tw), math.sin(6.2832 * (x - k) / seg + tw)) for x in q]); M.append(end); S.append(False)
        s.add(V, F, U, M, S, rnd)

    _cube = {}
    def stone(s, c, size, rot=None, mat="stone", n=4, rough=.07, sharp=5., rnd=None, scale=1.6):
        """Hewn stone: rounded box pushed around by noise."""
        if n not in s._cube:
            P, F, ix = [], [], {}
            def vid(p):
                k = tuple(round(x, 4) for x in p)
                if k not in ix: ix[k] = len(P); P.append(k)
                return ix[k]
            N = []
            for a in range(3):
                for sa in (-1, 1):
                    for i in range(n):
                        for j in range(n):
                            q = []
                            for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                                p = [0, 0, 0]; p[a] = sa; p[(a + 1) % 3] = -1 + 2 * (i + di) / n; p[(a + 2) % 3] = -1 + 2 * (j + dj) / n; q.append(vid(p))
                            F.append(q if sa > 0 else q[::-1]); N.append(a)
            s._cube[n] = (P, F, N)
        P, F, N = s._cube[n]; g = s.rng
        R = rot if isinstance(rot, Matrix) else (Euler(rot).to_matrix() if rot else Matrix.Identity(3))
        c = Vector(c); o = Vector((g.random(), g.random(), g.random())) * 50; h = [x / 2 for x in size]; m = min(size); V = []; L = []
        for p in P:
            l = (abs(p[0]) ** sharp + abs(p[1]) ** sharp + abs(p[2]) ** sharp) ** (1 / sharp)
            q = Vector([p[i] / l * h[i] for i in range(3)])
            q += noise.noise_vector(q * (1.1 / max(size)) * 2 + o) * m * rough * 1.6 + noise.noise_vector(q * 9 + o) * m * rough * .5
            L.append(q); V.append(c + R @ q)
        u0, v0 = g.random(), g.random()
        U = [[(L[i][(a + 1) % 3] / scale + u0, L[i][(a + 2) % 3] / scale + v0) for i in f] for f, a in zip(F, N)]
        s.add(V, F, U, mat, True, rnd)

    def grid(s, fn, nu, nv, mat, uvs=1., rnd=None, close_u=False):
        """Parametric sheet fn(u,v)->point."""
        V = [fn(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
        F = [[i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1] for i in range(nu) for j in range(nv)]
        U = [[(i / nu * uvs, j / nv * uvs), ((i + 1) / nu * uvs, j / nv * uvs), ((i + 1) / nu * uvs, (j + 1) / nv * uvs), (i / nu * uvs, (j + 1) / nv * uvs)] for i in range(nu) for j in range(nv)]
        s.add(V, F, U, mat, True, rnd)

    def obj(s, name, coll=None, mats=None, loc=(0, 0, 0)):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f)
        uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.array(s.uv, dtype=np.float32).ravel())
        me.polygons.foreach_set("material_index", s.m); me.polygons.foreach_set("use_smooth", s.sm)
        at = me.attributes.new("rnd", "FLOAT", "POINT"); at.data.foreach_set("value", np.array(s.r, dtype=np.float32))
        for m in s.mats: me.materials.append((mats or MATS)[m])
        me.update(); o = bpy.data.objects.new(name, me); o.location = loc
        (coll or bpy.context.scene.collection).objects.link(o); return o

# ---------------------------------------------------------------- materials
MATS = {}
def img(path, color=True):
    i = bpy.data.images.load(path, check_existing=True)
    if not color: i.colorspace_settings.name = "Non-Color"
    return i
def texpath(aid, key):
    d = os.path.join(TEX, aid)
    for f in sorted(os.listdir(d)):
        if f"_{key}_" in f.lower() and "ao" not in f.lower().replace(aid, ""): return os.path.join(d, f)
class NT:
    """Terse node-tree writer."""
    def __init__(s, tree): s.t = tree; s.n = tree.nodes; s.l = tree.links
    def __call__(s, kind, **k):
        x = s.n.new(kind); ins = k.pop("i", {})
        for a, b in k.items(): setattr(x, a, b)
        for a, b in ins.items():
            sock = x.inputs[a]
            if isinstance(b, bpy.types.NodeSocket): s.l.new(b, sock)
            elif isinstance(b, bpy.types.Node): s.l.new(b.outputs[0], sock)
            else: sock.default_value = b
        return x
    def math(s, op, a, b=0., c=None, clamp=False):
        x = s.n.new("ShaderNodeMath"); x.operation = op; x.use_clamp = clamp
        for i, q in enumerate((a, b) if c is None else (a, b, c)):
            if isinstance(q, bpy.types.Node): q = q.outputs[0]
            if isinstance(q, bpy.types.NodeSocket): s.l.new(q, x.inputs[i])
            else: x.inputs[i].default_value = q
        return x.outputs[0]
    def mix(s, fac, a, b, mode="MIX"):
        x = s.n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = mode; x.clamp_factor = True
        for q, sock in ((fac, x.inputs[0]), (a, x.inputs[6]), (b, x.inputs[7])):
            if isinstance(q, bpy.types.Node): q = q.outputs[0]
            if isinstance(q, bpy.types.NodeSocket): s.l.new(q, sock)
            else: sock.default_value = (*q, 1) if isinstance(q, tuple) and len(q) == 3 else q
        return x.outputs[2]
    def ramp(s, fac, stops, interp="LINEAR"):
        x = s.n.new("ShaderNodeValToRGB"); cr = x.color_ramp; cr.interpolation = interp
        while len(cr.elements) < len(stops): cr.elements.new(.5)
        for e, (p, c) in zip(cr.elements, stops): e.position = p; e.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        s.l.new(fac.outputs[0] if isinstance(fac, bpy.types.Node) else fac, x.inputs[0]); return x.outputs[0]
    def noise(s, scale, detail=3, vec=None, rough=.55, **k):
        x = s("ShaderNodeTexNoise", **k); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail; x.inputs["Roughness"].default_value = rough
        if vec is not None: s.l.new(vec, x.inputs["Vector"])
        return x.outputs["Fac"]
def newmat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); n = NT(m.node_tree)
    out = n("ShaderNodeOutputMaterial"); MATS[name] = m; return m, n, out
def tex(n, path, vec=None, color=True, **k):
    x = n("ShaderNodeTexImage", **k); x.image = img(path, color)
    if vec is not None: n.l.new(vec, x.inputs[0])
    return x.outputs[0]
def lum(n, c): return n("ShaderNodeRGBToBW", i={0: c}).outputs[0]

SNOW = "SNOW"   # scene-wide first-snow amount, a custom property on the world read through a driver-free value node
def snow_group():
    """Group: Snow amount 0..1 on upward faces. Its 'amt' value node is keyframed in light.py."""
    g = bpy.data.node_groups.get("Snow")
    if g: return g
    g = bpy.data.node_groups.new("Snow", "ShaderNodeTree"); n = NT(g)
    g.interface.new_socket("Mask", in_out="OUTPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Bias", in_out="INPUT", socket_type="NodeSocketFloat")
    gi, go = n("NodeGroupInput"), n("NodeGroupOutput"); v = n("ShaderNodeValue"); v.name = v.label = "amt"; v.outputs[0].default_value = 0
    geo = n("ShaderNodeNewGeometry"); z = n("ShaderNodeSeparateXYZ", i={0: geo.outputs["Normal"]}).outputs[2]
    pz = geo.outputs["Position"]
    ns = n.math("ADD", n.math("MULTIPLY", n.noise(1.3, 4, pz), .7), n.math("MULTIPLY", n.noise(9, 3, pz), .5))
    up = n.math("SMOOTH_MIN", n.math("MULTIPLY", n.math("SUBTRACT", z, .35), 2.2, clamp=True), 1, .1)
    e = n.math("SUBTRACT", n.math("ADD", n.math("MULTIPLY", v.outputs[0], 1.25), gi.outputs[0]), ns)
    x = n.math("MULTIPLY", n.math("MULTIPLY", e, 3.5, clamp=True), up); n.l.new(x, go.inputs[0]); return g
def add_snow(n, col, rough, bias=0.):
    s = n("ShaderNodeGroup"); s.node_tree = snow_group(); s.inputs[0].default_value = bias; m = s.outputs[0]
    return n.mix(m, col, (.80, .84, .90)), n.math("ADD", n.math("MULTIPLY", rough, n.math("SUBTRACT", 1, m)), n.math("MULTIPLY", m, .55)), m
