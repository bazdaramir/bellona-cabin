import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import cabin
a = args(); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
out = cabin.build({"oak": cabin.HERO, "mist": cabin.MIST, "peak": cabin.PEAK}[a[0]], sc.collection)
print("BUILD", round(time.time() - t0, 1), "polys", {o.name: len(o.data.polygons) for o in sc.objects})
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; n = NT(w.node_tree)
e = n("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(os.path.join(HDR, "kloofendal_48d_partly_cloudy_puresky", "kloofendal_48d_partly_cloudy_puresky_4k.hdr")); n.l.new(e.outputs[0], w.node_tree.nodes["Background"].inputs[0])
me = bpy.data.meshes.new("g"); me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new("g", me); sc.collection.objects.link(g); m, n, o = newmat("gg"); n.l.new(n("ShaderNodeBsdfDiffuse", i={0: (.06, .07, .035, 1)}).outputs[0], o.inputs[0]); me.materials.append(m)
for nm in ("bulb", "flame", "ember"): MATS[nm].node_tree.nodes["E"].outputs[0].default_value = {"bulb": 5, "flame": 25, "ember": 12}[nm]
def lamp(p, e, s, c=(1, .55, .25)): l = bpy.data.lights.new("l", "POINT"); l.energy = e; l.shadow_soft_size = s; l.color = c; x = bpy.data.objects.new("l", l); x.location = p; sc.collection.objects.link(x)
lamp((out["fire"][0] - .1, out["fire"][1], out["fire"][2] + .2), 120, .15); lamp((-1, 1, 2.8), 60, .2)
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "ONEAPI"; pr.get_devices()
for d in pr.devices: d.use = d.type == "ONEAPI"
sc.render.engine = "CYCLES"; sc.cycles.device = "GPU"; sc.cycles.samples = int(a[2]) if len(a) > 2 else 48; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; sc.render.resolution_x, sc.render.resolution_y = 1100, 720
V = {"front": ((6, -19, 6.5), (0, 0, 3.8), 35), "side": ((-16, -9, 4), (0, 0, 3.4), 35), "chim": ((15, -9, 7), (0, 0, 4), 35), "close": ((-3.5, -9.5, 2.3), (.3, -4.5, 2.2), 35), "in": ((-1.2, 2.3, 1.85), (1.4, -4.5, 1.75), 24), "in2": ((-2.4, -3.6, 2.3), (3.3, .8, 1.6), 24), "corner": ((-6.2, -7.2, 2.0), (-3.5, -4.5, 1.7), 50)}
for v in a[1].split(","):
    p, q, f = V[v]; c = bpy.data.cameras.new(v); c.lens = f; x = bpy.data.objects.new(v, c); sc.collection.objects.link(x); x.location = p; x.rotation_euler = (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.camera = x
    sc.render.filepath = os.path.join(ROOT, "renders", "test", f"{a[0]}_{v}.jpg"); sc.render.image_settings.file_format = "JPEG"; t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", v, round(time.time() - t, 1))
