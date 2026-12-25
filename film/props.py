"""Dress the cabin with the downloaded props, blankets, lamps and lanterns."""
from lib import *
def dress(coll, lib, out, cfg, seed=3):
    rg = random.Random(seed); P = {o.name.split(".")[0]: o for o in lib["prop"]}; W, D, FZ, WH, RZ, top = out["dims"]; hw, hd = W / 2, D / 2; lamps = {}
    def put(nm, loc, rot=0., s=1., tilt=(0, 0)):
        k = next((x for x in P if x.startswith(nm)), None)
        if not k: print("no prop", nm); return
        o = bpy.data.objects.new("prop_" + k, P[k].data); o.location = loc; o.rotation_euler = (tilt[0], tilt[1], rot); o.scale = (s,) * 3; coll.objects.link(o); return o
    tx, ty, tz = out["table"]; q = lambda a: rg.gauss(0, a)
    for dx, dy, r in ((.10, -.30, .5), (-.12, .12, 2.6)): put("tea_set_01_saucer_circular_03", (tx + dx, ty + dy, tz), r); put("tea_set_01_cup_small_01", (tx + dx, ty + dy, tz + .012), r); tea = MB(1); tea.grid(lambda u, v: (tx + dx + .036 * u * math.cos(v * 6.2832), ty + dy + .036 * u * math.sin(v * 6.2832), tz + .066), 3, 16, "tea"); tea.obj("tea", coll)
    put("tea_set_01_teapot_01", (tx + .08, ty + .40, tz), 1.1); 
    k = next((x for x in P if x.startswith("tea_set_01_teapot_01_lid")), None); base = next(x for x in P if x == "tea_set_01_teapot_01"); o = [x for x in coll.objects if x.name.startswith("prop_tea_set_01_teapot")][0]; o.data = P[base].data; put(k, (tx + .08, ty + .40, tz + .0), 1.1)
    xs, shy, sw, lv = out["shelf"]; bk = sorted([x for x in P if x.startswith("book_")]); 
    for li, (a, n_) in enumerate(((-.42, 0), (-.44, 21), (-.44, 13), (-.05, 10))):
        y = shy + a * sw
        for i in range(n_): k = rg.choice(bk); w = P[k].dimensions.x; y += w + .003; put(k, (xs - .03, y, lv[li] + .017), math.pi / 2 + q(.03), .95 + rg.random() * .1, (0, q(.03)))
    put("wicker_basket", (xs, shy, lv[0] + .016), 1.57, .9)
    def lamp(name, loc, e, r=.05, bulb=.015):
        b = MB(1); b.stone((0, 0, 0), (bulb * 1.6, bulb * 1.6, bulb * 3.2), mat="bulb", n=3, rough=0, sharp=2.2); m = MATS["bulb"].copy(); m.name = "bulb_" + name; ob = b.obj("flame_" + name, coll, loc=loc); ob.data.materials[0] = m; ob.visible_shadow = False
        L = bpy.data.lights.new("L_" + name, "POINT"); L.color = (1., .71, .45); L.shadow_soft_size = r; L.energy = 0; lo = bpy.data.objects.new("L_" + name, L); lo.location = Vector(loc) + Vector((0, 0, .03)); lo.visible_glossy = False; coll.objects.link(lo); lamps[name] = (L, m, e)
    put("vintage_oil_lamp", (xs - .02, shy + sw * .28, lv[4] + .016)); lamp("shelf", (xs - .02, shy + sw * .28, lv[4] + .21), 16)
    if out.get("sofa"):
        sx, sy = out["sofa"]; put("sofa_02", (sx, sy, FZ), math.pi / 2, 1.); dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); dg.update()
        from mathutils.bvhtree import BVHTree
        so = [o for o in coll.objects if o.name.startswith("prop_sofa")][0]; bvh = BVHTree.FromObject(so, dg); MI = so.matrix_world.inverted(); nx, ny = 46, 40; Z = np.zeros((nx + 1, ny + 1)); w, l = 1.35, .72; cx, cy = sx + .12, sy - .62
        for i in range(nx + 1):
            for j in range(ny + 1): h = bvh.ray_cast(MI @ Vector((cx + (i / nx - .5) * w, cy + (j / ny - .5) * l, 5)), Vector((0, 0, -1))); Z[i, j] = h[0].z if h[0] else -.02
        for _ in range(2): A = np.pad(Z, 1, mode="edge"); Z = np.max([A[1 + i:A.shape[0] - 1 + i, 1 + j:A.shape[1] - 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)   # thick cloth: nothing pokes through
        for _ in range(9): A = np.pad(Z, 1, mode="edge"); Z = np.maximum(Z, (A[2:, 1:-1] + A[:-2, 1:-1] + A[1:-1, 2:] + A[1:-1, :-2]) / 4)
        b = MB(6); b.grid(lambda u, v: (cx + (u - .5) * w + .012 * math.sin(v * 17), cy + (v - .5) * l * (1 + .06 * math.sin(u * 5)), FZ + Z[int(round(u * nx)), int(round(v * ny))] + .026 + .010 * math.sin(v * 21 + u * 6) + .006 * math.sin(u * 23)), nx, ny, "blanket"); o = b.obj("throw", coll); md = o.modifiers.new("t", "SOLIDIFY"); md.thickness = .012; md = o.modifiers.new("s", "SUBSURF"); md.render_levels = md.levels = 1
    if out.get("chair"): cx, cy = out["chair"]; put("Rockingchair_01", (cx + .35, cy + .15, FZ), 2.2)
    fx, fy, fz = out["fire"]; X0 = fx - .28; b = MB(9)
    for i in range(7): b.log((X0 - .30, out["fire"][1] + 1.18 + (i % 4) * .125 + (i // 4) * .06, FZ + .06 + (i // 4) * .11), (X0 + .12, out["fire"][1] + 1.18 + (i % 4) * .125 + (i // 4) * .06, FZ + .06 + (i // 4) * .11), .056 + rg.random() * .008, "bark", seg=12, rough=.09, strips=None)
    # folded blankets and a coat of small things on the mantel
    for i, m in enumerate(("blanket2", "linen", "blanket")): b.stone((xs - .01, shy - sw * .22, lv[3] + .055 + i * .072), (.235, .40, .072), mat=m, n=8, rough=.02, sharp=5, scale=.5)
    b.obj("hearthwood", coll); hb = FZ + 1.42 + .165
    for i, y in enumerate((-.85, -.72)): put("brass_candleholder_0" + str(i + 1), (X0 + .03, fy + y, hb)); 
    put("vintage_oil_lamp", (X0 + .02, fy + .82, hb)); lamp("mantel", (X0 + .02, fy + .82, hb + .19), 14)
    if "loft" in out and cfg["storeys"] > 1: ly, lz = out["loft"]; lamp("loft", (-.4, ly + 1.2, lz + 1.15), 34, .12, .05); lamp("back", (.2, hd * .62, lz - .55), 30, .12, .05); cord = MB(2); cord.log((.2, hd * .62, lz - .48), (.2, hd * .62, lz - .2), .006, "iron", "iron", None, 8, 0, .5, 0, 0); cord.obj("cord", coll)
    else: lamp("back", (.0, hd * .55, FZ + 1.9), 26, .12, .05)
    lamp("side", (-hw + .55, -hd * .42, FZ + 1.75), 16, .10, .04)
    # deck
    dw, ya, yb, st = out["deck"]; ym = (ya + yb) / 2; put("Rockingchair_01", (hw * .52, ym + .15, FZ), .35 + 0); put("Rockingchair_01", (hw * .98, ym - .05, FZ), -.25)
    ln = lambda nm, x, y, z, r, e: (put("wooden_lantern_01", (x, y, z), r), lamp(nm, (x, y, z + .15), e, .04))
    ln("porch", out["door"][1] + .55 if W > 6 else out["door"][1] + .32, -hd - .55, FZ, .3, 7); ln("step", st[1] + .28, yb + .32, FZ, 1.2, 5); ln("rail", hw * .76, ym - .35, FZ, .7, 4)
    bx, by, bz = out["block"]; put("wooden_axe_03", (bx + .05, by - .03, bz + .47), .6, 1.0, (math.pi - .42, .12))
    return lamps
