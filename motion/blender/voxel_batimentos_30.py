"""Vida em blocos: cena autoral de 30s; animais, dados e animação editáveis."""
import bpy, math, random, sys, json
from pathlib import Path
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve();out.mkdir(parents=True,exist_ok=True)
if '--render' in args:
    bpy.ops.wm.open_mainfile(filepath=str(out/'cena.blend'))
    bpy.ops.render.render(animation=True)
    raise SystemExit(0)
if (out/'cena.blend').exists():raise RuntimeError('Versão existente preservada')
random.seed(26023)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=24
sc.render.resolution_x=1080;sc.render.resolution_y=1920;sc.render.resolution_percentage=100
sc.render.fps=30;sc.frame_start=1;sc.frame_end=900
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX'
sc.world=bpy.data.worlds.new('Mundo');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.018,.032,.06,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.45

def mat(name,c,glow=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.7
    p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=glow
    return m
white=mat('Marfim',(.84,.94,.95),1.8);muted=mat('Cinza legível',(.37,.57,.64),.9)
coral=mat('Coração coral',(1,.09,.16),1.2);dark=mat('Olhos',(.003,.008,.017))
accents=[mat(n,c,.7) for n,c in [('Ciano',(.07,.8,.85)),('Ouro',(1,.63,.18)),('Lavanda',(.57,.39,1)),('Verde',(.24,.9,.54)),('Rosa',(1,.35,.63))]]
palettes=[]
for name,base in [('Oceano',(.045,.25,.36)),('Elefante',(.35,.40,.48)),('Gato',(.8,.28,.07)),('Coelho',(.72,.8,.82)),('Camundongo',(.40,.36,.46))]:
    palettes.append([mat(name+str(i),tuple(min(1,c*(.83+i*.12)) for c in base)) for i in range(4)])
pink=mat('Rosa interior',(.84,.31,.39));belly=mat('Ventre',(.42,.7,.72))
ground=[mat('Chão '+str(i),c) for i,c in enumerate([(.025,.12,.17),(.27,.17,.07),(.11,.075,.19),(.05,.19,.10),(.18,.065,.11)])]
edge=[mat('Borda '+str(i),tuple(c*.45 for c in m.diffuse_color[:3])) for i,m in enumerate(ground)]

def empty(name,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None);sc.collection.objects.link(o);o.parent=parent;o.location=loc;return o
def box(name,loc,size,m,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=size;o.data.materials.append(m);o.parent=parent;return o
def vox(name,cells,step,mats,parent):
    vs=[];fs=[];mi=[];corners=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
    quads=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    for x,y,z,k in cells:
        n=len(vs);vs.extend([(x+a*step*.49,y+b*step*.49,z+c*step*.49) for a,b,c in corners]);fs.extend([tuple(n+j for j in q) for q in quads]);mi.extend([k]*6)
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new(name,mesh);sc.collection.objects.link(o);o.parent=parent
    for m in mats:mesh.materials.append(m)
    for p,k in zip(mesh.polygons,mi):p.material_index=k
    return o
def ellipsoid(name,loc,radii,mats,parent,step=.23):
    cells=[]
    for ix in range(-math.ceil(radii[0]/step),math.ceil(radii[0]/step)+1):
        for iy in range(-math.ceil(radii[1]/step),math.ceil(radii[1]/step)+1):
            for iz in range(-math.ceil(radii[2]/step),math.ceil(radii[2]/step)+1):
                if sum((a*step/b)**2 for a,b in zip((ix,iy,iz),radii))<=1:
                    cells.append((loc[0]+ix*step,loc[1]+iy*step,loc[2]+iz*step,random.randrange(len(mats))))
    return vox(name,cells,step,mats,parent)
def eyes(x,y,z,parent):
    for side in (-1,1):
        box('Olho',(x,side*y,z),(.18,.10,.20),dark,parent)
        box('Brilho',(x+.035,side*(y+.056),z+.045),(.05,.025,.06),white,parent)

stages=[];animals=[];joints=[]
for i in range(5):
    stage=empty('Mundo '+str(i));stages.append(stage)
    rig=empty('Animal / '+str(i),stage);animals.append(rig)
    box('Diorama',(0,0,-1.7),(6.8,4.6,.55),edge[i],stage)
    box('Superfície',(0,0,-1.39),(6.8,4.6,.12),ground[i],stage)
    for k in range(45):
        x,y=random.uniform(-3.2,3.2),random.uniform(-2.1,2.1)
        if abs(y)<1.4:continue
        h=random.uniform(.12,.65)
        box('Ambiente em blocos',(x,y,-1.32+h/2),(.18,.18,h),ground[i] if k%3 else accents[i],stage)

# Baleia: mantém a linguagem da amostra aprovada.
r=animals[0];p=palettes[0]
ellipsoid('Baleia / corpo',(0,0,.4),(2.65,.89,.78),p,r,.23)
ellipsoid('Ventre',(.25,0,.05),(2.2,.76,.38),[belly],r,.23)
tail=empty('Cauda baleia',r,(-2.5,0,.4));joints.append((tail,'whale'))
cells=[]
for ix in range(-5,2):
    for iy in range(-6,7):
        x,y=ix*.22,iy*.22
        if abs(y)<.3+max(0,-x)*1.3 and not (x<-.6 and abs(y)<.3):cells.append((x,y,.13*abs(y),random.randrange(4)))
vox('Cauda voxel',cells,.22,p,tail)
for side in (-1,1):
    cells=[(.5-j*.13+k*.21,side*(.68+j*.16),.1-j*.065,1) for j in range(7) for k in range(3)]
    vox('Nadadeira',cells,.21,p,r)
eyes(1.95,.69,.64,r)

# Elefante: quatro patas, orelhas grandes, presas e tromba segmentada.
r=animals[1];p=palettes[1]
ellipsoid('Elefante / corpo',(-.4,0,.5),(1.65,.88,1.05),p,r)
ellipsoid('Cabeça',(1.1,0,1.0),(.84,.74,.94),p,r)
for x in (-1.25,.65):
    for y in (-.58,.58):box('Pata',(x,y,-.65),(.58,.59,1.45),p[1],r)
for side in (-1,1):
    ellipsoid('Orelha',(.6,side*.9,1.0),(.65,.25,1.02),p,r)
    box('Presa',(1.85,side*.48,.28),(.75,.14,.14),white,r)
trunk=empty('Tromba / pivô',r,(1.75,0,1.05));joints.append((trunk,'trunk'))
for k in range(8):box('Tromba',(k*.045,0,-k*.24),(.34,.38,.28),p[k%4],trunk)
for k in range(3):box('Ponta da tromba',(.16+k*.17,0,-1.65+k*.12),(.25,.33,.25),p[2],trunk)
eyes(1.58,.63,1.24,r)

# Gato sentado: orelhas triangulares em degraus, focinho e cauda curva.
r=animals[2];p=palettes[2]
ellipsoid('Corpo gato',(-.25,0,-.05),(.95,.68,1.18),p,r)
ellipsoid('Cabeça gato',(.65,0,1.0),(.89,.71,.72),p,r)
for side in (-1,1):
    for k in range(4):box('Orelha gato',(.7,side*(.48),1.5+k*.18),(.52-k*.1,.40-k*.07,.20),p[2],r)
    box('Pata gato',(.58,side*.47,-1.1),(.62,.44,.4),p[1],r)
    box('Focinho gato',(1.38,side*.2,.80),(.18,.35,.22),white,r)
    for z in (.77,.90):box('Bigode',(1.45,side*.57,z),(.035,.65,.025),dark,r)
eyes(1.18,.52,1.18,r)
box('Nariz gato',(1.49,0,.93),(.13,.22,.12),pink,r)
cat_tail=empty('Cauda gato',r,(-.9,0,-.65));joints.append((cat_tail,'cat'))
for k in range(15):
    a=k*.19;box('Cauda curva',(-.75*math.sin(a),-.9*(1-math.cos(a)),k*.10),(.24,.24,.25),p[k%4],cat_tail)

# Coelho: focinho curto, orelhas altas, patas traseiras e cauda redonda.
r=animals[3];p=palettes[3]
ellipsoid('Corpo coelho',(-.45,0,-.15),(1.15,.73,.95),p,r)
ellipsoid('Cabeça coelho',(.63,0,.82),(.78,.64,.72),p,r)
for side in (-1,1):
    ear=empty('Orelha coelho',r,(.52,side*.38,1.28));joints.append((ear,'ear'))
    ellipsoid('Orelha exterior',(0,0,.75),(.25,.24,1.0),p,ear,.18)
    box('Interior orelha',(.21,0,.75),(.06,.22,1.3),pink,ear)
    ellipsoid('Pata traseira',(-.65,side*.61,-.89),(.66,.4,.38),p,r)
    box('Pata dianteira',(.7,side*.37,-.93),(.56,.32,.51),p[2],r)
ellipsoid('Rabinho',(-1.5,0,-.12),(.35,.34,.34),[white],r,.18)
eyes(1.13,.48,1.02,r);box('Nariz coelho',(1.39,0,.65),(.14,.23,.16),pink,r)

# Camundongo: focinho afilado, orelhas grandes e cauda longa em blocos.
r=animals[4];p=palettes[4]
ellipsoid('Corpo camundongo',(-.45,0,-.3),(1.25,.63,.7),p,r,.18)
ellipsoid('Cabeça camundongo',(.85,0,.02),(.9,.53,.56),p,r,.18)
ellipsoid('Focinho camundongo',(1.45,0,-.16),(.6,.35,.30),p,r,.18)
for side in (-1,1):
    ellipsoid('Orelha camundongo',(.52,side*.52,.66),(.48,.21,.53),p,r,.18)
    ellipsoid('Interior rosa',(.60,side*.66,.69),(.30,.08,.36),[pink],r,.15)
    for x in (-1.05,.75):box('Pé camundongo',(x,side*.45,-.98),(.48,.25,.19),pink,r)
    for z in (-.16,-.02):box('Bigode camundongo',(1.65,side*.59,z),(.025,.70,.022),white,r)
eyes(1.24,.42,.2,r);box('Nariz camundongo',(1.99,0,-.13),(.18,.2,.18),pink,r)
mouse_tail=empty('Cauda camundongo',r,(-1.4,0,-.6));joints.append((mouse_tail,'mouse'))
for k in range(22):box('Cauda fina',(-k*.12,.55*math.sin(k*.17),-.15+.035*k),(.17,.14,.14),pink,mouse_tail)

# Câmera e desenho de informação: independente dos modelos, sem corte de texto.
bpy.ops.object.camera_add(location=(7.5,-16,8.5));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,.4))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=16.5;sc.camera=cam
font=bpy.data.fonts.load('C:/Windows/Fonts/bahnschrift.ttf')
def text(name,body,x,y,size,m,parent=None):
    d=bpy.data.curves.new(name,'FONT');d.body=body;d.font=font;d.align_x='CENTER';d.size=size
    o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.parent=parent or cam;o.location=(x,y,-10 if parent is None else 0);d.materials.append(m);return o
