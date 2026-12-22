"""All cabin materials. Layered: photo texture -> per-piece variation -> weathering -> damp base -> dirt under eaves -> moss -> snow."""
from lib import *

def world(n):
    g = n("ShaderNodeNewGeometry"); s = n("ShaderNodeSeparateXYZ", i={0: g.outputs["Position"]}); return g, s.outputs
def rnd(n): return n("ShaderNodeAttribute", attribute_name="rnd").outputs["Fac"]

def wood(name, aid, dark, mid, light, keep=.35, rough=(.55, .9), nstr=1., weather=0., damp=0., moss=0., snow=None, W=7., D=9., inside=None, spec=.3, vary=.35, eave=None, sat=1.):
    """Colour comes from the photo's luminance pushed through a wood ramp, keeping part of the photo's own colour."""
    m, n, out = newmat(name); g, p = world(n); r = rnd(n)
    d = tex(n, texpath(aid, "diff")); L = lum(n, d)
    L = n.math("ADD", L, n.math("MULTIPLY", n.math("SUBTRACT", r, .5), .10 * vary / .35))
    c = n.ramp(L, [(.06, dark), (.32, mid), (.72, light)])
    c = n.mix(1 - keep, d, c)
    big = n.noise(.9, 4, g.outputs["Position"]); fine = n.noise(14, 3, g.outputs["Position"])
    v = n.math("ADD", 1 - vary / 2, n.math("MULTIPLY", r, vary))
    c = n("ShaderNodeHueSaturation", i={"Color": c, "Value": v, "Saturation": sat, "Hue": .5}).outputs[0]
    ro = n("ShaderNodeMapRange", i={0: tex(n, texpath(aid, "rough"), color=False), 3: rough[0], 4: rough[1]}).outputs[0]
    if inside is not None:   # surfaces inside the room: clean, honey coloured
        ax = n.math("ABSOLUTE", p[0]); ay = n.math("ABSOLUTE", p[1])
        io = n.math("MULTIPLY", n.math("LESS_THAN", ax, W / 2 + .005), n.math("LESS_THAN", ay, D / 2 + .005))
        outm = n.math("SUBTRACT", 1, io)
        ci = n.mix(.8, d, n.ramp(L, [(.06, inside[0]), (.34, inside[1]), (.75, inside[2])]))
        ci = n("ShaderNodeHueSaturation", i={"Color": ci, "Value": v}).outputs[0]
    else: outm = 1.
    if weather:  # sun-greyed, streaky
        w = n.math("MULTIPLY", n.ramp(big, [(.38, 0.), (.68, 1.)]), n.math("MULTIPLY", weather, outm))
        c = n.mix(w, c, n.mix(.94, d, n.ramp(L, [(.08, (.045, .041, .037)), (.4, (.24, .215, .19)), (.8, (.42, .39, .35))])))
    if damp:
        z = n.math("ADD", p[2], n.math("MULTIPLY", n.math("SUBTRACT", big, .5), 1.1))
        dm = n.math("MULTIPLY", n("ShaderNodeMapRange", i={0: z, 1: 1.35, 2: .25, 3: 0., 4: 1.}, interpolation_type="SMOOTHSTEP").outputs[0], n.math("MULTIPLY", damp, outm))
        c = n.mix(n.math("MULTIPLY", dm, .72), c, (.035, .026, .016)); ro = n.math("SUBTRACT", ro, n.math("MULTIPLY", dm, .18))
    if eave:   # soot and dust just under the overhang
        z = n.math("ADD", p[2], n.math("MULTIPLY", n.math("SUBTRACT", fine, .5), .5))
        c = n.mix(n.math("MULTIPLY", n("ShaderNodeMapRange", i={0: z, 1: eave - .7, 2: eave + .1, 3: 0., 4: .5}).outputs[0], outm), c, (.03, .021, .014))
    if moss:
        nx = n("ShaderNodeSeparateXYZ", i={0: g.outputs["Normal"]}).outputs
        north = n("ShaderNodeMapRange", i={0: nx[0], 1: .1, 2: -.5, 3: .12, 4: 1.}).outputs[0]
        mk = n.math("ADD", n.math("MULTIPLY", big, .75), n.math("MULTIPLY", fine, .42)); mk = n.math("ADD", mk, n.math("MULTIPLY", north, .16))
        mk = n.math("ADD", mk, n.math("MULTIPLY", n.math("SUBTRACT", r, .5), .10)); mk = n.math("MULTIPLY", n.ramp(mk, [(.665, 0.), (.77, .8), (.92, 1.)]), n.math("MULTIPLY", north, moss), clamp=True)
        c = n.mix(mk, c, n.mix(fine, (.026, .040, .009), (.105, .135, .036))); ro = n.math("MAXIMUM", ro, mk)
    if inside is not None: c = n.mix(io, c, ci); ro = n.math("ADD", n.math("MULTIPLY", ro, outm), n.math("MULTIPLY", io, .52))
    sm = 0
    if snow is not None: c, ro, sm = add_snow(n, c, ro, snow)
    nm = n("ShaderNodeNormalMap", i={"Color": tex(n, texpath(aid, "nor_gl"), color=False), "Strength": nstr})
    if snow is not None: n.l.new(n.math("MULTIPLY", nstr, n.math("SUBTRACT", 1, n.math("MULTIPLY", sm, .85))), nm.inputs["Strength"])
    b = n("ShaderNodeBsdfPrincipled", i={"Base Color": c, "Roughness": ro, "Normal": nm, "Specular IOR Level": spec}); n.l.new(b.outputs[0], out.inputs[0]); return m

