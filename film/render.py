"""Build the film scene and render it. Finished frames are skipped, so it can be stopped and restarted at any time.
  blender -b --factory-startup -P film/render.py -- build
  blender -b film/build/scene.blend -P film/render.py -- stills  desktop 0,15,30,45,60,75,88,100 [width] [samples]
  blender -b film/build/scene.blend -P film/render.py -- film    desktop|mobile [first last]
  blender -b film/build/scene.blend -P film/render.py -- preview desktop|mobile [first last step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import camera
SCENE = os.path.join(ROOT, "film", "build", "scene.blend")
def setup(sc, samples=96, noise_=.02, scale=100):
    pr = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try: pr.compute_device_type = t; pr.get_devices()
        except TypeError: continue
        if any(d.type == t for d in pr.devices): break
    for d in pr.devices: d.use = d.type != "CPU"
    gpu = any(d.type != "CPU" for d in pr.devices); sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "GPU" if gpu else "CPU"; print("DEVICE", c.device, [d.name for d in pr.devices if d.use])
    c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = noise_; c.adaptive_min_samples = 24; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"; c.denoising_use_gpu = bool(os.environ.get("DENOISE_GPU"))
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transmission_bounces = 2; c.volume_bounces = 0; c.transparent_max_bounces = 14; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3.; c.sample_clamp_direct = 0; c.blur_glossy = 1.; c.use_light_tree = True; c.use_animated_seed = True; c.volume_step_rate = 3.; c.volume_max_steps = 128
    for m in bpy.data.materials: m.cycles.emission_sampling = "NONE"   # the haze adds a trace of emission everywhere; without this every leaf triangle becomes a lamp (1.2 GB and 23 s per frame). Real light comes from the lamp objects.
    sc.render.use_persistent_data = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .05; sc.render.resolution_percentage = scale; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"; sc.render.image_settings.compression = 30
SPP = 40   # samples of the final film; the denoiser gets albedo and normals
KEEP2K = ("fir_tree", "pine_tree", "grass_medium_01", "Rockingchair")
def slim():
    """The GPU shares the machine's memory: small props and undergrowth get 1K copies of their maps. Cabin wood and trees keep theirs."""
    d = os.path.join(ROOT, "film", "build", "tex"); os.makedirs(d, exist_ok=True); n = 0
    for im in bpy.data.images:
        f = bpy.path.abspath(im.filepath).replace("\\", "/")
        if "/models/" not in f or im.size[0] < 2048 or any(k.lower() in f.lower() for k in KEEP2K): continue
        q = os.path.join(d, os.path.basename(f)); cs = im.colorspace_settings.name; n += 1
        if not os.path.exists(q): im.scale(1024, 1024); im.filepath_raw = q; im.file_format = "PNG" if q.lower().endswith("png") else "JPEG"; im.save()
        im.filepath = q; im.reload(); im.colorspace_settings.name = cs
    print("SLIM", n, "maps")
def build(fog=True):
    import cabin, forest, props, light
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; C = lambda n: (lambda c: (sc.collection.children.link(c), c)[1])(bpy.data.collections.new(n)); cc, cp, cf, cl = C("Cabin"), C("Props"), C("Forest"), C("Light")
    out = cabin.build(cabin.HERO, cc); f = forest.build(cf); lamps = props.dress(cp, f["lib"], out, cabin.HERO); day = light.Day(sc, cl, out, lamps, fog); import air; air.apply()
    N = camera.CFG["desktop"]["N"]; sc.render.fps = 24; sc.frame_start, sc.frame_end = 0, N - 1
    for k in camera.CFG: o = camera.add_camera(k, sc, N)   # both cameras share one 240-frame timeline
    sc.camera = bpy.data.objects["cam_desktop"]
    for i in range(N): day.state(i / (N - 1), i, i / (N - 1) * 40)
    sc["points"] = dict(wood=[-3.60, -4.92, 1.75], chimney=[4.42, -.75, 7.4], deck=[2.9, -7.75, 1.62]); setup(sc); slim(); print("BUILT", round(time.time() - t0), "s"); bpy.ops.wm.save_as_mainfile(filepath=SCENE); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
def unwrap():
    """The sun passes north between two keys and its angle jumps by a full turn; a frame between them would get the sun from the wrong side."""
    for ac in bpy.data.actions:
        for fc in ac.fcurves:
            if fc.data_path != "rotation_euler": continue
            K = fc.keyframe_points; o = 0.
            for i in range(1, len(K)):
                d = K[i].co[1] + o - K[i - 1].co[1]; o -= 2 * math.pi * round(d / (2 * math.pi)); q = K[i].co[1]; K[i].co[1] = q + o; K[i].handle_left[1] += o; K[i].handle_right[1] += o
            if o: print("UNWRAPPED", ac.name, flush=True)
def shot(sc, kind, t, path):
    """Any t: frames between keys are interpolated, so 150 phone frames share the 240-frame timeline."""
    c = camera.CFG[kind]; sc.camera = bpy.data.objects["cam_" + kind]; sc.render.resolution_x, sc.render.resolution_y = c["res"]; f = t * (sc.frame_end - sc.frame_start); sc.frame_set(int(f), subframe=f - int(f)); tmp = path + ".part.png"; sc.render.filepath = tmp; t0 = time.time(); bpy.ops.render.render(write_still=True); os.replace(tmp, path); print("SHOT", kind, round(t, 3), round(time.time() - t0, 1), "s", flush=True)
if __name__ == "__main__":
    a = args(); sc = bpy.context.scene; unwrap()
    if a[0] == "build": build("nofog" not in a)
    elif a[0] == "stills":
        w = int(a[3]) if len(a) > 3 else 1920; setup(sc, int(a[4]) if len(a) > 4 else 96, .02, round(100 * w / camera.CFG[a[1]]["res"][0])); d = os.path.join(ROOT, "renders", "stills"); os.makedirs(d, exist_ok=True)
        for p in a[2].split(","):
            q = os.path.join(d, f"{a[1]}_{int(float(p)):03d}.png")
            if not (os.path.exists(q) and os.path.getmtime(q) > os.path.getmtime(SCENE)): shot(sc, a[1], float(p) / 100, q)
        print("ALLDONE", flush=True)
    elif a[0] == "ticks":     # final frames by tick (see plan.py): ticks desktop 0,12,24 [samples] [folder]
        from plan import N as NN, SUB
        setup(sc, int(a[3]) if len(a) > 3 else SPP, .02, 100); d = os.path.join(ROOT, "renders", a[4] if len(a) > 4 else "final", a[1]); os.makedirs(d, exist_ok=True)
        for k in map(int, a[2].split(",")):
            p = os.path.join(d, f"{k:04d}.png")
            if not os.path.exists(p): shot(sc, a[1], k / ((NN[a[1]] - 1) * SUB), p)
        print("ALLDONE", flush=True)
    else:
        pv = a[0] == "preview"; N = camera.CFG[a[1]]["N"]; setup(sc, 20 if pv else SPP, .06 if pv else .02, 50 if pv else 100); d = os.path.join(ROOT, "renders", "preview_raw" if pv else "final", a[1]); os.makedirs(d, exist_ok=True); f0, f1 = (int(a[2]), int(a[3])) if len(a) > 3 else (0, N - 1); step = int(a[4]) if len(a) > 4 else 1
        for i in range(f0, f1 + 1, step):
            p = os.path.join(d, f"{i:04d}.png")
            if not os.path.exists(p): shot(sc, a[1], i / (N - 1), p)
        print("ALLDONE", flush=True)
