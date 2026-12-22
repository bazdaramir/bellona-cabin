"""What the scene costs in memory.   blender -b film/build/scene.blend -P film/memory.py"""
import bpy, collections
L = []
for i in bpy.data.images:
    if i.users and i.size[0]: L.append((i.size[0] * i.size[1] * max(i.channels, 1) * (i.depth / max(i.channels, 1) / 8) / 1e6, i.name, tuple(i.size), i.depth))
L.sort(reverse=True); print("IMAGES MB", round(sum(x[0] for x in L)), len(L)); [print("IMG", round(x[0]), *x[1:]) for x in L[:24]]
M = sorted(((sum(len(p.vertices) - 2 for p in o.data.polygons) if len(o.data.polygons) < 2e6 else len(o.data.polygons) * 2, o.name) for o in bpy.data.objects if o.type == "MESH"), reverse=True); print("TRIS M", round(sum(m[0] for m in M) / 1e6, 2)); print("BIG", M[:24])