def logend():
    m, n, out = newmat("logend"); uv = n("ShaderNodeUVMap").outputs[0]; r = rnd(n)
    s = n("ShaderNodeSeparateXYZ", i={0: uv}).outputs; o = n("ShaderNodeCombineXYZ", i={0: s[0], 1: s[1], 2: n.math("MULTIPLY", r, 40)}).outputs[0]
    dst = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", s[0], s[0]), n.math("MULTIPLY", s[1], s[1])))
    wob = n.math("ADD", dst, n.math("MULTIPLY", n.noise(2.2, 3, o), .16))
    ring = n.math("SINE", n.math("MULTIPLY", wob, n.math("ADD", 75, n.math("MULTIPLY", r, 40))))
    ang = n.math("ARCTAN2", s[1], s[0]); av = n("ShaderNodeCombineXYZ", i={0: n.math("COSINE", ang), 1: n.math("SINE", ang), 2: n.math("MULTIPLY", r, 90)}).outputs[0]
    cr = n.math("ADD", n.noise(3.1, 3, av), n.math("MULTIPLY", n.noise(7, 2, o), .10))   # radial drying cracks
    crack = n.math("MULTIPLY", n("ShaderNodeMapRange", i={0: n.math("ABSOLUTE", n.math("SUBTRACT", cr, .53)), 1: .028, 2: .0, 3: 0., 4: 1.}).outputs[0], n("ShaderNodeMapRange", i={0: dst, 1: .12, 2: .6}).outputs[0])
    c = n.mix(n.math("ADD", .5, n.math("MULTIPLY", ring, .28)), (.12, .068, .034), (.30, .195, .11))
    c = n.mix(n.ramp(n.noise(3, 4, o), [(.35, 0.), (.7, .75)]), c, (.13, .11, .092)); c = n.mix(n("ShaderNodeMapRange", i={0: dst, 1: .84, 2: 1.}).outputs[0], c, (.05, .03, .018))
    c = n.mix(crack, c, (.008, .005, .003)); c, ro, _ = add_snow(n, c, .85, -.2)
    h = n.math("SUBTRACT", n.math("MULTIPLY", ring, .06), crack); b = n("ShaderNodeBump", i={"Height": h, "Strength": .5, "Distance": .01})
    n.l.new(n("ShaderNodeBsdfPrincipled", i={"Base Color": c, "Roughness": ro, "Normal": b, "Specular IOR Level": .2}).outputs[0], out.inputs[0])

