# Logo 3D metálico (silhueta extrudada + logo como textura, letras escuras em relevo): render RGBA.
# Uso: blender -b --factory-startup --python logo3d.py -- LOGO.png CONTORNO.json PASTA_SAIDA FRAMES RES [--still N]
import bpy, bmesh, json, math, os, sys
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
BASE = os.path.dirname(os.path.abspath(__file__))
LOGO, CONTOUR, OUT = argv[0], argv[1], argv[2]
FRAMES = int(argv[3]) if len(argv) > 3 else 90
RES = int(argv[4]) if len(argv) > 4 else 1080

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
data = json.load(open(CONTOUR))
W, H = data['w'], data['h']
S = 2.0 / H  # altura do logo = 2 m
pts = [((x - W / 2) * S, (H / 2 - y) * S) for x, y in data['pts']]

me = bpy.data.meshes.new('Palheta'); ob = bpy.data.objects.new('Palheta', me)
sc.collection.objects.link(ob)
bm = bmesh.new()
vs = [bm.verts.new((x, 0.0, y)) for x, y in pts]
front = bm.faces.new(vs)
bm.normal_update()
if front.normal.y > 0:
    front.normal_flip()  # frente olha para -Y (câmera)
ex = bmesh.ops.extrude_face_region(bm, geom=[front])
newv = [g for g in ex['geom'] if isinstance(g, bmesh.types.BMVert)]
bmesh.ops.translate(bm, verts=newv, vec=(0, 0.07, 0))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
uv = bm.loops.layers.uv.new('UV')
for f in bm.faces:
    for l in f.loops:
        x, z = l.vert.co.x, l.vert.co.z
        u = x / S / W + 0.5; v = z / S / H + 0.5
        l[uv].uv = (1 - u, v) if l.vert.co.y > 0.035 else (u, v)
bm.to_mesh(me); bm.free()
for p in me.polygons:
    p.use_smooth = True
bev = ob.modifiers.new('Bevel', 'BEVEL'); bev.width = 0.02; bev.segments = 4
bev.limit_method = 'ANGLE'; bev.angle_limit = math.radians(50)

# Material: dourado metálico, letras escuras foscas em relevo leve
mat = bpy.data.materials.new('Ouro'); mat.use_nodes = True
nt = mat.node_tree; N = nt.nodes; L = nt.links
bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
img = N.new('ShaderNodeTexImage')
img.image = bpy.data.images.load(LOGO)
img.extension = 'EXTEND'
uvn = N.new('ShaderNodeUVMap'); uvn.uv_map = 'UV'; L.new(uvn.outputs[0], img.inputs[0])
lum = N.new('ShaderNodeRGBToBW'); L.new(img.outputs['Color'], lum.inputs[0])
ramp = N.new('ShaderNodeValToRGB')  # 0 = letra, 1 = ouro
ramp.color_ramp.elements[0].position = 0.16; ramp.color_ramp.elements[1].position = 0.30
L.new(lum.outputs[0], ramp.inputs[0])
gold = N.new('ShaderNodeRGB'); gold.outputs[0].default_value = (1.0, 0.64, 0.2, 1)
ink = N.new('ShaderNodeRGB'); ink.outputs[0].default_value = (0.006, 0.005, 0.004, 1)
mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
L.new(ramp.outputs[0], mix.inputs['Factor'])
L.new(ink.outputs[0], mix.inputs[6]); L.new(gold.outputs[0], mix.inputs[7])
L.new(mix.outputs[2], bsdf.inputs['Base Color'])
L.new(ramp.outputs[0], bsdf.inputs['Metallic'])
rough = N.new('ShaderNodeMapRange')
rough.inputs['To Min'].default_value = 0.8; rough.inputs['To Max'].default_value = 0.24
spec = N.new('ShaderNodeMapRange'); spec.inputs['To Min'].default_value = 0.08; spec.inputs['To Max'].default_value = 0.5
L.new(ramp.outputs[0], spec.inputs['Value']); L.new(spec.outputs[0], bsdf.inputs['Specular IOR Level'])
L.new(ramp.outputs[0], rough.inputs['Value']); L.new(rough.outputs[0], bsdf.inputs['Roughness'])
bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.4; bump.invert = True
L.new(ramp.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], bsdf.inputs['Normal'])
ob.data.materials.append(mat)

# Mundo só para reflexos (o filme é transparente)
world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links
bg = next(n for n in wn if n.type == 'BACKGROUND')
tc = wn.new('ShaderNodeTexCoord'); sep = wn.new('ShaderNodeSeparateXYZ')
wl.new(tc.outputs['Generated'], sep.inputs[0])
wr = wn.new('ShaderNodeValToRGB')
wr.color_ramp.elements[0].color = (0.015, 0.012, 0.01, 1)
wr.color_ramp.elements[1].color = (1.0, 0.88, 0.66, 1)
wr.color_ramp.elements[0].position = 0.48; wr.color_ramp.elements[1].position = 0.7
wl.new(sep.outputs['Z'], wr.inputs[0]); wl.new(wr.outputs[0], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 0.7


def area(name, loc, energy, size, color=(1, 0.95, 0.85)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld); lo.location = loc; sc.collection.objects.link(lo)
    tr = lo.constraints.new('TRACK_TO'); tr.target = ob
    tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'


area('Key', (-2.6, -3.2, 2.4), 600, 2.5)
area('Rim', (2.8, 1.5, 1.6), 900, 1.8, (1, 0.8, 0.55))
area('Fill', (2.2, -3.0, -1.2), 200, 3.0)
area('Top', (0, -1.0, 4.0), 300, 4.0)

cd = bpy.data.cameras.new('Cam'); cd.lens = 70
cam = bpy.data.objects.new('Cam', cd); cam.location = (0, -6.3, 0)
cam.rotation_euler = (math.radians(90), 0, 0)
sc.collection.objects.link(cam); sc.camera = cam

# Animação: entra girando (2 voltas desacelerando), pousa e balança de leve
sc.frame_start = 1; sc.frame_end = FRAMES; sc.render.fps = 30
ob.rotation_mode = 'XYZ'


def key(f, rz, rx, z, s):
    ob.rotation_euler = (math.radians(rx), 0, math.radians(rz)); ob.location = (0, 0, z); ob.scale = (s, s, s)
    for p in ('rotation_euler', 'location', 'scale'):
        ob.keyframe_insert(p, frame=f)


key(1, -780, 25, -0.6, 0.3)
key(30, -12, -6, 0.04, 1.03)
key(40, 6, 3, 0.0, 1.0)
key(52, -3, -1.5, 0.0, 1.0)
key(66, 5, 2, 0.02, 1.0)
key(FRAMES, -4, -2, 0.0, 1.0)

r = sc.render
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try:
        r.engine = eng; break
    except TypeError:
        pass
r.resolution_x = RES; r.resolution_y = RES; r.film_transparent = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
try:
    sc.view_settings.view_transform = 'Standard'
except TypeError:
    pass
try:
    sc.eevee.taa_render_samples = 48
except Exception:
    pass
r.filepath = os.path.join(OUT, '')
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'logo3d.blend'))
print('ENGINE', r.engine)
if '--still' in argv:
    sc.frame_set(int(argv[argv.index('--still') + 1]))
    r.filepath = os.path.join(OUT, 'still.png')
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
