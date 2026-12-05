# CIDADE DE BLOQUINHOS · mundo de brinquedo low-poly (Blender 4.2+ / 5.x)
# Uso dentro do Blender:
#   exec(open(r".../scripts/cidade_bloquinhos/mundo.py", encoding="utf-8").read())
# Tudo aqui é original: primitivas por código, cores chapadas, sombra de sol e texto em placas.
import bpy, math, random
from mathutils import Vector

# ---------------------------------------------------------------- paleta
def hexa(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)  # sRGB -> linear

PAL = {k: hexa(v) for k, v in {
    "ceu": "#D6ECF5", "nuvem": "#C9D0D8", "grama": "#62C64E", "grama_esc": "#3E9C3A",
    "folha": "#3FB34F", "folha_esc": "#2E8F3E", "tronco": "#7A4A2A",
    "azul": "#1F4FB0", "azul_esc": "#173B86", "azul_claro": "#8EC9F0", "vidro": "#A9D8F2",
    "vermelho": "#D0262E", "vinho": "#9E1F2E", "amarelo": "#F4C430", "laranja": "#EE8A3C",
    "verde_agua": "#86E3CC", "menta": "#9FEBD3", "creme": "#F3E9B5", "bege": "#E9D8A6",
    "madeira": "#E3A24C", "madeira_esc": "#B8732E", "tijolo": "#E47F4E", "rejunte": "#C9643A",
    "piso": "#F0B860", "asfalto": "#3B3F46", "faixa": "#F4F1E6", "cinza": "#9BA4AE",
    "cinza_esc": "#4B525B", "branco": "#F5F5F2", "preto": "#151515", "petroleo": "#1F4A52",
    "dinheiro": "#3E9A4C", "dinheiro_claro": "#8FD49A", "pele": "#E7A97E", "pele_esc": "#A8714E",
    "jeans": "#3456A8", "terno": "#1E2A4A", "cabelo": "#5A3420", "cabelo_esc": "#22160F", "loiro": "#F1D36A",
}.items()}

FONTE_PLACA = None
for _p in (r"C:/Windows/Fonts/impact.ttf", r"C:/Windows/Fonts/ariblk.ttf", r"C:/Windows/Fonts/arialbd.ttf"):
    try:
        import os
        if os.path.exists(_p): FONTE_PLACA = _p; break
    except Exception: pass

# ---------------------------------------------------------------- render e luz
def preparar_render(fps=30, w=1080, h=1920, amostras=32, inicio=1, fim=120, formato="PNG"):
    s = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try: s.render.engine = eng; break
        except TypeError: pass
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.fps = fps; s.frame_start, s.frame_end = inicio, fim
    try: s.eevee.taa_render_samples = amostras
    except Exception: pass
    for prop, val in (("use_gtao", True), ("gtao_distance", 1.2), ("use_shadows", True), ("shadow_ray_count", 2),
                      ("use_raytracing", False)):
        try: setattr(s.eevee, prop, val)
        except Exception: pass
    # cor "Standard": as cores de brinquedo ficam saturadas como na referência (AgX/Filmic lavam tudo)
    try: s.view_settings.view_transform = "Standard"
    except TypeError: pass
    try: s.view_settings.look = "None"
    except TypeError: pass
    s.view_settings.exposure = 0.0; s.view_settings.gamma = 1.0
    s.render.use_motion_blur = True
    try: s.render.motion_blur_shutter = 0.5
    except Exception: pass
    s.render.image_settings.file_format = formato
    if formato == "JPEG": s.render.image_settings.quality = 94
    w0 = s.world or bpy.data.worlds.new("Mundo"); s.world = w0; w0.use_nodes = True
    bg = next(n for n in w0.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*PAL["ceu"], 1); bg.inputs[1].default_value = 0.9
    return s

def luz_sol(rot=(52, 0, 38), forca=3.2, maciez=3.0):
    """Sol único: sombra nítida e curta, como diorama de jogo mobile."""
    ld = bpy.data.lights.get("Sol") or bpy.data.lights.new("Sol", "SUN")
    ld.energy = forca; ld.angle = math.radians(maciez); ld.color = (1.0, 0.97, 0.92)
    o = bpy.data.objects.get("Sol") or bpy.data.objects.new("Sol", ld)
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = [math.radians(a) for a in rot]; return o

def luz_teto(loc, tam=(2.0, 0.3), forca=250):
    """Interiores (lavanderia, delegacia): luminária retangular no teto."""
    ld = bpy.data.lights.new("Teto", "AREA"); ld.shape = "RECTANGLE"; ld.size, ld.size_y = tam; ld.energy = forca
    o = bpy.data.objects.new("Teto", ld); bpy.context.scene.collection.objects.link(o); o.location = loc; return o

