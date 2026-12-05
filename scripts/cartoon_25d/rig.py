# Template CARTOON 2,5D ARTICULADO — base 2,5D (placas Kie no EEVEE) + rig de bonecos em peças.
# Uso na cena: os.environ['CARTOON_PROJETO'] = pasta com kie_rec/ e pecas/; exec(open('.../rig.py', encoding='utf-8').read())
# Convenção de ângulo: graus positivos giram o membro para +x local (em perfil = para a frente do boneco).
import bpy, math, json, random, os
from mathutils import Vector
random.seed(7)
M = os.environ.get("CARTOON_PROJETO", "").replace("\\", "/") or globals().get("PROJETO", "."); KR = M + "/kie_rec"; PC = M + "/pecas"
TAM = json.load(open(KR + "/tamanhos.json")); PJ = json.load(open(PC + "/pecas.json")); META = PJ["pecas"]; J = PJ["juntas"]
PX = 0.002; FPS = 30
F = lambda t: round(t * FPS)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS
try: sc.view_settings.view_transform = "Standard"
except Exception: pass
try: sc.eevee.taa_render_samples = 48
except Exception: pass
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.06, 0.15, 1)
col = sc.collection
MATS = {}

def mat_img(caminho, escala_uv=None, alfa=True, brilho=1.0):
    """Emissão da imagem × cor do objeto (Object Info) — permite tingir cada placa por plano (luz da cena)."""
    chave = (caminho, escala_uv, brilho, alfa)
    if chave in MATS: return MATS[chave]
    m = bpy.data.materials.new(caminho.split("/")[-1]); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(caminho, check_existing=True); im.interpolation = "Cubic"
    if escala_uv:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (*escala_uv, 1)
        nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], im.inputs[0])
    oi = nt.nodes.new("ShaderNodeObjectInfo"); mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"
    nt.links.new(im.outputs["Color"], mul.inputs[0]); nt.links.new(oi.outputs["Color"], mul.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value = brilho; nt.links.new(mul.outputs[0], em.inputs[0])
    if alfa:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(im.outputs["Alpha"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
        try: m.surface_render_method = "DITHERED"
        except Exception: pass
    else: nt.links.new(em.outputs[0], out.inputs[0])
    MATS[chave] = m; return m

def placa(nome, caminho, x0, z0, x1, z1, pai=None, loc=(0, 0, 0), rz=0.0, escala_uv=None, alfa=True, brilho=1.0):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    o = bpy.data.objects.new(nome, me); col.objects.link(o)
    o.data.materials.append(mat_img(caminho, escala_uv, alfa, brilho))
    if pai: o.parent = pai
    o.location = loc; o.rotation_euler = (0, 0, rz)
    try: o.visible_shadow = False
    except Exception: pass
    return o
def img(n, larg, loc, rz=0.0, base=0.0, brilho=1.0, pai=None, nome=None, alfa=True):
    a, b = TAM[n]; h = larg * b / a
    return placa(nome or f"{n}_{loc[0]:.1f}_{loc[1]:.1f}", KR + f"/{n}.png", -larg / 2, base, larg / 2, base + h, pai=pai, loc=loc, rz=rz, brilho=brilho, alfa=alfa)
def sombra(larg, loc, pai=None):
    s = placa("sombra", KR + "/sombra.png", -larg / 2, -0.01, larg / 2, 0.0, pai=pai, loc=loc); s.rotation_euler = (math.radians(-90), 0, 0); return s
def vazio(nome, loc=(0, 0, 0), pai=None):
    e = bpy.data.objects.new(nome, None); col.objects.link(e)
    if pai: e.parent = pai
    e.location = loc; e.empty_display_size = 0.1; return e

def _fcs(o):
    ad = o.animation_data
    try: return list(ad.action.fcurves)
    except Exception: return [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
def key(o, prop, f, v, const=False):
    setattr(o, prop, v); o.keyframe_insert(prop, frame=f)
    if const:
        for fc in _fcs(o):
            if fc.data_path == prop:
                for k in fc.keyframe_points:
                    if abs(k.co.x - f) < 0.5: k.interpolation = "CONSTANT"
def mostra(o, f, vis):
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = not vis; ob.keyframe_insert("hide_render", frame=f)
def esconde_faixas(o, faixas_visiveis):
    mostra(o, 0, False)
    for a, b in faixas_visiveis: mostra(o, F(a), True); mostra(o, F(b), False)
def tinge(objs, f, cor):
    for o in objs:
        o.color = (*cor, 1); o.keyframe_insert("color", frame=f)
        for k in _fcs(o):
            if k.data_path == "color":
                for kp in k.keyframe_points: kp.interpolation = "CONSTANT"

# ---------------- bonecos ----------------
def p2w(x, y): return ((x - 450) * PX, (1250 - y) * PX)
def peca(img_nome, obj_nome, pai, pivo_px, dy=0.0, brilho=1.0):
    m = META[img_nome]; x0, y0, x1, y1 = m["bbox"]; px, py = pivo_px
    a = p2w(x0, y1); b = p2w(x1, y0); pv = p2w(px, py)
    return placa(obj_nome, PC + f"/{img_nome}.png", a[0] - pv[0], a[1] - pv[1], b[0] - pv[0], b[1] - pv[1], pai=pai, loc=(0, dy, 0), brilho=brilho)

ZQ = (1250 - J["quadril"]) * PX
LT = (J["joelho"] - J["quadril"]) * PX; LS = (J["tornozelo"] - J["joelho"]) * PX; LP = 0.104
LEG = LT + LS + LP
OMB = {"frente": 100, "perfil": 6, "costas": 100}; QAD = {"frente": 40, "perfil": 8, "costas": 40}

def boneco(n, loc, vistas, rx_tronco=110):
    R = vazio(n, loc); Q = vazio(n + "_Q", (0, 0, ZQ), R); T = vazio(n + "_T", (0, 0, 0), Q)
    P = {"n": n, "raiz": R, "Q": Q, "T": T, "vistas": vistas, "placas": [], "ev_vista": [], "ev_rosto": [], "ev_mao": {"E": [], "D": []}}
    P["sombra"] = sombra(1.3, (0, 0.02, 0.006), R)
    P["tronco"] = {v: peca(f"{n}_tronco_{v}", f"{n}_tronco_{v}", T, (450, J["quadril"])) for v in vistas}
    P["pesc"] = vazio(n + "_pesc", (0, -0.016, (J["quadril"] - 440) * PX), T)
    P["cabeca"] = {v: peca(f"{n}_cabeca_{v}", f"{n}_cabeca_{v}", P["pesc"], (450, 440)) for v in vistas}
    P["rostos"] = {}
    for v in ("frente", "perfil"):
        if v not in vistas: continue
        for k in META:
            if k.startswith(f"{n}_rosto_{v}_"): P["rostos"][(v, k.split("_")[-1] if not k.endswith("fala_triste") else "fala_triste")] = peca(k, k, P["pesc"], (450, 440), -0.004)
    dx = OMB["frente"] * PX
    for s, sx in (("E", -1), ("D", 1)):
        br = 0.86 if s == "E" else 1.0
        o = vazio(f"{n}_ombro{s}", (sx * dx, -0.010, (J["quadril"] - J["ombro"]) * PX), T); P["ombro" + s] = o
        P["placas"].append(peca(f"{n}_bsup", f"{n}_bsup{s}", o, (450, J["ombro"]), brilho=br))
        c = vazio(f"{n}_cotov{s}", (0, -0.001, -(J["cotovelo"] - J["ombro"]) * PX), o); P["cotov" + s] = c
        P["placas"].append(peca(f"{n}_bant", f"{n}_bant{s}", c, (450, J["cotovelo"]), brilho=br))
        p = vazio(f"{n}_pulso{s}", (0, -0.001, -(J["punho"] - J["cotovelo"]) * PX), c); P["pulso" + s] = p
        P["mao" + s] = peca(f"{n}_mao", f"{n}_mao{s}", p, (450, J["punho"]), brilho=br)
        P["punho" + s] = peca(f"{n}_punho", f"{n}_punho{s}", p, (450, J["punho"]), brilho=br)
        q = vazio(f"{n}_quad{s}", (sx * QAD["frente"] * PX, 0.008, 0), Q); P["quad" + s] = q
        P["placas"].append(peca(f"{n}_coxa", f"{n}_coxa{s}", q, (450, J["quadril"]), brilho=br))
        j = vazio(f"{n}_joelho{s}", (0, -0.001, -LT), q); P["joelho" + s] = j
        P["placas"].append(peca(f"{n}_canela", f"{n}_canela{s}", j, (450, J["joelho"]), brilho=br))
        t = vazio(f"{n}_tornoz{s}", (0, -0.001, -LS), j); P["tornoz" + s] = t
        P["pe" + s] = {"frente": peca(f"{n}_pe_frente", f"{n}_pe_frente{s}", t, (450, J["tornozelo"]), brilho=br),
                       "perfil": peca(f"{n}_pe_perfil", f"{n}_pe_perfil{s}", t, (450, J["tornozelo"]), brilho=br)}
    return P

def todas_placas(P):
    return [o for o in P["raiz"].children_recursive if o.type == "MESH"]

# ---- eventos de vista / rosto / mão (resolvidos no fim por aplicar()) ----
def vista(P, t, v, esquerda=False):
    P["ev_vista"].append((F(t), v, esquerda))
def rosto(P, t, e): P["ev_rosto"].append((F(t), e))
def mao(P, t, s, tipo): P["ev_mao"][s].append((F(t), tipo))
def fala(P, t0, t1, base="neutro", aberta="fala", passo=4):
    f = F(t0); k = 0
    while f < F(t1): P["ev_rosto"].append((f, aberta if k % 2 == 0 else base)); f += passo + (k % 3 == 0); k += 1
    P["ev_rosto"].append((F(t1), base))

PERFIL_DE = {"choro": "triste", "confuso": "neutro", "vazio": "neutro", "fala_triste": "fala"}
def aplicar(P, piscadas=True, fim=1900):
    vs = sorted(P["ev_vista"]); rs = sorted(P["ev_rosto"])
    def vista_em(f):
        v = vs[0]
        for e in vs:
            if e[0] <= f: v = e
        return v
    if piscadas:   # piscar a cada ~2,5–4 s (2 quadros fechado), sem atropelar outras trocas
        f = 40; extra = []
        while f < fim:
            atual = [e for e in rs if e[0] <= f]; cur = atual[-1][1] if atual else "neutro"
            if cur in ("neutro", "triste", "surpresa", "vazio", "confuso") and not any(abs(e[0] - f) < 6 for e in rs):
                extra += [(f, "piscar"), (f + 3, cur)]
            f += random.randint(75, 120)
        rs = sorted(rs + extra)
    marcos = sorted(set([e[0] for e in vs] + [e[0] for e in rs] + [0]))
    cur_r = "neutro"
    for f in marcos:
        for e in rs:
            if e[0] <= f: cur_r = e[1]
        _, v, esq = vista_em(f)
        vr = "frente" if v == "costas" else v
        er = cur_r if vr == "frente" else PERFIL_DE.get(cur_r, cur_r)
        for (vv, ee), o in P["rostos"].items(): mostra(o, f, v != "costas" and vv == vr and ee == er)
        for vv, o in P["tronco"].items(): mostra(o, f, vv == v)
        for vv, o in P["cabeca"].items(): mostra(o, f, vv == v)
        for s in "ED":
            for vv, o in P["pe" + s].items(): mostra(o, f, (vv == "perfil") == (v == "perfil"))
    for f, v, esq in vs:   # posição de ombros/quadris e profundidade por vista; espelho p/ esquerda
        sx_o = OMB[v] * PX; sx_q = QAD[v] * PX
        for s, sx in (("E", -1), ("D", 1)):
            dy_b = (0.012 if s == "E" else -0.010) if v == "perfil" else -0.010
            dy_l = (0.012 if s == "E" else 0.006) if v == "perfil" else 0.008
            key(P["ombro" + s], "location", f, (sx * sx_o, dy_b, (J["quadril"] - J["ombro"]) * PX), const=True)
            key(P["quad" + s], "location", f, (sx * sx_q, dy_l, 0), const=True)
        key(P["raiz"], "scale", f, (-1 if esq else 1, 1, 1), const=True)
    for s in "ED":
        evs = sorted(P["ev_mao"][s]) or [(0, "mao")]
        if evs[0][0] > 0: evs = [(0, "mao")] + evs
        for f, tipo in evs: mostra(P["mao" + s], f, tipo == "mao"); mostra(P["punho" + s], f, tipo == "punho")

# ---- poses ----
def rot(o, f, g): key(o, "rotation_euler", f, (0, math.radians(-g), 0))
JUNTAS = ("ombroE", "ombroD", "cotovE", "cotovD", "pulsoE", "pulsoD", "quadE", "quadD", "joelhoE", "joelhoD", "tornozE", "tornozD", "T", "pesc")
def pose(P, t, **ang):
    """ang: juntas em graus (ver JUNTAS); 'z' = altura do quadril (m); 'sx_coxa' = escala da coxa (sentado de frente)."""
    f = F(t) if isinstance(t, float) else t
    for k, g in ang.items():
        if k == "z": key(P["Q"], "location", f, (0, 0, g))
        elif k == "dx": key(P["Q"], "location", f, (g, 0, P["Q"].location.z))
        elif k == "coxa":   # escurço da coxa (sentado visto de frente): escala na coxa, contra-escala no joelho
            for s in "ED":
                key(P["quad" + s], "scale", f, (1, 1, g)); key(P["joelho" + s], "scale", f, (1, 1, 1 / g))
        else: rot(P[k], f, g)
REPOUSO = dict(ombroE=-5, ombroD=5, cotovE=-4, cotovD=4, pulsoE=0, pulsoD=0, quadE=0, quadD=0, joelhoE=0, joelhoD=0, tornozE=0, tornozD=0, T=0, pesc=0, z=ZQ)
REPOUSO_P = dict(ombroE=-4, ombroD=3, cotovE=8, cotovD=10, pulsoE=0, pulsoD=0, quadE=0, quadD=0, joelhoE=0, joelhoD=0, tornozE=0, tornozD=0, T=2, pesc=-2, z=ZQ)

def respira(P, t0, t1, amp=0.010, per=3.2):
    """Sobe/desce o tronco e a cabeça de leve (sem mexer nas pernas)."""
    t = t0
    while t < t1:
        key(P["T"], "location", F(t), (0, 0, 0)); key(P["T"], "location", F(t + per / 2), (0, 0, amp)); t += per
    key(P["T"], "location", F(t1), (0, 0, 0))

def altura_perna(a, k):
    return LT * math.cos(math.radians(a)) + LS * math.cos(math.radians(a + k)) + LP

def andar(P, t0, t1, p0, p1, ciclo=1.0, perfil=True, braco_livre=("E", "D")):
    """Caminhada procedural: coxa/joelho/tornozelo com fase oposta, quadril calculado para o pé de apoio
    tocar o chão, balanço de braço com cotovelo, inclinação do tronco e contrapeso da cabeça."""
    p0, p1 = Vector(p0), Vector(p1); dur = t1 - t0; v = (p1 - p0).length / dur
    A = math.degrees(math.asin(min(0.6, v * ciclo / 4 / LEG))) if perfil else 0
    f0, f1 = F(t0), F(t1)
    for f in range(f0, f1 + 1):
        t = f / FPS; u = (t - t0) / dur
        e = min(1.0, (t - t0) / 0.35, (t1 - t) / 0.35)  # entra/sai suave
        e = max(0.0, e); ph = 2 * math.pi * (t - t0) / ciclo
        key(P["raiz"], "location", f, p0.lerp(p1, u))
        if perfil:
            ang = {}
            for s, d in (("D", 0), ("E", math.pi)):
                fz = ph + d; a = A * math.sin(fz) * e
                k = -(4 + 52 * max(0.0, math.cos(fz)) ** 1.6) * e
                pe = -(a + k) + 14 * math.sin(fz) * e
                ang["quad" + s] = a; ang["joelho" + s] = k; ang["tornoz" + s] = pe
            z = max(altura_perna(ang["quadD"], ang["joelhoD"]), altura_perna(ang["quadE"], ang["joelhoE"]))
            sw = 20 * e
            if "D" in braco_livre: ang["ombroD"] = -sw * math.sin(ph); ang["cotovD"] = 12 + 22 * max(0.0, -math.sin(ph)) * e
            if "E" in braco_livre: ang["ombroE"] = sw * math.sin(ph); ang["cotovE"] = 12 + 22 * max(0.0, math.sin(ph)) * e
            ang["T"] = 5 * e + 1.5 * math.cos(2 * ph) * e; ang["pesc"] = -3 * e - 1.5 * math.cos(2 * ph) * e
            pose(P, f, z=z, **ang)
        else:   # visto de frente/costas: escurço da coxa da perna que levanta, gingado do quadril, braços laterais
            ang = {}
            for s, d in (("D", 0), ("E", math.pi)):
                lev = max(0.0, math.sin(ph + d)) * e
                key(P["quad" + s], "scale", f, (1, 1, 1 - 0.28 * lev)); key(P["joelho" + s], "scale", f, (1, 1, 1))
                ang["joelho" + s] = 0
            ang["T"] = 3.5 * math.sin(ph) * e; ang["pesc"] = -2.5 * math.sin(ph) * e
            ang["ombroE"] = -6 + 7 * math.sin(ph) * e; ang["ombroD"] = 6 + 7 * math.sin(ph) * e
            ang["cotovE"] = -8; ang["cotovD"] = 8
            pose(P, f, z=ZQ - 0.03 * abs(math.sin(ph)) * e, **ang)

def mirar(c, alvo): c.rotation_euler = (Vector(alvo) - c.location).to_track_quat("-Z", "Y").to_euler()
def ang_cam(de, para):
    d = Vector(para) - Vector(de); return math.atan2(d.x, -d.y)
