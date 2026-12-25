"""One day in one flight: sun, blended skies, exposure, fog, smoke, lamps, fire, snow. Everything is keyed on t = frame/(N-1)."""
from lib import *
from camera import _pchip
SKY = {"rise": ("qwantani_sunrise_puresky", 2048, 5.), "day": ("kloofendal_48d_partly_cloudy_puresky", 4096, 5.), "gold": ("belfast_sunset_puresky", 4096, 6.), "dusk": ("qwantani_dusk_2_puresky", 2048, 4.), "night": ("kloppenheim_02_puresky", 2048, 3.)}
#        t:  0    .10   .16   .22   .32   .46   .54   .60   .66   .72   .80   1.0
T = [0, .10, .16, .22, .32, .46, .54, .60, .66, .72, .80, 1.]
K = dict(
 sky=[.95, .95, .95, .95, .95, .94, .92, .90, .88, .86, .84, .80],
 sun=[6.8, 6.8, 6.8, 6.8, 6.8, 6.8, 6.8, 6.8, 6.8, 6.8, 6.6, 6.0],
 r=[1., 1., 1., 1., 1., 1., 1., 1., 1., 1., 1., 1.],
 g=[.84, .84, .84, .84, .84, .83, .81, .78, .73, .68, .63, .58],
 b=[.60, .60, .60, .60, .60, .58, .54, .48, .41, .35, .30, .26],
 az=[154, 148, 136, 110, 60, 6, -36, -76, -108, -136, -158, -188], el=[34, 34, 33, 32, 31, 30, 28, 27, 26, 24, 21, 15],
 rho=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], h=[5.5, 5.5, 6, 7, 9, 10, 9, 8, 7.5, 7.5, 7.5, 7.5], beta=[.5e-4, .5e-4, .5e-4, .5e-4, .5e-4, .5e-4, .5e-4, .55e-4, .6e-4, .65e-4, .7e-4, .7e-4],
 fr=[.62, .62, .62, .62, .62, .64, .68, .78, .92, 1.0, 1.0, 1.0], fg=[.80, .80, .80, .80, .80, .80, .80, .80, .76, .70, .66, .60], fb=[1.0, 1.0, 1.0, 1.0, 1.0, 1.0, .96, .86, .66, .54, .48, .46], glow=[.55, .50, .40, .30, .25, .25, .40, .70, .40, .05, .0, .0],
 expo=[2.15, 2.15, 2.05, 1.95, 1.90, 1.92, 1.98, 2.05, 2.15, 2.25, 2.35, 2.25])
W_ = dict(dawn=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], rise=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], day=[1, 1, 1, 1, 1, 1, .95, .80, .45, .15, 0, 0], gold=[0, 0, 0, 0, 0, 0, .05, .20, .55, .85, 1, .9], dusk=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, .0, .1], night=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
LAMP_ON = dict(porch=.575, step=.59, rail=.60, side=.615, shelf=.635, mantel=.64, back=.665, loft=.69)
OVER = {}
PRESET = dict(   # other hours, for the still pictures only
 morning=dict(sky=1.0, sun=6.4, g=.87, b=.68, el=32, expo=2.0, day=1, gold=0, dusk=0, moon=0),
 noon=dict(sky=1.15, sun=7.0, g=.94, b=.85, el=52, expo=1.8, day=1, gold=0, dusk=0, moon=0),
 golden=dict(sky=.88, sun=6.8, g=.72, b=.42, el=22, expo=2.1, day=.5, gold=.5, dusk=0, moon=0),
 late=dict(sky=.80, sun=6.2, g=.60, b=.28, el=14, expo=2.25, day=0, gold=1, dusk=0, moon=0),
 dusk=dict(sky=.22, sun=0, g=.5, b=.3, el=-4, expo=2.7, day=0, gold=0, dusk=1, moon=.12),
 blue=dict(sky=.115, sun=0, g=.5, b=.3, el=-6, expo=3.3, day=0, gold=0, dusk=1, moon=.32, boost=3., tint=(.36, .62, 1.35)),
 night=dict(sky=.065, sun=0, g=.5, b=.3, el=-20, expo=2.6, day=0, gold=0, dusk=0, night=1, moon=.62))
def at(k, t, tab=K):
    if k in OVER: return float(OVER[k])
    return float(np.interp(t, T, tab[k])) if tab is W_ else float(_pchip(T, tab[k], np.array([t]))[0])
