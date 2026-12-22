"""Fog solved analytically along every camera ray: exponential height fog plus distance haze, drifting banks, and a glow toward the sun.
Lives inside the materials, so edges, depth of field, motion blur, leaves and glass are all correct, and it adds no noise."""
from lib import *
VAL = ("rho", "k", "beta", "fr", "fg", "fb", "gr", "gg", "gb", "sx", "sy", "sz", "drift", "camz")
def group():
    g = bpy.data.node_groups.get("Air")
    if g: return g
    g = bpy.data.node_groups.new("Air", "ShaderNodeTree"); g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader"); g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    n = NT(g); gi, go = n("NodeGroupInput"), n("NodeGroupOutput"); V = values(n); geo = n("ShaderNodeNewGeometry"); P = n("ShaderNodeSeparateXYZ", i={0: geo.outputs["Position"]}).outputs; I = n("ShaderNodeSeparateXYZ", i={0: geo.outputs["Incoming"]}).outputs; dist = n("ShaderNodeCameraData").outputs["View Distance"]
    zc = n.math("ADD", P[2], n.math("MULTIPLY", I[2], dist)); ex = lambda z: n.math("EXPONENT", n.math("MINIMUM", n.math("MULTIPLY", n.math("MULTIPLY", z, V["k"]), -1), 5.)); dz = n.math("ADD", n.math("SUBTRACT", P[2], zc), .0031)
    far_ = n.math("MAXIMUM", n.math("DIVIDE", n.math("SUBTRACT", ex(zc), ex(P[2])), n.math("MULTIPLY", V["k"], dz)), 0)
    x_ = n.math("MULTIPLY", n.math("MULTIPLY", dz, V["k"]), .5); x2 = n.math("MULTIPLY", x_, x_); ser = n.math("ADD", 1, n.math("MULTIPLY", x2, n.math("ADD", 1 / 6, n.math("MULTIPLY", x2, n.math("ADD", 1 / 120, n.math("MULTIPLY", x2, 1 / 5040))))))
    near_ = n.math("MULTIPLY", ex(n.math("MULTIPLY", n.math("ADD", zc, P[2]), .5)), ser); pick = n.math("LESS_THAN", x2, 4.)   # series near level rays, closed form elsewhere: no singular line at eye height
    avg = n.math("ADD", n.math("MULTIPLY", near_, pick), n.math("MULTIPLY", far_, n.math("SUBTRACT", 1, pick)))
    pv = n("ShaderNodeCombineXYZ", i={0: n.math("ADD", P[0], V["drift"]), 1: P[1], 2: n.math("MULTIPLY", P[2], 2.2)}).outputs[0]; bank = n.math("ADD", .35, n.math("MULTIPLY", n.ramp(n.noise(.021, 3, pv), [(.32, 0.), (.68, 1.)]), 1.3))
    near = n("ShaderNodeMapRange", i={0: dist, 1: 4., 2: 30.}).outputs[0]
    tau = n.math("ADD", n.math("MULTIPLY", n.math("MULTIPLY", n.math("MULTIPLY", V["rho"], near), bank), n.math("MULTIPLY", avg, dist)), n.math("MULTIPLY", V["beta"], dist)); f = n.math("SUBTRACT", 1, n.math("EXPONENT", n.math("MULTIPLY", tau, -1)))
    d = [n.math("MULTIPLY", I[i], -1) for i in range(3)]; em = n("ShaderNodeEmission", i={0: colour(n, V, d)}); f = n.math("MULTIPLY", f, n("ShaderNodeLightPath").outputs["Is Camera Ray"]); x = n("ShaderNodeMixShader", i={0: f}); n.l.new(gi.outputs[0], x.inputs[1]); n.l.new(em.outputs[0], x.inputs[2]); n.l.new(x.outputs[0], go.inputs[0]); return g
def values(n):
    V = {}
    for k in VAL: v = n("ShaderNodeValue"); v.name = v.label = k; V[k] = v.outputs[0]; v.outputs[0].default_value = .1
    return V
def colour(n, V, d):
    c = n.math("MAXIMUM", n.math("ADD", n.math("ADD", n.math("MULTIPLY", d[0], V["sx"]), n.math("MULTIPLY", d[1], V["sy"])), n.math("MULTIPLY", d[2], V["sz"])), 0); w = n.math("ADD", n.math("MULTIPLY", n.math("POWER", c, 5), .55), n.math("MULTIPLY", n.math("POWER", c, 40), .75))
    return n("ShaderNodeCombineColor", i={i: n.math("ADD", V["f" + k], n.math("MULTIPLY", V["g" + k], w)) for i, k in enumerate("rgb")}).outputs[0]
def world_air(w):
    """Same fog in front of the sky."""
    n = NT(w.node_tree); out = next(x for x in w.node_tree.nodes if x.type == "OUTPUT_WORLD"); src = out.inputs[0].links[0].from_socket; V = values(n); I = n("ShaderNodeSeparateXYZ", i={0: n("ShaderNodeTexCoord").outputs["Generated"]}).outputs; up = n.math("MAXIMUM", I[2], .004)
    t1 = n.math("DIVIDE", n.math("MULTIPLY", V["rho"], n.math("EXPONENT", n.math("MULTIPLY", n.math("MULTIPLY", V["camz"], V["k"]), -1))), n.math("MULTIPLY", V["k"], up)); t2 = n.math("DIVIDE", n.math("MULTIPLY", V["beta"], 2600.), n.math("ADD", up, .10)); f = n.math("SUBTRACT", 1, n.math("EXPONENT", n.math("MULTIPLY", n.math("ADD", t1, t2), -1))); f = n.math("MULTIPLY", f, n("ShaderNodeLightPath").outputs["Is Camera Ray"])
    bg = n("ShaderNodeBackground", i={0: colour(n, V, I)}); x = n("ShaderNodeMixShader", i={0: f}); n.l.new(src, x.inputs[1]); n.l.new(bg.outputs[0], x.inputs[2]); n.l.new(x.outputs[0], out.inputs[0])
def apply():
    g = group()
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.split(".")[0] in ("flame", "smoke", "glass"): continue
        t = m.node_tree; out = next((x for x in t.nodes if x.type == "OUTPUT_MATERIAL"), None)
        if not out or not out.inputs[0].links or any(x.type == "GROUP" and x.node_tree == g for x in t.nodes): continue
        sock = out.inputs[0]; s = sock.links[0].from_node
        if s.type == "MIX_SHADER" and "glass" not in m.name.lower():
            k = [i for i in (1, 2) if s.inputs[i].links and s.inputs[i].links[0].from_node.type == "BSDF_TRANSPARENT"]
            if k: sock = s.inputs[3 - k[0]]
        src = sock.links[0].from_socket; a = t.nodes.new("ShaderNodeGroup"); a.node_tree = g; t.links.new(src, a.inputs[0]); t.links.new(a.outputs[0], sock)
def trees(sc): return [group().nodes, sc.world.node_tree.nodes]
