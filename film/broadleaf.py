"""Broadleaf trees, young trees and bushes grown from a branching skeleton: every leaf is a small folded blade that lets sunlight through.
Colours are matched to the user's reference photo. Called by assets.py; preview:  blender -b --factory-startup -P film/broadleaf.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
UP = np.array([0, 0, 1.])
nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def materials():
    if "leafblade" in MATS: return
    m, n, out = newmat("leafblade"); v = n("ShaderNodeAttribute", attribute_name="v").outputs["Fac"]; oi = n("ShaderNodeObjectInfo").outputs["Random"]
    k = n.math("ADD", n.math("MULTIPLY", v, .62), n.math("MULTIPLY", oi, .38)); c = n.ramp(k, [(.05, (.034, .088, .005)), (.5, (.078, .172, .009)), (.95, (.150, .255, .018))]); g = n("ShaderNodeNewGeometry").outputs["Backfacing"]
    c2 = n("ShaderNodeHueSaturation", i={"Color": c, "Hue": .505, "Saturation": .85, "Value": 1.25}).outputs[0]
    b = n("ShaderNodeBsdfPrincipled", i={"Base Color": n.mix(g, c, c2), "Roughness": .42, "Specular IOR Level": .32}); t = n("ShaderNodeBsdfTranslucent", i={0: n("ShaderNodeHueSaturation", i={"Color": c, "Hue": .488, "Saturation": 1.12, "Value": 2.1}).outputs[0]}); x = n("ShaderNodeMixShader", i={0: .42}); n.l.new(b.outputs[0], x.inputs[1]); n.l.new(t.outputs[0], x.inputs[2]); n.l.new(x.outputs[0], out.inputs[0])
    m, n, out = newmat("bark2"); co = n("ShaderNodeTexCoord").outputs["Object"]; mp = n("ShaderNodeMapping", i={0: co, 3: (9, 9, 1.7)}).outputs[0]; a = n.noise(1.6, 7, mp, .62); z = n("ShaderNodeSeparateXYZ", i={0: co}).outputs[2]
    c = n.ramp(a, [(.32, (.030, .022, .016)), (.55, (.105, .080, .058)), (.78, (.230, .190, .145))]); ms = n.math("MULTIPLY", n.ramp(n.noise(1.9, 5, co), [(.46, 0.), (.60, 1.)]), n.ramp(n.math("MULTIPLY", z, .2), [(.10, .85), (.75, .08)])); c = n.mix(ms, c, (.050, .078, .008))
    n.l.new(n("ShaderNodeBsdfPrincipled", i={"Base Color": c, "Roughness": .92, "Specular IOR Level": .15, "Normal": n("ShaderNodeBump", i={"Height": a, "Strength": .9, "Distance": .03})}).outputs[0], out.inputs[0])
class Grow:
    def __init__(s, seed): s.r = np.random.default_rng(seed); s.V, s.F, s.n = [], [], 0; s.LP, s.LD, s.LS = [], [], []
    def limb(s, p, d, L, r0, r1, seg, wob, lift, sides):
        """A bending tube. Returns its points and directions."""
        pts, dirs = [p], [nrm(d)]
        for i in range(seg): d = nrm(dirs[-1] + s.r.normal(0, wob, 3) + UP * lift); pts.append(pts[-1] + d * L / seg); dirs.append(d)
        P, D = np.array(pts), np.array(dirs)
        if sides:
            R = r1 + (r0 - r1) * (1 - np.linspace(0, 1, seg + 1)) ** .85; x = nrm(np.cross(D, [.3, .9, .1])); y = np.cross(D, x); a = np.arange(sides) * 2 * np.pi / sides
            ring = P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * x[:, None] + np.sin(a)[None, :, None] * y[:, None]); i, j = np.meshgrid(np.arange(seg), np.arange(sides), indexing="ij"); j2 = (j + 1) % sides; b = s.n
            s.V.append(ring.reshape(-1, 3)); s.F.append(np.stack([b + i * sides + j, b + i * sides + j2, b + (i + 1) * sides + j2, b + (i + 1) * sides + j], -1).reshape(-1, 4)); s.n += (seg + 1) * sides
        return P, D
    def at(s, P, D, t): k = t * (len(P) - 1); i = min(int(k), len(P) - 2); f = k - i; return P[i] * (1 - f) + P[i + 1] * f, D[i + 1]
    def fan(s, d, ang, az):
        x = nrm(np.cross(d, UP + .01)); y = np.cross(d, x); return nrm(d * np.cos(ang) + (x * np.cos(az) + y * np.sin(az)) * np.sin(ang))
    def leaves(s, P, D, t0, m, size):
        t = t0 + (1 - t0) * (np.arange(m) + s.r.random(m) * .6) / m; k = np.clip(t, 0, .999) * (len(P) - 1); i = k.astype(int); f = (k - i)[:, None]; p = P[i] * (1 - f) + P[i + 1] * f; d = D[i + 1]; side = nrm(np.cross(d, UP + .01)) * np.where(np.arange(m) % 2, 1, -1)[:, None]
        s.LP.append(p); s.LD.append(nrm(d * .55 + side * .8 + s.r.normal(0, .28, (m, 3)) - UP * .18)); s.LS.append(size * s.r.uniform(.65, 1.2, m))
    def mesh(s, name):
        P, D, S = np.vstack(s.LP), np.vstack(s.LD), np.concatenate(s.LS)[:, None]; m = len(P); N = nrm(UP + s.r.normal(0, .42, (m, 3))); X = nrm(np.cross(D, N)); N = np.cross(X, D)
        sh = [(0, 0, 0), (.27, .28, .07), (.24, .66, .05), (0, 1, -.10), (-.24, .66, .05), (-.27, .28, .07)]; Q = np.stack([P + S * (X * a + D * b + N * c) for a, b, c in sh], 1).reshape(-1, 3); o = s.n + np.arange(m)[:, None] * 6
        F = np.vstack(s.F + [np.stack([o + np.array([0, 1, 2, 3]), o + np.array([0, 3, 4, 5])], 1).reshape(-1, 4)]); V = np.vstack(s.V + [Q]); nb = len(F) - 2 * m; me = bpy.data.meshes.new(name)
        me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.materials.append(MATS["bark2"]); me.materials.append(MATS["leafblade"])
        mi = np.zeros(len(F), np.int32); mi[nb:] = 1; me.polygons.foreach_set("material_index", mi); sm = np.ones(len(F), bool); sm[nb:] = False; me.polygons.foreach_set("use_smooth", sm); v = np.zeros(len(F), np.float32); v[nb:] = np.repeat(np.clip(s.r.normal(.5, .24, m), 0, 1), 2); me.update(calc_edges=True); me.attributes.new("v", "FLOAT", "FACE").data.foreach_set("value", v); return bpy.data.objects.new(name, me)
def tree(name, seed, H, R, first=.26, n1=26, n2=10, n3=9, nl=25, leaf=.155, trunk=.17, lean=.03):
    g = Grow(seed); r = g.r; T, TD = g.limb(np.zeros(3) - UP * .25, UP + r.normal(0, lean, 3) * [1, 1, 0], H * .97, trunk, .018, 16, .045, .03, 9)
    for i in range(n1):
        h = first + (.97 - first) * ((i + r.random()) / n1) ** .92; u = (h - first) / (1 - first); p, d = g.at(T, TD, h); L = R * (np.sin(np.pi * (.16 + .80 * u)) ** .8) * r.uniform(.72, 1.18) + .25; ang = np.radians(74 - 46 * u + r.normal(0, 7)); A, AD = g.limb(p, g.fan(TD[-1], ang, i * 2.39996 + r.normal(0, .3)), L, trunk * (.34 * (1 - u) + .12), .008, 7, .10, .075, 5)
        for j in range(n2):
            t = .20 + .78 * (j + r.random() * .7) / n2; p, d = g.at(A, AD, t); l2 = (.46 * L * (1 - .55 * t) + .30) * r.uniform(.7, 1.2); B, BD = g.limb(p, nrm(g.fan(d, np.radians(r.uniform(38, 62)), (0 if j % 2 else np.pi) + r.normal(0, .7))), l2, .014, .004, 4, .13, .04, 3)
            for k in range(n3): t = .15 + .85 * (k + r.random() * .6) / n3; p, d = g.at(B, BD, t); W, WD = g.limb(p, g.fan(d, np.radians(r.uniform(30, 65)), (0 if k % 2 else np.pi) + r.normal(0, .8)), r.uniform(.28, .62) * (.6 + .4 * R / 3), 0, 0, 3, .16, -.02, 0); g.leaves(W, WD, .05, nl, leaf)
    return g.mesh(name)
def bush(name, seed, H, stems, nl, leaf):
    g = Grow(seed); r = g.r
    for i in range(stems):
        a = i * 2.39996; A, AD = g.limb(np.array([.12 * np.cos(a), .12 * np.sin(a), -.05]), nrm(np.array([np.cos(a), np.sin(a), r.uniform(.7, 2.6)])), H * r.uniform(.7, 1.15), .014, .004, 6, .13, .03, 4)
        for j in range(8): t = .15 + .85 * (j + r.random() * .6) / 8; p, d = g.at(A, AD, t); B, BD = g.limb(p, g.fan(d, np.radians(r.uniform(35, 65)), j * 2.4), H * r.uniform(.22, .42), .005, .002, 3, .16, .03, 3); g.leaves(B, BD, .05, nl, leaf)
    return g.mesh(name)
def grow_all():
    materials(); L = [(tree(f"zbroad_{i}", *q), "tree") for i, q in enumerate(((11, 14.5, 3.7, .24), (23, 12.5, 3.3, .20, 24), (37, 16.5, 3.9, .32, 28), (58, 11., 3.5, .15, 24)))]
    L += [(tree("zyoung_0", 71, 5.4, 1.7, .10, 22, 8, 6, 20, .12, .055), "young"), (tree("zyoung_1", 83, 4.2, 1.5, .08, 20, 8, 6, 20, .115, .045), "young"), (bush("zbush_0", 91, 1.5, 26, 24, .115), "shrub"), (bush("zbush_1", 97, 1.1, 22, 22, .10), "shrub"), (bush("zbush_2", 103, 2.0, 30, 26, .125), "shrub")]
    for o, k in L: o["group"] = k; o["asset"] = "broadleaf"
    return [o for o, _ in L]
def far(k=4):
    """Round crowns for the hillsides beyond 130 m: a few hundred leaf clumps on a lumpy shell."""
    m, n, out = newmat("farleaf"); v = n("ShaderNodeAttribute", attribute_name="v").outputs["Fac"]; oi = n("ShaderNodeObjectInfo").outputs["Random"]; c = n.ramp(n.math("ADD", n.math("MULTIPLY", v, .55), n.math("MULTIPLY", oi, .45)), [(.05, (.016, .042, .005)), (.95, (.068, .128, .014))]); n.l.new(n("ShaderNodeBsdfDiffuse", i={0: c}).outputs[0], out.inputs[0]); L = []
    for j in range(k):
        r = np.random.default_rng(300 + j); H = r.uniform(10, 15); R = r.uniform(2.8, 4.); C = np.array([(r.normal(0, R * .38), r.normal(0, R * .38), H * r.uniform(.38, .84), R * r.uniform(.45, .72)) for _ in range(8)] + [(0, 0, H * .55, R * .85)]); q = 900; w = r.integers(0, 9, q); d = nrm(r.normal(0, 1, (q, 3)) + [0, 0, .25]); p = C[w, :3] + d * C[w, 3:4] * r.uniform(.72, 1.08, (q, 1)); N = nrm(d + r.normal(0, .35, (q, 3))); X = nrm(np.cross(N, r.normal(0, 1, (q, 3)))); Y = np.cross(N, X); s = r.uniform(.24, .56, (q, 1))
        V = np.stack([p + s * (X * a + Y * b) for a, b in ((-1, -.6), (.2, -1), (1, .1), (.3, .9), (-.8, .7))], 1).reshape(-1, 3); me = bpy.data.meshes.new(f"farb{j}"); me.from_pydata(V.tolist(), [], [tuple(range(i * 5, i * 5 + 5)) for i in range(q)]); me.materials.append(m); me.attributes.new("v", "FLOAT", "FACE").data.foreach_set("value", r.random(q).astype(np.float32)); L.append(bpy.data.objects.new(f"farb{j}", me))
    return L
if __name__ == "__main__":
    import render; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; O = grow_all() + far(2); print("BROAD", {o.name: (len(o.data.polygons), [round(q, 1) for q in o.dimensions]) for o in O}); x = 0
    for o in O: sc.collection.objects.link(o); x += max(o.dimensions.x, 1.2) * .55; o.location.x = x; x += max(o.dimensions.x, 1.2) * .5
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.35, .55, .9, 1); s = bpy.data.lights.new("s", "SUN"); s.energy = 5; s.color = (1, .88, .7); so = bpy.data.objects.new("s", s); so.rotation_euler = (.9, 0, -.7); sc.collection.objects.link(so)
    c = bpy.data.cameras.new("c"); c.lens = 50; co = bpy.data.objects.new("c", c); co.location = (x / 2, -x * 1.42, 4); co.rotation_euler = (1.63, 0, 0); sc.collection.objects.link(co); sc.camera = co; render.setup(sc, 32); sc.render.use_motion_blur = False; sc.render.resolution_x, sc.render.resolution_y = 1500, 560; sc.render.filepath = os.path.join(ROOT, "renders", "test", "broad.png"); bpy.ops.render.render(write_still=True); print("ALLDONE")
