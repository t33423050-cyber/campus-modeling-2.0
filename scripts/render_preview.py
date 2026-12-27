# -*- coding: utf-8 -*-
import bpy, os, sys
from mathutils import Vector
args = sys.argv[sys.argv.index("--") + 1:]
out_dir = args[0]
prefix = args[1]
os.makedirs(out_dir, exist_ok=True)

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False

def make_cam(name, pos, target, ortho=None, lens=55):
    cd = bpy.data.cameras.new(name + "_data")
    ob = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(ob)
    ob.location = Vector(pos)
    if target is not None:
        d = Vector(target) - Vector(pos)
        ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    else:
        ob.rotation_euler = (0, 0, 0)
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.type = 'PERSP'; cd.lens = lens
    cd.clip_start = 0.1; cd.clip_end = 5000
    return ob

shots = [
    ("lib_top", ((206.4, 431.8, 500), None, 200, 55)),
    ("lib_oblique", ((520, -260, 200), (206.4, 431.8, 12), None, 60)),
    ("b3_top", ((18, 494, 500), None, 200, 55)),
    ("b3_oblique", ((200, 180, 180), (15, 495, 8), None, 55)),
    ("gate_site_top", ((-960, 273, 500), None, 170, 55)),
    ("gym_top", ((-75, 578, 500), None, 230, 55)),
    ("gym_oblique", ((80, 330, 190), (-75, 578, 12), None, 55)),
]
for name, (pos, target, ortho, lens) in shots:
    cam = make_cam(prefix + "_" + name, pos, target, ortho, lens)
    scene.camera = cam
    scene.render.filepath = os.path.join(out_dir, f"{prefix}_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", scene.render.filepath)
