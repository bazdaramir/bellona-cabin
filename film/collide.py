"""Walk both flights and measure the room around the lens in every frame.   blender -b film/build/scene.blend -P film/collide.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import camera
def main():
    sc = bpy.context.scene; SKIP = ("scatter_grass", "scatter_far", "scatter_dry", "scatter_needles", "scatter_flower", "peaks", "range", "hills", "valley", "smoke", "snow", "flame", "cam_")
    for o in sc.objects:   # moving air is not an obstacle
        if any(k in o.name.lower() for k in SKIP): o.hide_set(True); o.hide_viewport = True
    n = 90; i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    for kind, c in [q for q in camera.CFG.items() if not args() or q[0] in args()]:
        N = c["N"]; cam = bpy.data.objects["cam_" + kind]; res = []; prev = None; X = camera.track(kind)[0]
        for f in range(N):
            t = f / (N - 1) * (sc.frame_end - sc.frame_start)
            if f == 0 or t / sc.frame_end > .77: sc.frame_set(int(t), subframe=t - int(t)); dg = bpy.context.evaluated_depsgraph_get()   # outdoors nothing solid moves
            e = Vector(X[f]); best = (99, "-")
            for d in D:
                hit, p, _, _, o, _ = sc.ray_cast(dg, e, Vector(d), distance=3.)
                if hit and (p - e).length < best[0]: best = ((p - e).length, o.name)
            cross = "-"
            if prev is not None:   # did the lens pass through anything between frames?
                v = e - prev
                if v.length > 1e-6:
                    hit, p, _, _, o, _ = sc.ray_cast(dg, prev, v.normalized(), distance=v.length)
                    if hit: cross = o.name
            res.append((best[0], best[1], cross)); prev = e
        bad = [(f, round(r[0], 2), r[1]) for f, r in enumerate(res) if r[0] < .35]; thru = [(f, r[2]) for f, r in enumerate(res) if r[2] != "-"]; near = sorted([(round(r[0], 2), f, r[1]) for f, r in enumerate(res)])[:10]
        print("COLLIDE", kind, "closer than 0.35 m:", bad[:20], "| passes through:", thru[:20], "| nearest:", near, flush=True)
main()
