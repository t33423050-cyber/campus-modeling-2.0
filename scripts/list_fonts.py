import bpy, json, sys
out=sys.argv[sys.argv.index("--")+1]
json.dump({"fonts":sorted([f.name for f in bpy.data.fonts]),"meshes_count":len(bpy.data.meshes),"curves":sorted([c.name for c in bpy.data.curves])},open(out,"w",encoding="utf-8"),ensure_ascii=False)

