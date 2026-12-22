"""Fast shaded panorama of the three ranges, to judge mountain shapes without a render.   blender -b --factory-startup -P film/skyline.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import forest
R = {}; o_ = forest.polar
def cap(name, coll, *a, **k):
    r = o_(name, coll, *a, **k)
    if name in ("hills", "range", "peaks"): R[name] = (r[1].reshape(a[2], a[3]), r[2].reshape(a[2], a[3]), np.array([v.co.z for v in r[0].data.vertices]).reshape(a[2], a[3]))
    if name == "peaks": raise StopIteration
    return r
forest.polar = cap; c = bpy.data.collections.new("x")
try: forest.build(c, cams=())
except StopIteration: pass
W, Ht = 1800, 420; im = np.ones((Ht, W)) * .93; ez = 8
for nm, haze in (("peaks", .55), ("range", .3), ("hills", .1)):
    X, Y, Z = R[nm]; nr, na = Z.shape; ii = (np.arange(W) / W * na).astype(int); r = np.hypot(X, Y); el = np.degrees(np.arctan2(Z - ez, r)); gz = np.gradient(Z, axis=1) / (r * 2 * np.pi / na); gr = np.gradient(Z, axis=0) / np.gradient(r, axis=0); sh = np.clip(.55 + .55 * gz - .35 * gr, .05, 1) / np.sqrt(1 + gz ** 2 + gr ** 2) ** .4; sl = np.degrees(np.arctan(np.hypot(gz, gr))); print("SLOPE", nm, np.percentile(sl, (50, 80, 95, 99)).round(), "top deg", el.max(0).min().round(1), el.max(0).max().round(1))
    for px, i in enumerate(ii):
        for j in range(nr - 1, -1, -1):
            y = int(Ht * .72 - el[j, i] / 360 * W * 2.2); 
            if y < Ht: im[max(y, 0):, px] = sh[j, i] * (1 - haze) + .9 * haze
a = np.ones((Ht, W, 4), np.float32); a[..., :3] = im[::-1, :, None]; q = bpy.data.images.new("s", W, Ht); q.pixels.foreach_set(a.ravel()); q.filepath_raw = os.path.join(ROOT, "renders", "test", "skyline.png"); q.file_format = "PNG"; q.save()