def stone(name="stone", aid="marble_cliff_05", tint=((.052, .045, .038), (.150, .126, .102), (.285, .245, .200)), mossy=.6, soot=False, snow=0., nstr=1.2):
    m, n, out = newmat(name); g, p = world(n); r = rnd(n); d = tex(n, texpath(aid, "diff")); L = lum(n, d)
    c = n.ramp(n.math("ADD", L, n.math("MULTIPLY", n.math("SUBTRACT", r, .5), .28)), [(.12, tint[0]), (.42, tint[1]), (.8, tint[2])])
    hue = n("ShaderNodeHueSaturation", i={"Color": c, "Hue": n.math("ADD", .485, n.math("MULTIPLY", r, .03)), "Saturation": n.math("ADD", .5, n.math("MULTIPLY", n.math("FRACT", n.math("MULTIPLY", r, 7.3)), 1.0)), "Value": n.math("ADD", .75, n.math("MULTIPLY", n.math("FRACT", n.math("MULTIPLY", r, 3.7)), .5))}).outputs[0]
    c = n.mix(.3, hue, d); f = n.noise(7, 5, g.outputs["Position"]); big = n.noise(1.4, 3, g.outputs["Position"])
    if mossy:
        k = n.math("ADD", n.math("MULTIPLY", f, .6), n.math("MULTIPLY", big, .5)); low = n("ShaderNodeMapRange", i={0: p[2], 1: 3., 2: .1, 3: .0, 4: .12}).outputs[0]
        k = n.math("MULTIPLY", n.ramp(n.math("ADD", k, low), [(.6, 0.), (.72, 1.)]), mossy); c = n.mix(k, c, n.mix(f, (.022, .034, .008), (.085, .10, .03)))
    if soot: c = n.mix(n("ShaderNodeMapRange", i={0: n.math("ADD", p[2], n.math("MULTIPLY", f, .5)), 1: 1.2, 2: 1.9, 3: .75, 4: 0.}).outputs[0], c, (.02, .017, .015))
    ro = .82; sm = 0
    if snow is not None: c, ro, sm = add_snow(n, c, ro, snow)
    nm = n("ShaderNodeNormalMap", i={"Color": tex(n, texpath(aid, "nor_gl"), color=False), "Strength": nstr})
    b = n("ShaderNodeBump", i={"Height": f, "Strength": .35, "Distance": .02, "Normal": nm})
    n.l.new(n("ShaderNodeBsdfPrincipled", i={"Base Color": c, "Roughness": ro, "Normal": b, "Specular IOR Level": .3}).outputs[0], out.inputs[0])

def simple(name, col, rough=.6, metal=0., bump=0., bscale=60, var=.2, snow=None):
    m, n, out = newmat(name); g, p = world(n); f = n.noise(bscale, 3, g.outputs["Position"]); r = rnd(n)
    c = n("ShaderNodeHueSaturation", i={"Color": (*col, 1), "Value": n.math("ADD", 1 - var, n.math("ADD", n.math("MULTIPLY", f, var), n.math("MULTIPLY", r, var)))}).outputs[0]
    ro = n.math("ADD", rough - .1, n.math("MULTIPLY", f, .2))
    if snow is not None: c, ro, _ = add_snow(n, c, ro, snow)
    k = {"Base Color": c, "Roughness": ro, "Metallic": metal}
    if bump: k["Normal"] = n("ShaderNodeBump", i={"Height": f, "Strength": bump, "Distance": .01})
    n.l.new(n("ShaderNodeBsdfPrincipled", i=k).outputs[0], out.inputs[0])

