import bpy,sys
print("VER",bpy.app.version_string, sys.version)
p=bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):
    try:
        p.compute_device_type=t
        p.get_devices()
        print("DEV",t,[(d.name,d.type) for d in p.devices])
    except Exception as e: print("DEV",t,"unavailable",str(e)[:120])