text('Série','VIDA EM BLOCOS   /   01',0,6.85,.19,accents[0])
text('Título','CADA CORAÇÃO',0,5.98,.62,white)
text('Título 2','TEM SEU RITMO',0,5.28,.55,white)
text('Rodapé','BPM = BATIMENTOS POR MINUTO',0,-6.5,.17,white)
text('Crédito','FONTES: PNAS / GOLDBOGEN 2019 · MERCK VET. MANUAL',0,-6.88,.115,muted)

pattern=['0110110','1111111','1111111','0111110','0011100','0001000']
def heart(name,x,y,step,parent):
    cells=[((col-3)*step,(2.5-row)*step,0,0) for row,line in enumerate(pattern) for col,v in enumerate(line) if v=='1']
    h=empty(name,parent,(x,y,0));vox(name+' voxels',cells,step,[coral],h);return h
rates=[2,30,130,250,600]
names=['BALEIA-AZUL','ELEFANTE','GATO','COELHO','CAMUNDONGO']
short=['BALEIA','ELEFANTE','GATO','COELHO','CAMUND.']
details=['MÍNIMO REGISTRADO EM MERGULHO','EM REPOUSO: 25–35 BPM','EM REPOUSO: 120–140 BPM','EM REPOUSO: 180–350 BPM','EM REPOUSO: 450–750 BPM']
big_hearts=[];panels=[];top_hearts=[]
for i in range(5):
    top=empty('Indicador superior '+str(i),cam,(-3.15+i*1.57,4.15,-10))
    top_hearts.append(heart('Pulso superior',0,.15,.07,top))
    text('Espécie',short[i],0,-.35,.14,muted,top)
    text('Valor',str(rates[i]),0,-.70,.23,white,top)
    panel=empty('Painel '+names[i],cam,(0,0,-10));panels.append(panel)
    text('Nome',names[i],0,-2.85,.42,accents[i],panel)
    text('BPM',str(rates[i]),.30,-3.85,.94,white,panel)
    text('Unidade','BPM',1.68,-3.80,.23,accents[i],panel)
    big_hearts.append(heart('Coração principal '+str(i),-1.57,-3.53,.105,panel))
    text('Contexto',details[i],0,-4.48,.205,white,panel)
    if i==0:
        text('Nota baleia','Em mergulho: geralmente 4–8 BPM.',0,-4.95,.18,muted,panel)
    else:text('Nota repouso','Valor aproximado dentro da faixa de referência.',0,-4.95,.16,muted,panel)
