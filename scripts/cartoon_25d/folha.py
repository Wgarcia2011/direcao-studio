# Quadros de conferência a 50%: blender -b cena.blend -P folha.py -- 20,110,300  → chk/ ao lado do .blend
import bpy, sys
fs = [int(x) for x in sys.argv[sys.argv.index("--") + 1].split(",")]
sc = bpy.context.scene; sc.render.resolution_percentage = 50; sc.eevee.taa_render_samples = 16
for f in fs:
    sc.frame_set(f); sc.render.filepath = bpy.path.abspath(f"//chk/c_{f:04d}.png"); bpy.ops.render.render(write_still=True)
