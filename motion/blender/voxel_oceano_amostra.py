"""Amostra autoral voxel, sem montagem ou mídias externas. Blender offline."""
import bpy, math, random, sys
from pathlib import Path
from mathutils import Vector

out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
if (out/'cena.blend').exists():
    raise RuntimeError('Preserve a versão existente')
(out/'frames').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 16
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.resolution_percentage = 100
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 144
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = str(out/'frames')+'/'
sc.view_settings.view_transform = 'AgX'
sc.world = bpy.data.worlds.new('Oceano noturno')
sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.012,.035,.065,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = .45
random.seed(26)

def mat(name, color, emission=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=.68
    if emission:
        p.inputs['Emission Color'].default_value=(*color,1)
        p.inputs['Emission Strength'].default_value=emission
    return m

blues=[mat('Pele azul '+str(i), c) for i,c in enumerate([(.035,.19,.29),(.05,.25,.36),(.075,.31,.42),(.09,.35,.45)])]
belly=mat('Ventre',(.35,.64,.67));black=mat('Olhos',(.002,.008,.014))
white=mat('Marfim',(.83,.93,.90),.4);cyan=mat('Ciano',(.08,.8,.78),.8)
red=mat('Coral',(.96,.12,.18),.8)
sand=mat('Fundo marinho',(.025,.12,.16));rim=mat('Borda',(.015,.07,.10))

def cube(name, loc, scale, material, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(material)
    if parent:o.parent=parent
    return o

def voxel_mesh(name, cells, step, materials, parent=None):
    verts=[];faces=[];indices=[]
    corners=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
    quads=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    for x,y,z,mi in cells:
        n=len(verts)
        verts.extend([(x+a*step*.49,y+b*step*.49,z+c*step*.49) for a,b,c in corners])
        faces.extend([tuple(n+i for i in q) for q in quads]);indices.extend([mi]*6)
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);sc.collection.objects.link(o)
    for m in materials:mesh.materials.append(m)
    for p,mi in zip(mesh.polygons,indices):p.material_index=mi
    o.parent=parent
    return o

rig=bpy.data.objects.new('Baleia / movimento editável',None);sc.collection.objects.link(rig)
cells=[];s=.24
for ix in range(-14,13):
    x=ix*s
    radius=max(.0,1-(x/3.5)**2)**.5
    for iy in range(-5,6):
        for iz in range(-4,5):
            y,z=iy*s,iz*s
            if radius and (y/(1.17*radius))**2+(z/(.94*radius))**2<=1:
                cells.append((x,y,z,4 if z<-.38 else random.randrange(4)))
voxel_mesh('Baleia / corpo em voxels',cells,s,blues+[belly],rig)
# Cauda bifurcada e nadadeiras em degraus, em vez de malha lisa.
tail=bpy.data.objects.new('Cauda / pivô',None);sc.collection.objects.link(tail);tail.parent=rig;tail.location=(-3,0,0)
cells=[]
for ix in range(-5,2):
    for iy in range(-7,8):
        x,y=ix*s,iy*s
        if abs(y)<.38+(max(0,-x)*1.25) and not (x<-.7 and abs(y)<.4):
            cells.append((x,y,.15*abs(y),random.randrange(4)))
voxel_mesh('Baleia / cauda',cells,s,blues,tail)
for side in (-1,1):
    cells=[]
    for i in range(8):
        for j in range(3):cells.append((.45-i*.12+j*s,side*(.8+i*.19),-.35-i*.065,1))
    voxel_mesh('Nadadeira '+str(side),cells,s,blues,rig)
    cube('Olho '+str(side),(2.15,side*.78,.24),(.23,.12,.23),black,rig)
    cube('Brilho do olho '+str(side),(2.21,side*.85,.30),(.065,.025,.065),white,rig)
for i in range(9):
    cube('Linha da boca',(1.1+i*.2,-.94+i*.035,-.23),(.18,.045,.045),blues[0],rig)

# Ilha submersa e relevo voxel.
cube('Base do diorama',(0,0,-2.0),(7.7,5.2,.6),rim)
cube('Areia escura',(0,0,-1.65),(7.7,5.2,.13),sand)
for i in range(85):
    x,y=random.uniform(-3.7,3.7),random.uniform(-2.45,2.45)
    if abs(y)<1.25:continue
    h=random.uniform(.15,.8)
    cube('Relevo do oceano',(x,y,-1.57+h/2),(.22,.22,h),random.choice(blues))
for i in range(45):
    x,y,z=random.uniform(-4.5,4.5),random.uniform(0,4),random.uniform(-1,5)
    o=cube('Partícula suspensa',(x,y,z),(.035,)*3,cyan)
    o.keyframe_insert(data_path='location',frame=1);o.location.z+=.8;o.keyframe_insert(data_path='location',frame=144)

stage=bpy.data.objects.new('Diorama / margem de segurança',None);sc.collection.objects.link(stage)
for obj in list(sc.objects):
    if obj != stage and obj.parent is None:obj.parent=stage
stage.scale=(.80,.80,.80)
bpy.ops.object.camera_add(location=(8,-16,9))
cam=bpy.context.object;cam.name='Câmera vertical';cam.rotation_euler=(Vector((0,0,.5))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=16.5;sc.camera=cam
font=bpy.data.fonts.load('C:/Windows/Fonts/bahnschrift.ttf')
def text(name, body, x,y,size,material):
    curve=bpy.data.curves.new(name,'FONT');curve.body=body;curve.font=font;curve.align_x='CENTER';curve.size=size;curve.extrude=0
    o=bpy.data.objects.new(name,curve);sc.collection.objects.link(o);o.parent=cam;o.location=(x,y,-12);o.data.materials.append(material)
    return o
text('Selo','ESTUDO 01  /  VIDA EM BLOCOS',0,5.45,.20,cyan)
title=text('Título','O RITMO',0,4.35,.79,white)
text('Título linha 2','DO OCEANO',0,3.48,.72,white)
text('Identificação','BALEIA-AZUL',0,-4.3,.39,white)
text('Conceito','Um gigante. Outro tempo.',0,-4.9,.25,cyan)
text('Rodapé','AMOSTRA VISUAL  /  VOXEL 3D',0,-5.6,.16,white)
# Coração pixelado na área inferior. Pulso apenas ilustrativo, sem BPM alegado.
heart=bpy.data.objects.new('Coração / pulso ilustrativo',None);sc.collection.objects.link(heart);heart.parent=cam;heart.location=(0,-2.5,-12)
pattern=['0110110','1111111','1111111','0111110','0011100','0001000']
for row,line in enumerate(pattern):
    for col,v in enumerate(line):
        if v=='1':cube('Voxel coração',((col-3)*.12,(2.5-row)*.12,0),(.115,.115,.15),red,heart)

for f in range(1,145):
    t=(f-1)/24
    enter=min(1,t/1.2);ease=1-(1-enter)**3
    exit=max(0,min(1,(t-5.2)/.8));exit=exit*exit*(3-2*exit)
    rig.location=( -6*(1-ease)+7*exit,0,.55+.12*math.sin(t*1.7))
    rig.rotation_euler=(.035*math.sin(t*2),.035*math.sin(t*2.4),-.12+.07*math.sin(t*.75))
    rig.keyframe_insert(data_path='location',frame=f);rig.keyframe_insert(data_path='rotation_euler',frame=f)
    tail.rotation_euler.x=.22*math.sin(t*3);tail.keyframe_insert(data_path='rotation_euler',frame=f)
    pulse=1+.17*max(0,math.sin(t*math.pi*2))**8
    heart.scale=(pulse,)*3;heart.keyframe_insert(data_path='scale',frame=f)

def light(name,loc,power,color,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.color=color;o.data.shape='DISK';o.data.size=size
    o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
light('Luz principal',(1,-6,8),1500,(.55,.85,1),7)
light('Recorte ciano',(-4,4,5),1900,(.12,.8,1),5)
light('Recorte quente',(5,2,3),1100,(1,.55,.36),4)
sc.frame_set(72)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'cena.blend'))
sc.render.filepath=str(out/'quadro-072.png');bpy.ops.render.render(write_still=True)
sc.render.filepath=str(out/'frames')+'/'
bpy.ops.render.render(animation=True)
