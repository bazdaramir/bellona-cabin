"""Export, per frame: detail points (screen 0..1, y down, visible or hidden) and the cabin's screen box, so page text can stay attached and off the cabin.
  blender -b film/build/scene.blend -P film/points.py"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import camera
from bpy_extras.object_utils import world_to_camera_view as w2c
PT = {"wood": (-3.62, 4.86, 2.05), "chimney": (4.55, .28, 8.0), "deck": (-4.52, -7.70, 1.66)}
def main():
    sc = bpy.context.scene; out = {}; cab = [o for o in bpy.data.collections["Cabin"].objects if o.name in ("logs", "shakes", "stonework", "deck", "frame")]; corners = np.array([(x, y, z) for x in (-4.4, 4.6) for y in (-6.2, 5.4) for z in (0, 3.0)] + [(0, -6.2, 8.3), (0, 5.4, 8.3), (4.6, .1, 9.1), (3.6, -.6, 9.1)] + [(x, -7.9, z) for x in (-4.7, 4.7) for z in (0, 1.65)])
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); bv = [BVHTree.FromObject(o, dg) for o in cab]
    for k, c in camera.CFG.items():
        N = c["N"]; cam = bpy.data.objects["cam_" + k]; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = c["res"]; sc.render.resolution_percentage = 100; P = {n: [] for n in PT}; B = []
        for i in range(N):
            f = i / (N - 1) * (sc.frame_end - sc.frame_start); sc.frame_set(int(f), subframe=f - int(f)); e = cam.matrix_world.translation
            for n, p in PT.items():
                p = Vector(p); s = w2c(sc, cam, p); d = p - e; L = d.length; vis = s.z > 0 and 0 < s.x < 1 and 0 < s.y < 1 and not any((h := b.ray_cast(e, d.normalized(), L - .35))[0] for b in bv); P[n].append([round(s.x, 4), round(1 - s.y, 4), int(vis)])
            q = [w2c(sc, cam, Vector(v)) for v in corners]; q = [v for v in q if v.z > .1]; B.append([round(min(max(f([a for a in v]), -1), 2), 3) for f, v in ((min, [v.x for v in q]), (min, [1 - v.y for v in q]), (max, [v.x for v in q]), (max, [1 - v.y for v in q]))] if q else [0, 0, 1, 1])
        out[k] = dict(frames=N, points=P, box=B)
    p = os.path.join(ROOT, "web", "src", "points.json"); json.dump(out, open(p, "w"), separators=(",", ":")); print("POINTS", {k: {n: sum(v[2] for v in a) for n, a in o["points"].items()} for k, o in out.items()})
main()