# ---------------------------------------------------------------- materiais e primitivas
def mat(nome, cor, rough=0.75, emis=0.0, metal=0.0):
    if isinstance(cor, str): cor = PAL[cor] if cor in PAL else hexa(cor)
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs: b.inputs[k].default_value = 0.25; break
    if emis:
        b.inputs["Emission Color"].default_value = (*cor, 1); b.inputs["Emission Strength"].default_value = emis
    m.diffuse_color = (*cor, 1)
    return m

def M(cor):  # material da paleta pelo nome
    return mat(f"P_{cor}", cor)

def _col(): return bpy.context.scene.collection

def vazio(nome, loc=(0, 0, 0), pai=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(nome, None); _col().objects.link(e); e.empty_display_size = 0.1
    if pai: e.parent = pai
    e.location = loc; e.rotation_euler = rot; return e

def caixa(nome, loc, dim, m, bevel=0.025, pai=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = nome; o.scale = dim
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 1; bv.limit_method = "ANGLE"
    o.data.materials.append(m if not isinstance(m, str) else M(m))
    if pai: o.parent = pai
    o.location = loc; o.rotation_euler = rot; return o

def cil(nome, loc, r, h, m, verts=12, rot=(0, 0, 0), pai=None, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = nome; o.data.materials.append(m if not isinstance(m, str) else M(m))
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 1; bv.limit_method = "ANGLE"
    if pai: o.parent = pai
    o.location = loc; o.rotation_euler = rot; return o

def bola_lowpoly(nome, loc, r, m, sub=1, escala=(1, 1, 1), pai=None, seed=0, ruido=0.12):
    """Icosfera facetada (sombreamento chapado) com leve deformação: copa de árvore, nuvem, pedra."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = nome
    rnd = random.Random(seed)
    for v in o.data.vertices:
        v.co *= 1 + rnd.uniform(-ruido, ruido)
    o.scale = escala; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m if not isinstance(m, str) else M(m))
    for p in o.data.polygons: p.use_smooth = False
    if pai: o.parent = pai
    o.location = loc; return o

def texto(nome, corpo, loc, tam, m, pai=None, rot=(math.radians(90), 0, 0), extrude=0.004, alinhar="CENTER"):
    cu = bpy.data.curves.new(nome, "FONT"); cu.body = corpo; cu.size = tam; cu.extrude = extrude
    cu.align_x = alinhar; cu.align_y = "CENTER"
    if FONTE_PLACA:
        try: cu.font = bpy.data.fonts.load(FONTE_PLACA, check_existing=True)
        except Exception: pass
    o = bpy.data.objects.new(nome, cu); _col().objects.link(o)
    o.data.materials.append(m if not isinstance(m, str) else M(m))
    if pai: o.parent = pai
    o.location = loc; o.rotation_euler = rot; return o

# ---------------------------------------------------------------- peças de cenário
def placa(nome, corpo, loc, larg=1.6, alt=0.42, fundo="amarelo", letra="preto", rz=0.0, prof=0.08, haste=0.0, borda=None):
    """Placa-rótulo (BANCO, CNPJ, FISCAL…): o recurso mais importante do estilo. Texto em caixa alta, curto."""
    r = vazio(nome, loc, rot=(0, 0, math.radians(rz)))
    if haste:
        cil(f"{nome}_haste", (0, 0, -haste / 2 - alt / 2), 0.035, haste, "cinza_esc", 8, pai=r)
    caixa(f"{nome}_fundo", (0, 0, 0), (larg, prof, alt), fundo, 0.02, r)
    if borda: caixa(f"{nome}_borda", (0, 0.002, 0), (larg + 0.06, prof * 0.8, alt + 0.06), borda, 0.02, r)
    tam = min(alt * 0.62, larg / max(3.2, len(corpo) * 0.62))
    texto(f"{nome}_txt", corpo.upper(), (0, -prof / 2 - 0.006, 0), tam, letra, r)
    return r

def arvore(nome, loc, escala=1.0, seed=1, cor="folha"):
    r = vazio(nome, loc); r.scale = (escala,) * 3
    cil(f"{nome}_tronco", (0, 0, 0.55), 0.09, 1.1, "tronco", 6, pai=r)
    rnd = random.Random(seed)
    for i in range(3):
        bola_lowpoly(f"{nome}_copa{i}", (rnd.uniform(-0.35, 0.35), rnd.uniform(-0.2, 0.2), 1.45 + rnd.uniform(-0.1, 0.35)),
                     0.55 + rnd.uniform(0, 0.25), cor if i else "folha_esc", 1, pai=r, seed=seed * 10 + i)
    return r

def nuvem(nome, loc, escala=1.0, seed=3):
    r = vazio(nome, loc); r.scale = (escala,) * 3; rnd = random.Random(seed)
    for i in range(4):
        bola_lowpoly(f"{nome}_{i}", (i * 0.55 - 0.8, rnd.uniform(-0.1, 0.1), rnd.uniform(-0.05, 0.15)),
                     0.45 + rnd.uniform(0, 0.25), "nuvem", 1, escala=(1, 0.8, 0.55), pai=r, seed=seed * 7 + i, ruido=0.2)
    return r

def predio(nome, loc, w=4, d=3, h=8, cor="verde_agua", janela="vidro", andares=None, varanda=True, rz=0.0):
    r = vazio(nome, loc, rot=(0, 0, math.radians(rz)))
    caixa(f"{nome}_corpo", (0, 0, h / 2), (w, d, h), cor, 0.03, r)
    caixa(f"{nome}_topo", (0, 0, h + 0.06), (w + 0.12, d + 0.12, 0.12), "branco", 0.02, r)
    andares = andares or max(2, int(h / 2.2))
    cols = max(1, int(w / 1.6))
    for a in range(andares):
        z = 1.3 + a * (h - 1.6) / andares
        for c in range(cols):
            x = (c - (cols - 1) / 2) * (w / cols)
            caixa(f"{nome}_jan{a}_{c}", (x, -d / 2 - 0.02, z), (w / cols * 0.55, 0.05, 0.9), janela, 0.01, r)
            caixa(f"{nome}_mold{a}_{c}", (x, -d / 2 - 0.01, z), (w / cols * 0.62, 0.04, 1.0), "branco", 0.01, r)
            if varanda and a % 2 == 0:
                caixa(f"{nome}_var{a}_{c}", (x, -d / 2 - 0.18, z - 0.5), (w / cols * 0.7, 0.36, 0.08), "branco", 0.01, r)
    return r

def chao(nome, tam=(40, 40), cor="grama", z=0.0):
    return caixa(nome, (0, 0, z - 0.05), (tam[0], tam[1], 0.1), cor, 0)

def piso_padrao(nome, loc, tam, cor_a="tijolo", cor_b="rejunte", tipo="tijolo", escala=6.0):
    """Piso com desenho procedural: 'tijolo' (pátio), 'tabua' (madeira de escritório) ou 'ladrilho'."""
    o = caixa(nome, (loc[0], loc[1], loc[2] - 0.02), (tam[0], tam[1], 0.04), M(cor_a), 0)
    m = bpy.data.materials.new(f"{nome}_mat"); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 0.8
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*PAL[cor_a], 1)
    br.inputs["Color2"].default_value = (*[c * 0.92 for c in PAL[cor_a]], 1)
    br.inputs["Mortar"].default_value = (*PAL[cor_b], 1)
    br.inputs["Scale"].default_value = escala
    if tipo == "tabua":
        br.inputs["Mortar Size"].default_value = 0.006; br.inputs["Brick Width"].default_value = 4.0; br.inputs["Row Height"].default_value = 0.35
    elif tipo == "ladrilho":
        br.offset = 0.0; br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = 0.01
    else:
        br.inputs["Mortar Size"].default_value = 0.012
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    o.data.materials[0] = m; return o

def parede(nome, loc, w, h, cor, rz=0.0, faixa=None, rodape=None):
    r = caixa(nome, (loc[0], loc[1], loc[2] + h / 2), (w, 0.2, h), cor, 0, rot=(0, 0, math.radians(rz)))
    if faixa: caixa(f"{nome}_faixa", (loc[0], loc[1] - 0.11, loc[2] + h * 0.42), (w, 0.04, 0.08), faixa, 0, rot=(0, 0, math.radians(rz)))
    if rodape: caixa(f"{nome}_rodape", (loc[0], loc[1] - 0.11, loc[2] + h * 0.18), (w, 0.04, h * 0.36), rodape, 0, rot=(0, 0, math.radians(rz)))
    return r

# ---------------------------------------------------------------- props recorrentes do estilo
def nota_dinheiro(nome, loc, pai=None, rot=(0, 0, 0)):
    r = vazio(nome, loc, pai, rot)
    caixa(f"{nome}_n", (0, 0, 0), (0.32, 0.15, 0.05), "dinheiro", 0.01, r)
    caixa(f"{nome}_cinta", (0, 0, 0), (0.06, 0.155, 0.055), "branco", 0.0, r)
    return r

def pilha_dinheiro(nome, loc, linhas=3, colunas=2, camadas=2, pai=None):
    r = vazio(nome, loc, pai)
    for z in range(camadas):
        for i in range(colunas):
            for j in range(linhas):
                nota_dinheiro(f"{nome}_{z}{i}{j}", (i * 0.34 - (colunas - 1) * 0.17, j * 0.17 - (linhas - 1) * 0.085, 0.025 + z * 0.052), r)
    return r

def mala(nome, loc, cor="cinza_esc", pai=None, rz=0.0):
    r = vazio(nome, loc, pai, (0, 0, math.radians(rz)))
    caixa(f"{nome}_corpo", (0, 0, 0.42), (0.55, 0.3, 0.75), cor, 0.05, r)
    caixa(f"{nome}_alca", (0, 0, 0.86), (0.2, 0.05, 0.06), "preto", 0.01, r)
    for x in (-0.18, 0.18): cil(f"{nome}_roda{x}", (x, 0, 0.04), 0.04, 0.05, "preto", 8, (0, math.radians(90), 0), r)
    return r

def cofre(nome, loc, rotulo="FUNDO", cor="petroleo", pai=None, rz=0.0):
    r = vazio(nome, loc, pai, (0, 0, math.radians(rz)))
    caixa(f"{nome}_corpo", (0, 0, 0.7), (1.2, 1.0, 1.4), cor, 0.06, r)
    v = vazio(f"{nome}_volante", (0, -0.52, 0.62), r, (math.radians(90), 0, 0))
    cil(f"{nome}_aro", (0, 0, 0), 0.2, 0.05, "cinza", 16, pai=v)
    cil(f"{nome}_cubo", (0, 0, 0.03), 0.06, 0.06, "branco", 12, pai=v)
    for a in range(6):
        caixa(f"{nome}_raio{a}", (0, 0, 0.03), (0.34, 0.03, 0.03), "cinza", 0, v, (0, 0, math.radians(a * 30)))
    placa(f"{nome}_placa", rotulo, (0, -0.52, 1.17), 0.75, 0.16, "branco", "preto").parent = r
    return r

def celular(nome, loc, pai=None, tela="branco"):
    r = vazio(nome, loc, pai)
    caixa(f"{nome}_corpo", (0, 0, 0), (0.42, 0.05, 0.82), "preto", 0.04, r)
    caixa(f"{nome}_tela", (0, -0.027, 0), (0.37, 0.01, 0.74), tela, 0.0, r)
    return r

# ---------------------------------------------------------------- câmera e transições
def camera(nome="Cam", loc=(0, -6, 1.6), alvo=(0, 0, 1.1), lente=35):
    cd = bpy.data.cameras.new(nome); cd.lens = lente; cd.clip_end = 400
    c = bpy.data.objects.new(nome, cd); _col().objects.link(c); c.location = loc
    t = vazio(f"{nome}_alvo", alvo)
    tr = c.constraints.new("TRACK_TO"); tr.target = t; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    bpy.context.scene.camera = c
    return c, t

def chave(o, prop, f, v, interp=None):
    setattr(o, prop, v); o.keyframe_insert(prop, frame=f)
    if interp and o.animation_data and o.animation_data.action:
        for fc in _fcurves(o.animation_data.action):
            if fc.data_path == prop:
                for k in fc.keyframe_points:
                    if int(round(k.co.x)) == f: k.interpolation = interp

def _fcurves(act):
    if hasattr(act, "fcurves"):
        try: return list(act.fcurves)
        except Exception: pass
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags: out.extend(bag.fcurves)
    return out

def empurra(cam, alvo, f0, f1, de, para, alvo_de=None, alvo_para=None):
    """Push-in/arrasto lento — a câmera nunca fica parada num plano do estilo."""
    chave(cam, "location", f0, de); chave(cam, "location", f1, para)
    if alvo_de: chave(alvo, "location", f0, alvo_de); chave(alvo, "location", f1, alvo_para)

def chicote(alvo, f, delta=(6, 0, 0), dur=5):
    """Whip-pan: o alvo da câmera corre 'delta' em 'dur' quadros (com motion blur ligado vira o borrão de troca de cena).
    Use no corte entre ideias; o plano seguinte começa já do outro lado com o mesmo borrão na entrada."""
    p = Vector(alvo.location)
    chave(alvo, "location", f, tuple(p)); chave(alvo, "location", f + dur, tuple(p + Vector(delta)))
