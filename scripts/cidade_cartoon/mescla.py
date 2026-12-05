# CIDADE CARTOON · carregador da mescla: cenário 3D do CIDADE DE BLOQUINHOS + personagens 2D do CARTOON 2,5D ARTICULADO.
# Uso no início de uma cena (Blender headless):
#   exec(open(".../scripts/cidade_cartoon/mescla.py", encoding="utf-8").read())
#   s = iniciar(projeto=r"C:/Users/wagne/Videos/<tema>_trabalho/cartoon", fim=2683)   # palco 1080×910 (topo = professor)
# Depois disso ficam disponíveis:
#   · rig 2D no espaço global: boneco, vista, rosto, pose, andar, respira, aplicar, key, F, REPOUSO, REPOUSO_P, _fcs…
#   · kit de blocos em BQ[...] (nomes iguais aos do rig, por isso em espaço próprio): BQ["placa"], BQ["predio"], BQ["Bloquinho"]…
#   · atalhos abaixo: chave (registra chave seca), iv (pop), seco, pulsa, xis, certo, sala, ps/ato/lugar (Bia), normaliza_chaves.
import os, math, bpy
_DIR = os.path.dirname(os.path.abspath(globals().get("__file__", ""))) if globals().get("__file__") else \
    r"D:/Wagner/Video/Video Editor/exportacao-github/direcao-studio/scripts/cidade_cartoon"
_SCRIPTS = os.path.normpath(os.path.join(_DIR, ".."))
RAD = math.radians
INTERP = {}

def iniciar(projeto, w=1080, h=910, fim=120, amostras=24, formato="JPEG"):
    """Carrega rig.py (global) e o kit de blocos (BQ). O rig apaga a cena, por isso vem primeiro."""
    os.environ["CARTOON_PROJETO"] = projeto
    exec(open(f"{_SCRIPTS}/cartoon_25d/rig.py", encoding="utf-8").read(), globals())
    BQ = {"__name__": "bq"}
    for f_ in ("mundo.py", "bloquinho.py"): exec(open(f"{_SCRIPTS}/cidade_bloquinhos/{f_}", encoding="utf-8").read(), BQ)
    globals()["BQ"] = BQ
    _chave_kit = BQ["chave"]
    def chave(o, prop, f, v, interp=None):
        _chave_kit(o, prop, f, v, interp)
        if interp: INTERP[(o.name, prop, int(f))] = interp
    BQ["chave"] = chave            # o kit (Bloquinho incluso) passa a registrar as chaves secas
    globals()["chave"] = chave
    s = BQ["preparar_render"](w=w, h=h, inicio=1, fim=fim, amostras=amostras, formato=formato); BQ["luz_sol"]()
    return s

def Q(t): return max(1, round(t * 30))

def iv(obj, faixas, e=1.0):
    """Pop com overshoot em cada faixa (t0, t1|None) em segundos; some encolhendo depois de t1."""
    chave(obj, "scale", 1, (0, 0, 0), "CONSTANT")
    for t0, t1 in faixas:
        f0 = Q(t0); chave(obj, "scale", f0 - 1, (0, 0, 0)); chave(obj, "scale", f0 + 4, (1.15 * e,) * 3); chave(obj, "scale", f0 + 7, (e,) * 3)
        if t1: f1 = Q(t1); chave(obj, "scale", f1, (e,) * 3); chave(obj, "scale", f1 + 4, (0, 0, 0))
def seco(obj, faixas, e=1.0):
    chave(obj, "scale", 1, (0, 0, 0), "CONSTANT")
    for t0, t1 in faixas: chave(obj, "scale", Q(t0), (e,) * 3, "CONSTANT"); chave(obj, "scale", Q(t1) + 1, (0, 0, 0), "CONSTANT")
def pulsa(obj, t, e=1.0, k=1.25):
    f = Q(t); chave(obj, "scale", f - 1, (e,) * 3); chave(obj, "scale", f + 4, (e * k,) * 3); chave(obj, "scale", f + 9, (e,) * 3)
def xis(nome, loc, tam=1.0, cor="vermelho"):
    r = BQ["vazio"](nome, loc)
    for i, a in enumerate((40, -40)): BQ["caixa"](f"{nome}{i}", (0, 0, 0), (0.18 * tam, 0.06, 1.5 * tam), cor, 0.02, r, (0, RAD(a), 0))
    return r
def certo(nome, loc, tam=1.0, cor="dinheiro"):
    r = BQ["vazio"](nome, loc)
    BQ["caixa"](f"{nome}0", (-0.3 * tam, 0, 0), (0.18 * tam, 0.06, 0.5 * tam), cor, 0.02, r, (0, RAD(-45), 0))
    BQ["caixa"](f"{nome}1", (0.27 * tam, 0, 0.21 * tam), (0.18 * tam, 0.06, 1.1 * tam), cor, 0.02, r, (0, RAD(45), 0))
    return r
def sala(X, parede, piso="madeira", larg=16):
    BQ["piso_padrao"](f"piso{X}", (X, 0.8, 0.012), (larg, 8), piso, "madeira_esc" if piso == "madeira" else "bege",
                      "tabua" if piso == "madeira" else "ladrilho", 2.0)
    BQ["parede"](f"parede{X}", (X, 3.6, 0), larg, 5.2, parede, rodape="branco")

# ---- personagem 2D: poses acumuladas (nada deriva entre eventos distantes)
def ps(P, t, base=None, **ang):
    if base is not None: P["ult"] = dict(base)
    P.setdefault("ult", dict(REPOUSO)); P["ult"].update(ang); pose(P, t if isinstance(t, int) else F(t), **P["ult"])
def ato(P, t, **ang):
    ps(P, F(t) - 6); ps(P, t, **ang)
def lugar(P, t, loc, ry=0.0):
    key(P["raiz"], "location", F(t), loc, const=True); key(P["raiz"], "rotation_euler", F(t), (0, ry, 0), const=True)
SENTA_P = dict(z=0.56, quadE=82, quadD=88, joelhoE=-84, joelhoD=-90, tornozE=4, tornozD=4, T=4, pesc=0)

def normaliza_chaves(personagens=(), presos=()):
    """Chave CONSTANT do Blender vaza para as vizinhas: refaz a interpolação de tudo que não é personagem 2D
    a partir do registro INTERP. `presos` = objetos 3D presos ao boneco (livro, asas) que trocam seco."""
    fora = set()
    for P in personagens: fora |= set([P["raiz"]] + list(P["raiz"].children_recursive))
    for o in bpy.data.objects:
        ad = o.animation_data
        if o in fora or not (ad and ad.action): continue
        for fc in _fcs(o):
            for k in fc.keyframe_points: k.interpolation = INTERP.get((o.name, fc.data_path, int(round(k.co.x))), "BEZIER")
    for a in presos:
        for fc in _fcs(a):
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