end=empty('Encerramento',cam,(0,0,-10))
text('Fecho','MESMO MUNDO.',0,-2.9,.55,white,end)
text('Fecho 2','OUTROS RITMOS.',0,-3.55,.55,white,end)
text('Pergunta','QUAL ANIMAL VOCÊ QUER VER?',0,-4.45,.245,accents[4],end)
text('Nota geral','Frequência varia com atividade e condição.',0,-5.02,.17,muted,end)

def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def key(o,path,f):o.keyframe_insert(data_path=path,frame=f)
def pulse(t,bpm):
    phase=(t-.40)%(60/bpm)
    return 1+.19*math.exp(-phase/(.050 if bpm>200 else .10))

# Amostragem por frame torna movimentos e corações determinísticos.
for f in range(1,901):
    t=(f-1)/30
    finale=smooth((t-27)/.65)
    for i in range(5):
        local=t-i*5.4
        en=smooth(local/.72);ex=smooth((local-5.05)/.65)
        normal=Vector((-10*(1-en)+10*ex,0,.5))
        # Os cinco mundos voltam como miniaturas na comparação final.
        finalpos=Vector(((-2+i)*1.55,0,.25))
        stages[i].location=normal.lerp(finalpos,finale)
        stages[i].scale=(.82*(1-finale)+.23*finale,)*3
        key(stages[i],'location',f);key(stages[i],'scale',f)
        animals[i].location.z=(.10*math.sin(t*1.8) if i==0 else .035*math.sin(t*2.2+i))
        animals[i].rotation_euler.z=-.08+.08*math.sin(t*.7+i)
        key(animals[i],'location',f);key(animals[i],'rotation_euler',f)
        visibility=en*(1-ex)*(1-finale)
        panels[i].scale=(visibility,)*3;key(panels[i],'scale',f)
        pp=pulse(t,rates[i])
        big_hearts[i].scale=(pp,)*3;key(big_hearts[i],'scale',f)
        top_hearts[i].scale=((pulse(t,rates[i]) if t>=i*5.4 else .75),)*3;key(top_hearts[i],'scale',f)
    end.scale=(finale,)*3;key(end,'scale',f)
    for obj,kind in joints:
        if kind=='whale':obj.rotation_euler.x=.24*math.sin(t*3)
        elif kind=='trunk':obj.rotation_euler.y=.12*math.sin(t*1.8)
        elif kind=='cat':obj.rotation_euler.z=.20*math.sin(t*2.1)
        elif kind=='ear':obj.rotation_euler.x=.07*math.sin(t*2.8)
        else:obj.rotation_euler.z=.15*math.sin(t*3.2)
        key(obj,'rotation_euler',f)
for obj in sc.objects:
    if obj.animation_data and obj.animation_data.action:
        action=obj.animation_data.action
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'

def light(name,loc,power,color,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.color=color;o.data.shape='DISK';o.data.size=size
    o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
light('Principal',(1,-5,8),1450,(.68,.85,1),7)
light('Ciano',(-5,3,5),1800,(.16,.80,1),5)
light('Quente',(5,4,4),1600,(1,.65,.42),5)

(out/'frames').mkdir(exist_ok=True)
sc.render.filepath=str(out/'frames')+'/'
sc.frame_set(90);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'cena.blend'))
for frame in (45,90,240,405,570,735,855):
    sc.frame_set(frame);sc.render.filepath=str(out/f'preview-{frame:04d}.png');bpy.ops.render.render(write_still=True)
(out/'plano.json').write_text(json.dumps({'duration':30,'fps':30,'width':1080,'height':1920,'voice':False,'music':'original procedural, 120 BPM','animals':[{'name':n,'bpm':b,'start':i*5.4,'range':d} for i,(n,b,d) in enumerate(zip(names,rates,details))]},ensure_ascii=False,indent=2),encoding='utf-8')
