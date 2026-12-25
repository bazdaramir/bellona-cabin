"""Three cabins, each its own building, setting and hour, plus the closing night picture.
  blender -b --factory-startup -P film/cabins.py -- mist|oak|peak|night [width] [samples] [shot numbers]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import cabin, forest, props, light, air, render
# shot: (light preset, sun azimuth, sun height or None, lamps lit, outdoors, eye, target, lens, f-stop)
SET = {
 "mist": dict(cfg="MIST", forest=dict(density=1.3, close=6.), shots=[("morning", 168, 42, 0, 1, (-9.5, -14.5, 1.9), (.2, .2, 3.15), 31, 5.6), ("golden", 158, 24, 0, 0, (-1.55, 1.75, 1.72), (1.1, -3.4, 1.62), 22, 5.6), ("late", 200, 12, 1, 0, (-1.7, -2.2, 1.75), (2.1, .9, 1.45), 22, 5.6)]),
 "oak": dict(cfg="HERO", forest=dict(density=1.), shots=[("golden", 190, 26, 1, 1, (12.5, -17.5, 1.9), (-.2, -.4, 3.8), 32, 5.6), ("morning", 160, 30, 0, 0, (-1.9, 2.9, 1.78), (1.3, -4.5, 1.80), 21, 5.6), ("late", 196, 10, 1, 0, (-2.5, -3.6, 1.95), (3.2, 1.1, 1.65), 21, 5.6)]),
 "peak": dict(cfg="PEAK", forest=dict(density=.40, alps=1.45), shots=[("late", 252, 14, 1, 1, (-13.5, -20., 2.4), (.3, -.5, 4.5), 32, 5.6), ("golden", 162, 20, 0, 0, (-2.3, 3.6, 1.8), (1.5, -5.6, 1.9), 21, 5.6), ("dusk", 230, None, 1, 0, (-3.1, -4.6, 2.0), (3.8, .9, 1.75), 21, 5.6)]),
 "day": dict(cfg="HERO", forest=dict(density=1.), shots=[("morning", 118, 24, 0, 0, (-6.9, -10.6, 2.35), (1.6, -5.6, 1.55), 32, 4.), ("morning", 165, 38, 0, 1, (18.5, -10.5, 1.6), (0, -1.2, 3.1), 35, 5.6), ("noon", 185, 52, 0, 1, (3.6, -20.5, 1.25), (0, -4., 3.35), 26, 5.6), ("night", 200, None, 1, 0, (-2.3, 2.2, 1.75), (3.1, -1.6, 1.45), 24, 4.)]),
 "night": dict(cfg="HERO", forest=dict(density=1.), shots=[("blue", 262, None, 1, 1, (-8.5, -25., 1.9), (4.0, 0, 6.2), 34, 4.5)])}
T0 = max(os.path.getmtime(os.path.join(ROOT, "film", q)) for q in ("cabins.py", "materials.py", "cabin.py"))
def main():
    a = args(); who = a[0]; W = int(a[1]) if len(a) > 1 else 1920; spp = int(a[2]) if len(a) > 2 else 128; S = SET[who]; pick = [int(q) for q in a[3].split(",")] if len(a) > 3 else range(1, len(S["shots"]) + 1)
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; C = lambda n: (lambda c: (sc.collection.children.link(c), c)[1])(bpy.data.collections.new(n)); cc, cp, cf, cl = C("Cabin"), C("Props"), C("Forest"), C("Light"); cfg = getattr(cabin, S["cfg"])
    out = cabin.build(cfg, cc); f = forest.build(cf, cams=(), dims=(cfg["W"], cfg["D"]), views=[q[5] for q in S['shots'] if q[4]], **S["forest"]); lamps = props.dress(cp, f["lib"], out, cfg); day = light.Day(sc, cl, out, lamps); air.apply(); render.slim(); render.setup(sc, spp, .015, 100); sc.render.use_motion_blur = False; sc.render.resolution_x, sc.render.resolution_y = W, round(W * 9 / 16)
    d = os.path.join(ROOT, "renders", os.environ.get("CABOUT", "cabins")); os.makedirs(d, exist_ok=True); print("BUILT", who, round(time.time() - t0), "s", flush=True)
    for i, (pre, az, el, lit, outd, eye, tgt, lens, fs) in enumerate(S["shots"], 1):
        if i not in pick: continue
        done = os.path.join(d, "night.png" if who == "night" else f"{who}-{i}.png")
        if os.path.exists(done) and os.path.getmtime(done) > T0 and int.from_bytes(open(done, 'rb').read(24)[16:20], 'big') == W: continue   # small tests do not count
        z = float(forest.H(np.array([eye[0]]), np.array([eye[1]]))[0]) if outd else 0; eye = (eye[0], eye[1], eye[2] + z); day.camz = np.full(240, eye[2]); light.OVER.clear(); light.OVER.update(light.PRESET[pre], az=az, lamps=1. if lit else 0.); el is not None and light.OVER.update(el=el); (not outd and pre in ('morning', 'noon', 'golden')) and light.OVER.update(expo=light.OVER['expo'] + .9, lamps=1.);   # rooms by day: open the lens, light the fire
        day.state(.5, None, 11. + i)
        c = bpy.data.cameras.new("c"); c.lens = lens; c.clip_start = .03; c.clip_end = 20000; c.dof.use_dof = True; c.dof.aperture_fstop = fs; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); o.location = eye; v = Vector(tgt) - Vector(eye); o.rotation_euler = v.to_track_quat("-Z", "Y").to_euler(); c.dof.focus_distance = v.length * .92; sc.camera = o
        p = os.path.join(d, "night.png" if who == "night" else f"{who}-{i}.png"); sc.render.filepath = p + ".part.png"; t1 = time.time(); bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True); os.replace(p + ".part.png", p); print("SHOT", who, i, round(time.time() - t1, 1), "s", flush=True)
main(); print("ALLDONE", flush=True)
