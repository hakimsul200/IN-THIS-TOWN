"""Draw one still of every set (a stand-in actor for scale) and write a contact sheet.  Blender script:

    blender -b --python bounce/tools/preview_sets.py -- out_dir [name ...]
"""
import os
import sys
import traceback

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
RENDER = os.path.join(HERE, "..", "render")
sys.path.insert(0, RENDER)
sys.path.insert(0, os.path.join(RENDER, "setlib"))
args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
names = args[1:]
os.makedirs(out, exist_ok=True)
if not names:
    names = sorted(f[:-3] for f in os.listdir(os.path.join(RENDER, "setlib")) if f.endswith(".py") and not f.startswith(("wg_", "worldgen", "_")))
    names = [n for n in names if os.path.exists(os.path.join(RENDER, "setlib", n + ".json"))]

import sets as S  # noqa: E402

bad = []
for n in names:
    if os.path.exists(os.path.join(out, n + ".png")):
        continue
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        S.CUTAWAYS.clear()
        import worldgen
        worldgen.reset()
        scene = bpy.context.scene
        scene.render.engine = "BLENDER_EEVEE"
        scene.render.resolution_x, scene.render.resolution_y = 270, 480
        scene.eevee.taa_render_samples = 2
        info = S.build(n, scene)
        for o in bpy.data.objects:
            if '_front' in o.name:
                o.hide_render = True
        bpy.ops.mesh.primitive_cube_add(location=(0, 0, 2.6), scale=(0.9, 0.5, 2.6))
        bpy.context.object.data.materials.append(S.mat("actor", "#ff4d4d", 0.5))
        bpy.ops.object.camera_add(location=(0, 17, 6.0))
        cam = bpy.context.object
        import math
        cam.rotation_euler = (math.radians(84), 0, math.radians(180))
        cam.data.lens = 24
        scene.camera = cam
        for c in S.CUTAWAYS:
            pass
        scene.render.filepath = os.path.join(out, n + ".png")
        bpy.ops.render.render(write_still=True)
        print("OK", n)
    except Exception as e:  # noqa: BLE001
        bad.append(n)
        print("FAIL", n, type(e).__name__, str(e)[:200])
        traceback.print_exc()
print("FAILED:", bad)