def sm(a, b, x): x = min(max((x - a) / (b - a), 0), 1); return x * x * (3 - 2 * x)

def prep_sky(k):
    """Half-float copy with the sun disc clipped (a lamp plays the sun). Returns path, sun azimuth (0..1), mean luminance."""
    import json
    aid, w, cl = SKY[k]; p = os.path.join(ROOT, "film", "build", f"sky_{k}.exr"); j = p[:-4] + ".json"
    if os.path.exists(j) and os.path.exists(p): d = json.load(open(j)); return p, d["u"], d["mean"]
    d_ = os.path.join(HDR, aid); im = bpy.data.images.load(os.path.join(d_, os.listdir(d_)[0])); iw, ih = im.size; a = np.empty(iw * ih * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(ih, iw, 4); L = a[..., :3].mean(-1); up = L[ih // 2 + 2:]
    yy, xx = np.unravel_index(np.argmax(up), up.shape); u = (xx + .5) / iw; med = np.median(up); a[..., :3] *= np.minimum(1, med * cl * 2.2 / np.maximum(L, 1e-6))[..., None]; f = iw // w
    if f > 1: a = a.reshape(ih // f, f, iw // f, f, 4).mean((1, 3))
    h2 = a.shape[0] // 2; el = (np.arange(h2) + .5) / h2 * np.pi / 2; wt = np.sin(el) * np.cos(el); mean = float((a[h2:, :, :3].mean(-1).mean(1) * wt).sum() / wt.sum())
    q = bpy.data.images.new("t", a.shape[1], a.shape[0], float_buffer=True, alpha=False); q.pixels.foreach_set(a.astype(np.float32).ravel()); s = bpy.data.scenes.new("x"); s.render.image_settings.file_format = "OPEN_EXR"; s.render.image_settings.color_depth = "16"; s.render.image_settings.exr_codec = "ZIP"; s.render.image_settings.color_mode = "RGB"; q.save_render(p, scene=s); bpy.data.scenes.remove(s); bpy.data.images.remove(q); bpy.data.images.remove(im)
    json.dump(dict(u=u, mean=mean), open(j, "w")); return p, u, mean

def world(sc):
    w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w.node_tree); out = n("ShaderNodeOutputWorld"); co = n("ShaderNodeTexCoord").outputs["Generated"]; acc = None
    for k in SKY:
        p, u, mean = prep_sky(k); mp = n("ShaderNodeMapping"); mp.name = "rot_" + k; mp["u"] = u; n.l.new(co, mp.inputs[0]); e = n("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(p); e.image.colorspace_settings.name = "Linear Rec.709"; n.l.new(mp.outputs[0], e.inputs[0])
        g = n("ShaderNodeValue"); g.name = "w_" + k; g["mean"] = mean; s = n("ShaderNodeVectorMath", operation="SCALE"); n.l.new(e.outputs[0], s.inputs[0]); n.l.new(g.outputs[0], s.inputs["Scale"]); acc = s.outputs[0] if acc is None else n("ShaderNodeVectorMath", operation="ADD", i={0: acc, 1: s.outputs[0]}).outputs[0]
    tint = n("ShaderNodeVectorMath", operation="MULTIPLY", i={0: acc, 1: (1, 1, 1)}); tint.name = "tint"; acc = tint.outputs[0]   # the blue hour of the closing picture
    bg = n("ShaderNodeBackground", i={0: acc}); n.l.new(bg.outputs[0], out.inputs[0]); w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 512; return w

def fog_volume(coll):
    """Homogeneous slabs, denser toward the valley floor. Real scattering, cheap to trace."""
    L = []
    for nm, z0, z1, r, d in (("low", -70, -6, 420, .0042), ("mid", -70, 7, 420, .0016), ("high", -70, 40, 420, .0008)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=z1 - z0, location=(0, 0, (z0 + z1) / 2)); o = bpy.context.object; o.name = "fog_" + nm
        for c in list(o.users_collection): c.objects.unlink(o)
        coll.objects.link(o); m, n, out = newmat("fog_" + nm); v = n("ShaderNodeValue"); v.name = "D"; v["d"] = d; s = n("ShaderNodeVolumeScatter", i={0: (.93, .96, 1, 1), 1: v, 2: .45}); n.l.new(s.outputs[0], out.inputs["Volume"]); m.cycles.homogeneous_volume = True; o.data.materials.append(m); L.append(v)
    return L

def smoke(coll, p):
    b = MB(1); x0, y0, z0 = p
    def f(u, v): r = .10 + 1.05 * v ** 1.1; c = (x0 + 2.6 * v ** 1.6, y0 + .9 * v ** 1.5, z0 + 6.5 * v); return (c[0] + r * math.cos(u * 6.2832), c[1] + r * math.sin(u * 6.2832), c[2])
    b.mats = []; m, n, out = newmat("smoke"); g = n("ShaderNodeNewGeometry").outputs["Position"]; t = n("ShaderNodeValue"); t.name = "T"; a = n("ShaderNodeValue"); a.name = "A"; a.outputs[0].default_value = 1
    pz = n("ShaderNodeSeparateXYZ", i={0: g}).outputs; h = n.math("DIVIDE", n.math("SUBTRACT", pz[2], z0), 6.5, clamp=True); mv = n("ShaderNodeCombineXYZ", i={0: pz[0], 1: pz[1], 2: n.math("SUBTRACT", n.math("MULTIPLY", pz[2], .55), t)}).outputs[0]
    cx = n.math("ADD", x0, n.math("MULTIPLY", 2.6, n.math("POWER", h, 1.6))); cy = n.math("ADD", y0, n.math("MULTIPLY", .9, n.math("POWER", h, 1.5))); R = n.math("ADD", .10, n.math("MULTIPLY", 1.05, n.math("POWER", h, 1.1)))
    dd = n.math("DIVIDE", n.math("SQRT", n.math("ADD", n.math("POWER", n.math("SUBTRACT", pz[0], cx), 2), n.math("POWER", n.math("SUBTRACT", pz[1], cy), 2))), R); co = n.math("SUBTRACT", 1, dd, clamp=True); N = n.ramp(n.noise(1.5, 4, mv, .6), [(.44, 0.), (.68, 1.)])
    d = n.math("MULTIPLY", n.math("MULTIPLY", n.math("MULTIPLY", co, N), n.math("DIVIDE", .85, n.math("ADD", .16, n.math("MULTIPLY", h, 1.9)))), n.math("MULTIPLY", a, n.math("SUBTRACT", 1, n.math("POWER", h, 1.5))))
    n.l.new(n("ShaderNodeVolumePrincipled", i={"Color": (.80, .82, .86, 1), "Density": d, "Anisotropy": .2}).outputs[0], out.inputs["Volume"]); m.cycles.volume_step_rate = 2.
    nu, nv = 20, 16; V = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu)]; F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)] + [tuple(range(nu))[::-1], tuple(range(nv * nu, nv * nu + nu))]
    me = bpy.data.meshes.new("smoke"); me.from_pydata(V, [], F); me.materials.append(m); o = bpy.data.objects.new("smoke", me); coll.objects.link(o); o.visible_shadow = False; return m

