import bpy, os, sys, re
ids=sys.argv[sys.argv.index('--')+1:]
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets','models')
for a in ids:
    try: bpy.ops.wm.open_mainfile(filepath=os.path.join(R,a,a+'.blend'))
    except Exception as e: print('ERR',a,str(e)[:150]); continue
    print('==',a,bpy.data.version)
    for o in bpy.data.objects:
        if o.type=='MESH': print('  ',o.name,'polys',len(o.data.polygons),'dim',[round(x,2) for x in o.dimensions],'loc',[round(x,2) for x in o.location],'mats',[m.name if m else None for m in o.data.materials][:4],'mods',[m.type for m in o.modifiers],'par',o.parent.name if o.parent else '')
        elif o.type!='MESH': print('  ',o.name,o.type)
    print('   libs',len(bpy.data.collections),[c.name for c in bpy.data.collections][:12])