def cloth(name, a, b, stripe=None, scale=5.):
    m, n, out = newmat(name); uv = n("ShaderNodeUVMap").outputs[0]; mp = n("ShaderNodeMapping", i={0: uv, 3: (scale, scale, scale)}).outputs[0]
    d = tex(n, texpath("wool_boucle", "diff"), mp); L = lum(n, d); c = n.ramp(L, [(.15, a), (.75, b)])
    if stripe:
        v = n("ShaderNodeSeparateXYZ", i={0: uv}).outputs[1]
        for pos, wd, col in stripe: c = n.mix(n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", v, pos)), wd), c, n.mix(L, tuple(x * .5 for x in col), col))
    nm = n("ShaderNodeNormalMap", i={"Color": tex(n, texpath("wool_boucle", "nor_gl"), mp, color=False), "Strength": 1.})
    n.l.new(n("ShaderNodeBsdfPrincipled", i={"Base Color": c, "Roughness": .95, "Normal": nm, "Sheen Weight": .35, "Sheen Roughness": .5, "Specular IOR Level": .1}).outputs[0], out.inputs[0])

def glass():
    """Old, slightly wavy panes. Thin-pane model: no caustics, cheap and noise free."""
    m, n, out = newmat("glass"); g, p = world(n); b = n("ShaderNodeBump", i={"Height": n.noise(2.6, 2, g.outputs["Position"]), "Strength": .10, "Distance": .06})
    fr = n("ShaderNodeFresnel", i={"IOR": 1.52, "Normal": b}); fr = n.math("MULTIPLY", fr, 1.0, clamp=True)
    t = n("ShaderNodeBsdfTransparent", i={0: (.975, .987, .98, 1)}); gl = n("ShaderNodeBsdfAnisotropic", i={"Roughness": .02, "Normal": b, "Color": (1, 1, 1, 1)})
    lp = n("ShaderNodeLightPath"); f = n.math("MULTIPLY", fr, n.math("SUBTRACT", 1, lp.outputs["Is Shadow Ray"]))
    f = n.math("MULTIPLY", f, n.math("SUBTRACT", 1, g.outputs["Backfacing"]))   # inside the pane the Fresnel node gives total reflection past 41 degrees: black glass
    x = n("ShaderNodeMixShader", i={0: f}); n.l.new(t.outputs[0], x.inputs[1]); n.l.new(gl.outputs[0], x.inputs[2]); n.l.new(x.outputs[0], out.inputs[0])

def emit(name, col, strength):
    """Strength node is called 'E' and is keyframed in light.py."""
    m, n, out = newmat(name); v = n("ShaderNodeValue"); v.name = "E"; v.outputs[0].default_value = strength
    n.l.new(n("ShaderNodeEmission", i={0: (*col, 1), 1: v}).outputs[0], out.inputs[0])

def flame():
    """Flame sheets: a tapering, turbulent mask with a blackbody-like gradient. 'T' moves the noise upward."""
    m, n, out = newmat("flame"); uv = n("ShaderNodeSeparateXYZ", i={0: n("ShaderNodeUVMap").outputs[0]}).outputs; r = rnd(n)
    T = n("ShaderNodeValue"); T.name = "T"; E = n("ShaderNodeValue"); E.name = "E"; E.outputs[0].default_value = 0
    w = n("ShaderNodeCombineXYZ", i={0: n.math("MULTIPLY", uv[0], 2.4), 1: n.math("SUBTRACT", n.math("MULTIPLY", uv[1], 1.5), T), 2: n.math("MULTIPLY", r, 30)}).outputs[0]
    N = n.noise(1.6, 4, w); x = n.math("ABSOLUTE", n.math("ADD", n.math("SUBTRACT", uv[0], .5), n.math("MULTIPLY", n.math("SUBTRACT", N, .5), n.math("MULTIPLY", uv[1], 1.1))))
    prof = n.math("MULTIPLY", n.math("POWER", n.math("SUBTRACT", 1, uv[1], clamp=True), .8), .42)
    k = n.math("SUBTRACT", prof, x); k = n.math("ADD", n.math("MULTIPLY", k, 5.), n.math("MULTIPLY", n.math("SUBTRACT", N, .55), 1.6), clamp=True)
    k = n.math("MULTIPLY", k, n("ShaderNodeMapRange", i={0: uv[1], 1: 0., 2: .10}).outputs[0]); k = n.math("MINIMUM", k, 1)
    c = n.ramp(k, [(0., (.9, .10, .006)), (.45, (1., .30, .03)), (1., (1., .62, .20))])
    e = n("ShaderNodeEmission", i={0: c, 1: n.math("MULTIPLY", n.math("MULTIPLY", k, k), E)}); t = n("ShaderNodeBsdfTransparent")
    a = n("ShaderNodeAddShader"); n.l.new(e.outputs[0], a.inputs[0]); n.l.new(t.outputs[0], a.inputs[1]); n.l.new(a.outputs[0], out.inputs[0])

def ember():
    m, n, out = newmat("ember"); g, p = world(n); f = n.noise(16, 4, g.outputs["Position"]); E = n("ShaderNodeValue"); E.name = "E"; E.outputs[0].default_value = 0
    k = n.ramp(f, [(.46, 0.), (.62, 1.)]); up = n("ShaderNodeSeparateXYZ", i={0: g.outputs["Normal"]}).outputs[2]
    k = n.math("MULTIPLY", k, n("ShaderNodeMapRange", i={0: up, 1: .7, 2: -.3}).outputs[0])
    b = n("ShaderNodeBsdfPrincipled", i={"Base Color": n.mix(f, (.012, .010, .009), (.10, .09, .085)), "Roughness": .95, "Emission Color": (1., .16, .02, 1), "Emission Strength": n.math("MULTIPLY", k, E)})
    n.l.new(b.outputs[0], out.inputs[0])

def build_all(cfg):
    W, D = cfg["W"], cfg["D"]; top = cfg["FZ"] + cfg["WH"]; T = cfg.get("tone", 1.)
    t = lambda c: tuple(x * T for x in c)
    wood("log", "beam_wall_01", t((.070, .028, .009)), t((.335, .155, .050)), t((.600, .345, .140)), keep=.06, weather=.05, damp=.35, eave=top, W=W, D=D, inside=((.075, .036, .014), (.36, .205, .095), (.62, .42, .24)), snow=-.12, nstr=1.3)
    wood("trim", "weathered_brown_planks", t((.050, .019, .006)), t((.370, .150, .042)), t((.620, .315, .110)), keep=.14, weather=.05, damp=.3, snow=0., W=W, D=D, inside=((.05, .022, .009), (.27, .135, .055), (.50, .30, .15)))
    wood("board", "weathered_brown_planks", t((.055, .021, .007)), t((.360, .155, .046)), t((.600, .320, .120)), keep=.16, weather=.08, damp=.2, eave=top + 9, W=W, D=D, inside=((.06, .028, .011), (.31, .165, .075), (.56, .36, .19)), snow=-.3)
    wood("deck", "weathered_brown_planks", (.055, .024, .009), (.380, .190, .072), (.600, .370, .175), keep=.18, weather=.15, damp=.2, snow=.12, vary=.4, rough=(.4, .85))
    wood("shake", "weathered_brown_planks", (.012, .011, .011), (.046, .042, .041), (.105, .096, .092), keep=.05, weather=.08, snow=.25, vary=.45, rough=(.6, .95), nstr=1.4)
    wood("floor", "wood_floor_worn", (.05, .024, .011), (.24, .125, .058), (.50, .31, .17), keep=.4, rough=(.32, .6), vary=.3)
    wood("oak", "oak_wood_planks", (.05, .026, .012), (.23, .13, .065), (.50, .33, .19), keep=.4, rough=(.35, .6), vary=.25)
    wood("bark", "pine_bark", (.02, .013, .009), (.12, .080, .055), (.28, .20, .15), keep=.6, nstr=1.8, vary=.4, snow=-.05, rough=(.8, 1.))
    wood("split", "oak_wood_planks", (.12, .068, .034), (.33, .215, .125), (.58, .42, .27), keep=.2, rough=(.7, .95), vary=.5, snow=-.05)
    logend(); stone(mossy=0); stone("pathstone", "mossy_rock", ((.05, .05, .045), (.15, .145, .13), (.30, .29, .265)), .9, snow=.1); stone("firestone", mossy=0, soot=True, snow=None)
    simple("mortar", (.10, .088, .072), .95, bump=.6, bscale=22); simple("chink", (.20, .165, .125), .95, bump=.6, bscale=30)
    simple("iron", (.028, .026, .025), .55, .8, .15, 80); simple("gutter", (.075, .062, .052), .5, .85, .1, 30, snow=-.1)
    simple("soot", (.005, .0045, .004), .95); simple("clay", (.42, .30, .20), .7); simple("tea", (.10, .028, .006), .08, var=.05)
    cloth("rug", (.10, .035, .022), (.34, .13, .075), [(.08, .018, (.62, .52, .38)), (.92, .018, (.62, .52, .38)), (.2, .035, (.05, .055, .05)), (.8, .035, (.05, .055, .05)), (.5, .06, (.62, .52, .38)), (.5, .025, (.10, .035, .022))], 7)
    cloth("blanket", (.28, .235, .175), (.72, .64, .52), [(.12, .02, (.30, .12, .06)), (.2, .02, (.30, .12, .06)), (.8, .02, (.30, .12, .06)), (.88, .02, (.30, .12, .06))], 6); cloth("blanket2", (.045, .062, .048), (.17, .21, .165), None, 6); cloth("linen", (.42, .37, .29), (.78, .72, .62), None, 5)
    glass(); flame(); ember(); emit("bulb", (1., .60, .27), 0)