def snowfall(coll, dims, y, n_=15000):
    """Slow flakes, culled under the roof. 'amount' fades them in one by one."""
    W, D, FZ, WH, RZ, top = dims; rg = np.random.default_rng(4); sl = (RZ - top) / (W / 2); Hh = 13.; X = np.stack([rg.uniform(-19, 19, n_), rg.uniform(-26, 12, n_), rg.uniform(0, Hh, n_)], 1); me = bpy.data.meshes.new("flakes"); me.vertices.add(n_); me.vertices.foreach_set("co", X.astype(np.float32).ravel()); attrs = me.attributes.new("rnd", "FLOAT", "POINT"); attrs.data.foreach_set("value", rg.random(n_).astype(np.float32)); o = bpy.data.objects.new("snowfall", me); coll.objects.link(o)
    m, n, out = newmat("flake"); n.l.new(n("ShaderNodeBsdfDiffuse", i={0: (.9, .93, 1, 1)}).outputs[0], out.inputs[0]); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); f = bpy.context.object; f.data.materials.append(m)
    for c in list(f.users_collection): c.objects.unlink(f)
    g = bpy.data.node_groups.new("Snowfall", "GeometryNodeTree"); I = g.interface; I.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); a = I.new_socket("Amount", in_out="INPUT", socket_type="NodeSocketFloat"); fl = I.new_socket("Fall", in_out="INPUT", socket_type="NodeSocketFloat"); I.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); n = NT(g); gi, go = n("NodeGroupInput"), n("NodeGroupOutput")
    r = n("GeometryNodeInputNamedAttribute", data_type="FLOAT", i={0: "rnd"}).outputs[0]; p = n("ShaderNodeSeparateXYZ", i={0: n("GeometryNodeInputPosition").outputs[0]}).outputs; fall = n.math("MULTIPLY", gi.outputs[2], n.math("ADD", .75, n.math("MULTIPLY", r, .5))); z = n.math("FLOORED_MODULO", n.math("SUBTRACT", p[2], fall), Hh); q = n.math("MULTIPLY", r, 40)
    x = n.math("ADD", p[0], n.math("MULTIPLY", .16, n.math("SINE", n.math("ADD", n.math("MULTIPLY", z, 1.3), q)))); yy = n.math("ADD", p[1], n.math("MULTIPLY", .16, n.math("COSINE", n.math("ADD", n.math("MULTIPLY", z, 1.1), q)))); pos = n("ShaderNodeCombineXYZ", i={0: x, 1: yy, 2: n.math("SUBTRACT", z, 1.)}).outputs[0]
    under = n.math("MULTIPLY", n.math("LESS_THAN", n.math("ADD", n.math("SUBTRACT", z, 1.), n.math("MULTIPLY", n.math("ABSOLUTE", x), sl)), RZ + .25), n.math("MULTIPLY", n.math("LESS_THAN", n.math("ABSOLUTE", x), W / 2 + .85), n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", yy, sum(y) / 2)), (y[1] - y[0]) / 2 + .1)))
    s = n.math("MULTIPLY", n.math("MULTIPLY", n.math("SUBTRACT", 1, under), n.math("MULTIPLY", n.math("SUBTRACT", gi.outputs[1], r), 8, clamp=True)), n.math("ADD", .0045, n.math("MULTIPLY", n.math("FRACT", n.math("MULTIPLY", r, 57)), .0065)))
    pt = n("GeometryNodeMeshToPoints", i={0: gi.outputs[0]}); sp = n("GeometryNodeSetPosition", i={0: pt.outputs[0]}); n.l.new(pos, sp.inputs["Position"]); dl = n("GeometryNodeDeleteGeometry", i={0: sp.outputs[0]}); cp = n("GeometryNodeCaptureAttribute"); 
    cp.capture_items.new("FLOAT", "s"); n.l.new(pt.outputs[0], cp.inputs[0]); n.l.new(s, cp.inputs[1]); n.l.new(cp.outputs[0], sp.inputs[0]); cmpn = n("FunctionNodeCompare", data_type="FLOAT", operation="LESS_THAN"); n.l.new(cp.outputs[1], cmpn.inputs[0]); cmpn.inputs[1].default_value = .0008; n.l.new(cmpn.outputs[0], dl.inputs[1])
    ins = n("GeometryNodeInstanceOnPoints", i={0: dl.outputs[0], "Instance": n("GeometryNodeObjectInfo", i={0: f}).outputs["Geometry"], "Scale": cp.outputs[1]}); n.l.new(ins.outputs[0], go.inputs[0]); md = o.modifiers.new("Snow", "NODES"); md.node_group = g; return o, a.identifier, fl.identifier

class Day:
    def __init__(s, sc, coll, out, lamps, fog=True):
        s.sc = sc; s.w = world(sc); L = bpy.data.lights.new("sun", "SUN"); L.angle = math.radians(.9); s.sun = bpy.data.objects.new("sun", L); coll.objects.link(s.sun); M = bpy.data.lights.new("moon", "SUN"); M.angle = math.radians(1.2); M.color = (.62, .76, 1.); s.moon = bpy.data.objects.new("moon", M); coll.objects.link(s.moon); s.aim(s.moon, 150, 36)
        s.lamps = lamps; s.out = out; F = bpy.data.lights.new("L_fire", "AREA"); F.shape = "DISK"; F.size = .55; F.color = (1., .50, .20); s.fire = bpy.data.objects.new("L_fire", F); fx, fy, fz = out["fire"]; s.fire.location = (fx - .22, fy, fz + .22); s.fire.rotation_euler = (0, math.pi / 2 + .12, 0); coll.objects.link(s.fire); s.fire.visible_camera = False; s.fire.visible_glossy = False
        import air; s.air = air; air.world_air(s.w); s.fog = []; s.smoke = smoke(coll, out["smoke"]); s.snow = None; s.sashes = out["sashes"]; import camera; s.camz = camera.track("desktop")[0][:, 2]
    @staticmethod
    def aim(o, az, el): a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    def state(s, t, frame=None, clock=None):
        """Set every light for time t; insert keys when a frame is given. 'clock' (seconds) drives fire and smoke."""
        ks = []; clock = t * 40 if clock is None else clock
        def st(o, p, v, idx=-1):
            if idx < 0: setattr(o, p, v)
            else: getattr(o, p)[idx] = v
            if frame is not None: o.keyframe_insert(p, frame=frame, index=idx)
        sky = at("sky", t); nd = s.w.node_tree.nodes; az, el = at("az", t), at("el", t); tot = sum(max(0, at(k, t, W_)) for k in SKY)
        if "tint" in nd: nd["tint"].inputs[1].default_value = OVER.get("tint", (1, 1, 1))
        for k in SKY:
            g = nd["w_" + k]; st(g.outputs[0], "default_value", max(0, at(k, t, W_)) / tot * sky / g["mean"]); m = nd["rot_" + k]; u = m["u"]   # turn each sky so its sun sits at our azimuth
            th = math.atan2(-math.sin(2 * math.pi * (u - .5)), -math.cos(2 * math.pi * (u - .5))) if False else None
            sa = math.pi / 2 - (math.pi - 2 * math.pi * u)   # azimuth (from +Y toward +X) of column u in Blender's equirect
            tgt = math.radians({"night": 150}.get(k, az)); st(m.inputs[2], "default_value", tgt - sa, 2)
        st(s.sun.data, "energy", at("sun", t)); s.sun.data.color = (at("r", t), at("g", t), at("b", t)); s.aim(s.sun, az, max(el, .3)); 
        if frame is not None: s.sun.data.keyframe_insert("color", frame=frame); s.sun.keyframe_insert("rotation_euler", frame=frame)
        st(s.moon.data, "energy", OVER.get("moon", 0.)); st(s.sc.view_settings, "exposure", at("expo", t))
        import camera as cm
        a, e = math.radians(az), math.radians(max(el, 0)); g = at("glow", t); q = dict(rho=at("rho", t), k=1 / at("h", t), beta=at("beta", t), drift=t * 45, camz=float(np.interp(t, np.linspace(0, 1, 240), s.camz)), sx=math.sin(a) * math.cos(e), sy=math.cos(a) * math.cos(e), sz=math.sin(e))
        for c in "rgb": q["f" + c] = at("f" + c, t) * sky * .80; q["g" + c] = at(c, t) * g
        for nd_ in s.air.trees(s.sc):
            for k_, v_ in q.items(): st(nd_[k_].outputs[0], "default_value", v_)
        for nm, (L, m, e) in s.lamps.items():
            on = sm(LAMP_ON[nm], LAMP_ON[nm] + .018, OVER.get("lamps", t)); fl = 1 + .05 * math.sin(clock * 5.1 + len(nm) * 2) + .03 * math.sin(clock * 11.7 + len(nm)); st(L, "energy", e * on * fl * OVER.get("boost", 1)); st(m.node_tree.nodes["E"].outputs[0], "default_value", 5 * on * fl)
        f = sm(.55, .64, OVER.get("lamps", t)); fl = 1 + .10 * math.sin(clock * 7.3) + .07 * math.sin(clock * 13.1 + 1) + .05 * math.sin(clock * 3.1); st(s.fire.data, "energy", 62 * f * fl * OVER.get("boost", 1)); st(MATS["flame"].node_tree.nodes["E"].outputs[0], "default_value", 15 * f); st(MATS["ember"].node_tree.nodes["E"].outputs[0], "default_value", 9 * f * fl); st(MATS["flame"].node_tree.nodes["T"].outputs[0], "default_value", clock * .55)
        if s.smoke: st(s.smoke.node_tree.nodes["T"].outputs[0], "default_value", clock * .22); st(s.smoke.node_tree.nodes["A"].outputs[0], "default_value", .55 + .45 * sm(.5, .7, t))
        st(bpy.data.node_groups["Snow"].nodes["amt"].outputs[0], "default_value", 0.)   # a summer film: snow stays on the far peaks only
        for q in s.sashes: st(q, "rotation_euler", q["side"] * -math.radians(104) * sm(.775, .845, t) * -1, 2)
