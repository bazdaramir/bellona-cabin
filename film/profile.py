"""Time one frame under different cost cuts. blender -b scene.blend -P film/profile.py -- 0.45 8 base,lite,..."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import render, camera
a = args(); sc = bpy.context.scene; t = float(a[0]); spp = int(a[1]); p = bpy.context.preferences.addons["cycles"].preferences; print("ONEAPIRT", getattr(p, "use_oneapirt", None))
render.setup(sc, spp, .0, 50); sc.cycles.use_adaptive_sampling = False
def go(nm): t0 = time.time(); render.shot(sc, "desktop", t, os.path.join(ROOT, "renders", "test", "prof.png")); print("PROF", nm, round(time.time() - t0, 1), flush=True)
def noiseless(tree, d):
    for x in tree.nodes:
        if x.type == "TEX_NOISE": x.inputs["Detail"].default_value = min(x.inputs["Detail"].default_value, d)
for v in a[2].split(","):
    if v == "rt": p.use_oneapirt = True
    if v == "nort": p.use_oneapirt = False
    if v == "air0": noiseless(bpy.data.node_groups["Air"], 0)
    if v == "snow0": noiseless(bpy.data.node_groups["Snow"], 0)
    if v == "tb6": sc.cycles.transparent_max_bounces = 6
    if v == "b3": sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1
    if v == "nomb": sc.render.use_motion_blur = False
    if v == "notree": sc.cycles.use_light_tree = False
    if v == "nograss":
        for o in bpy.data.objects:
            if o.name.startswith("scatter_grass"): o.hide_render = True
    if v == "opaque":
        for m in bpy.data.materials:
            if m.use_nodes:
                for x in m.node_tree.nodes:
                    if x.type == "MATH" and x.operation == "GREATER_THAN" and abs(x.inputs[1].default_value - .42) < .001: x.inputs[1].default_value = -1
    if v == "nosmoke": bpy.data.objects["smoke"].hide_render = True
    go(v)
