"""One full-size frame with every memory line of Cycles.  blender -b film/build/scene.blend -P film/diag.py -- <t> <width> <spp> <gpu denoise 0|1> <tile>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import render, camera
a = args(); sc = bpy.context.scene; render.setup(sc, int(a[2]), .02, round(100 * int(a[1]) / 1920)); sc.cycles.denoising_use_gpu = a[3] == "1"
if int(a[4]): sc.cycles.use_auto_tile = True; sc.cycles.tile_size = int(a[4])
render.shot(sc, "desktop", float(a[0]), os.path.join(ROOT, "renders", "test", "diag.png")); print("DIAG OK", flush=True)
