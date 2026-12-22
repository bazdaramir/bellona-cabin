"""Turn the downloaded models into one light library (film/build/library.blend):
low-detail tree levels, one mesh per object, compact foliage/bark materials with per-instance variation and first snow.
Run film/fetch.py first.   blender -b --factory-startup -P film/assets.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
BUILD = os.path.join(ROOT, "film", "build"); LIB = os.path.join(BUILD, "library.blend")
# asset: (object names, group, foliage?)
A = {
 "fir_tree_01": (["fir_tree_01_a_LOD1", "fir_tree_01_b_LOD1", "fir_tree_01_c_LOD1"], "tree"),
 "pine_tree_01": (["pine_tree_01_a_LOD2", "pine_tree_01_b_LOD2", "pine_tree_01_c_LOD2"], "tree"),
 "fir_sapling_medium": (["fir_sapling_medium_a_LOD1", "fir_sapling_medium_b_LOD1", "fir_sapling_medium_c_LOD0"], "young"),
 "fir_sapling": (["fir_sapling_a", "fir_sapling_b", "fir_sapling_c"], "sapling"), "pine_sapling_small": (["pine_sapling_small_a", "pine_sapling_small_b"], "sapling"),
 "fern_02": (["fern_02_a", "fern_02_b", "fern_02_c", "fern_02_d"], "fern"),
 "grass_medium_01": (["grass_medium_01_geonodes_large_a_LOD1", "grass_medium_01_geonodes_large_b_LOD1", "grass_medium_01_geonodes_mid_a_LOD1", "grass_medium_01_geonodes_mid_b_LOD0", "grass_medium_01_geonodes_mid_c_LOD0", "grass_medium_01_geonodes_small_a_LOD0"], "grass"),
 "shrub_04": (None, "shrub"), "dandelion_01": (None, "flower"), "flower_ursinia": (None, "flower"), "periwinkle_plant": (None, "flower"), "moss_01": (None, "moss"), "grass_medium_02": (None, "drygrass"),
 "rock_moss_set_01": (None, "rock"), "rock_moss_set_02": (None, "rock"), "boulder_01": (["boulder_01_LOD2"], "rock"),
 "tree_stump_01": (None, "stump"), "tree_stump_02": (None, "stump"), "dead_tree_trunk": (None, "deadwood"), "dead_tree_trunk_02": (["dead_tree_trunk_02_LOD2"], "deadwood"), "dry_branches_medium_01": (None, "branch"),
 "tea_set_01": (["tea_set_01_cup_small_01", "tea_set_01_saucer_circular_03", "tea_set_01_teapot_01", "tea_set_01_teapot_01_lid"], "prop"), "wooden_axe_03": (None, "prop"),
 "wooden_lantern_01": (None, "prop"), "vintage_oil_lamp": (["vintage_oil_lamp", "vintage_oil_lamp_glass"], "prop"), "Rockingchair_01": (None, "prop"), "throw_pillows_01": (None, "prop"),
 "book_encyclopedia_set_01": ([f"book_encyclopedia_set_01_book{i:02d}" for i in range(1, 13)], "prop"), "wicker_basket_01": (None, "prop"), "modern_arm_chair_01": (None, "prop"), "sofa_02": (None, "prop"), "brass_candleholders": (None, "prop"),
}
JOIN = {"wooden_lantern_01", "sofa_02"}
FOL = ("tree", "young", "sapling", "fern", "grass", "shrub", "moss", "drygrass", "flower")

def material(aid, mname, group):
    key = f"{aid}|{mname}|{group}"
    if key in MATS: return MATS[key]
    d = os.path.join(MOD, aid, "textures"); fs = os.listdir(d); low = {f.lower(): f for f in fs}
    dif = [f for f in low if "_diff" in f and "dry_diff" not in f]
    pick = lambda pre: next((f for f in dif if f.startswith(pre + "_diff")), None)
    base = pick(mname.lower()) or next((pick(mname.lower().replace(a, b)) for a, b in (("_dead_branches", "_bark"), ("_branches_dead", "_branches"), ("_legs", "_legs")) if a in mname.lower() and pick(mname.lower().replace(a, b))), None) or pick(aid.lower()) or max(dif, key=lambda f: len(os.path.commonprefix([f, mname.lower()])))
    pre = base[:base.index("_diff")]; get = lambda *ks: next((os.path.join(d, low[f]) for k in ks for f in sorted(low) if f.startswith(pre + "_" + k)), None)
    m, n, out = newmat(key); m.name = f"{mname}"; glass_ = "glass" in mname.lower()
    if glass_:
        t = n("ShaderNodeBsdfTransparent", i={0: (.93, .95, .93, 1)}); g = n("ShaderNodeBsdfAnisotropic", i={"Roughness": .06}); f = n("ShaderNodeFresnel", i={0: 1.5}); x = n("ShaderNodeMixShader", i={0: f}); n.l.new(t.outputs[0], x.inputs[1]); n.l.new(g.outputs[0], x.inputs[2]); n.l.new(x.outputs[0], out.inputs[0]); return m
    c = tex(n, os.path.join(d, low[base])); al = get("alpha", "mask"); leaf = group in FOL and al and not any(k in mname for k in ("bark", "trunk", "branch"))
    oi = n("ShaderNodeObjectInfo").outputs["Random"]; r2 = n.math("FRACT", n.math("MULTIPLY", oi, 13.7)); rg = get("rough"); ro = tex(n, rg, color=False) if rg else .7; ng = get("nor_gl")
    nm = n("ShaderNodeNormalMap", i={"Color": tex(n, ng, color=False), "Strength": 1.}).outputs[0] if ng else None
    if group in FOL or group in ("rock", "stump", "deadwood", "branch"):
        hue = {"grass": .528, "fern": .512, "drygrass": .515, "shrub": .505}.get(group, .5) + (.098 if leaf and aid.startswith("pine") else .060 if leaf and aid.startswith("fir") else 0)   # pines ship olive-brown
        sat, val = {"grass": (1.30, 1.45), "fern": (1.32, 1.45), "tree": (1.08, 1.26), "young": (1.08, 1.32), "sapling": (1.06, 1.28), "flower": (1.05, 1.1), "rock": (.6, .75), "drygrass": (.9, 1.0), "shrub": (1.2, 1.3)}.get(group, (.95, .95))
        c = n("ShaderNodeHueSaturation", i={"Color": c, "Hue": n.math("ADD", hue - .012, n.math("MULTIPLY", oi, .024)), "Saturation": n.math("ADD", sat - .12, n.math("MULTIPLY", r2, .24)), "Value": n.math("ADD", val * .72, n.math("MULTIPLY", r2, val * .56))}).outputs[0]
        if group == "tree" and not leaf:   # lichen and moss on the trunks
            g = n("ShaderNodeNewGeometry"); k = n.ramp(n.noise(2.4, 4, g.outputs["Position"]), [(.52, 0.), (.68, .55)]); c = n.mix(k, c, (.06, .068, .035))
    if group != "prop" or aid in ("Rockingchair_01",): c, ro, _ = add_snow(n, c, ro, {"tree": .1, "young": .05, "grass": -.25, "fern": -.2}.get(group, 0.) if aid != "Rockingchair_01" else -.35)
    if leaf:
        k = {"Base Color": c, "Roughness": .55, "Specular IOR Level": .25}
        if nm: k["Normal"] = nm
        b = n("ShaderNodeBsdfPrincipled", i=k); tr = n("ShaderNodeBsdfTranslucent", i={0: n("ShaderNodeHueSaturation", i={"Color": c, "Hue": .485, "Saturation": 1.15, "Value": 1.35}).outputs[0]})
        x = n("ShaderNodeMixShader", i={0: .28}); n.l.new(b.outputs[0], x.inputs[1]); n.l.new(tr.outputs[0], x.inputs[2])
        t = n("ShaderNodeBsdfTransparent"); y = n("ShaderNodeMixShader", i={0: n.math("GREATER_THAN", tex(n, al, color=False), .42)}); n.l.new(t.outputs[0], y.inputs[1]); n.l.new(x.outputs[0], y.inputs[2]); n.l.new(y.outputs[0], out.inputs[0])
    else:
        k = {"Base Color": c, "Roughness": ro, "Specular IOR Level": .35}
        if nm: k["Normal"] = nm
        mt = get("metal")
        if mt: k["Metallic"] = tex(n, mt, color=False)
        if al and group == "prop": k["Alpha"] = tex(n, al, color=False)
        n.l.new(n("ShaderNodeBsdfPrincipled", i=k).outputs[0], out.inputs[0])
    return m

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; os.makedirs(BUILD, exist_ok=True); keep = []
    for aid, (names, group) in A.items():
        p = os.path.join(MOD, aid, aid + ".blend")
        if not os.path.exists(p): print("MISSING", aid); continue
        with bpy.data.libraries.load(p) as (src, dst):
            want = names or [o for o in src.objects if "LOD" not in o and "node" not in o.lower() and "sphere" not in o.lower() and "flame" not in o]
            if not names and not want: want = [o for o in src.objects if "LOD1" in o and "node" not in o.lower()] or list(src.objects)
            dst.objects = [o for o in want if o in src.objects]
        obs = [o for o in dst.objects if o and o.type == "MESH" and len(o.data.polygons) > 3]
        for o in obs:
            sc.collection.objects.link(o); o.modifiers.clear(); o.parent = None
        if aid in JOIN:
            bpy.context.view_layer.update()
            for o in bpy.context.selected_objects: o.select_set(False)
            for o in obs: o.data = o.data.copy(); o.select_set(True)
            bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); obs = [obs[0]]
        for o in obs:
            o.location = (0, 0, 0); o["group"] = group; o["asset"] = aid; mn = [s.name.split(".")[0] if s else (aid + "_trunk_c") for s in o.data.materials]
            for i, s in enumerate(mn): o.data.materials[i] = material(aid, s, group)
            keep.append(o)
    import broadleaf
    for o in broadleaf.grow_all(): sc.collection.objects.link(o); keep.append(o)
    print("LIB", {o.name: (o["group"], len(o.data.polygons)) for o in keep})
    for t in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.node_groups): 
        for x in list(t):
            if x.users == 0: t.remove(x)
    bpy.ops.wm.save_as_mainfile(filepath=LIB, compress=False); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
if __name__ == "__main__": main()
