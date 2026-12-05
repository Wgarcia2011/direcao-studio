# Corte 11 · 5 passos para tribunais — template CIDADE CARTOON (1080×910, 2683 quadros, 30 fps).
# Cenário 3D do CIDADE DE BLOQUINHOS + Bia em peças 2D articuladas (CARTOON 2,5D ARTICULADO). Sem Kie.
#   blender -b --factory-startup -P cena_5passos.py -- <saida> "30,300,..."  (folha) | todos | nenhum
# Tempos = segundos do corte montado (C:/Users/wagne/Videos/c11_tribunais_trabalho/corte.json).
# Cenários: PRAÇA x=0 · BIBLIOTECA x=40 · QUARTO x=80 · TRILHO x=120 · SALA DE PROVA x=160 · DEGRAUS x=200
import bpy, os, sys, math
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAIDA = argv[0] if argv else r"C:/Users/wagne/Videos/c11_tribunais_trabalho/palco"
QUADROS = argv[1] if len(argv) > 1 else "40,250,400,560,700,900,990,1100,1270,1420,1500,1600,1780,1950,2050,2180,2300,2450,2560,2660"
os.makedirs(SAIDA, exist_ok=True)
D = r"D:/Wagner/Video/Video Editor/exportacao-github/direcao-studio/scripts"
os.environ["CARTOON_PROJETO"] = r"C:/Users/wagne/Videos/c11_tribunais_trabalho/cartoon"
exec(open(f"{D}/cartoon_25d/rig.py", encoding="utf-8").read())          # rig 2D (boneco, andar, pose, vista, rosto…) no espaço global
BQ = {"__name__": "bq"}                                                   # kit de bloquinhos em espaço próprio (nomes iguais: placa, vazio…)
for f_ in ("mundo.py", "bloquinho.py"): exec(open(f"{D}/cidade_bloquinhos/{f_}", encoding="utf-8").read(), BQ)
FIM = 2683
s = BQ["preparar_render"](w=1080, h=910, inicio=1, fim=FIM, amostras=24, formato="JPEG"); BQ["luz_sol"]()
PRA, BIB, QUA, TRI, SAL, DEG = 0, 40, 80, 120, 160, 200
RAD = math.radians

# ---------------------------------------------------------------- utilidades do lado 3D
INTERP = {}
_chave_kit = BQ["chave"]
def chave(o, prop, f, v, interp=None):
    _chave_kit(o, prop, f, v, interp)
    if interp: INTERP[(o.name, prop, int(f))] = interp
BQ["chave"] = chave                       # Bloquinho e o resto do kit passam a registrar as chaves secas
caixa, cil, bplaca, bvazio, bola, M3 = BQ["caixa"], BQ["cil"], BQ["placa"], BQ["vazio"], BQ["bola_lowpoly"], BQ["mat"]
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
    r = bvazio(nome, loc)
    for i, a in enumerate((40, -40)): caixa(f"{nome}{i}", (0, 0, 0), (0.18 * tam, 0.06, 1.5 * tam), cor, 0.02, r, (0, RAD(a), 0))
    return r
def certo(nome, loc, tam=1.0, cor="dinheiro"):
    r = bvazio(nome, loc)
    caixa(f"{nome}0", (-0.3 * tam, 0, 0), (0.18 * tam, 0.06, 0.5 * tam), cor, 0.02, r, (0, RAD(-45), 0))
    caixa(f"{nome}1", (0.27 * tam, 0, 0.21 * tam), (0.18 * tam, 0.06, 1.1 * tam), cor, 0.02, r, (0, RAD(45), 0))
    return r
CORES = ("vermelho", "azul", "amarelo", "dinheiro", "laranja", "petroleo", "vinho", "verde_agua")
def sala(X, parede, piso="madeira", larg=16):
    BQ["piso_padrao"](f"piso{X}", (X, 0.8, 0.012), (larg, 8), piso, "madeira_esc" if piso == "madeira" else "bege", "tabua" if piso == "madeira" else "ladrilho", 2.0)
    BQ["parede"](f"parede{X}", (X, 3.6, 0), larg, 5.2, parede, rodape="branco")

# ---------------------------------------------------------------- utilidades da Bia (2D)
FORA = (0, 0, -40)
def ps(P, t, base=None, **ang):
    if base is not None: P["ult"] = dict(base)
    P.setdefault("ult", dict(REPOUSO)); P["ult"].update(ang); pose(P, t if isinstance(t, int) else F(t), **P["ult"])
def ato(P, t, **ang):        # segura a pose atual 6 quadros antes e vai para a nova (nada deriva entre eventos distantes)
    ps(P, F(t) - 6); ps(P, t, **ang)
def lugar(P, t, loc, ry=0.0):
    key(P["raiz"], "location", F(t), loc, const=True); key(P["raiz"], "rotation_euler", F(t), (0, ry, 0), const=True)
SENTA_P = dict(z=0.56, quadE=82, quadD=88, joelhoE=-84, joelhoD=-90, tornozE=4, tornozD=4, T=4, pesc=0)

# ================================================================ CENÁRIOS
BQ["chao"]("grama", (520, 140), "grama")
# PRAÇA: poste com placas para todo lado; rua reta até o TRIBUNAL
BQ["piso_padrao"]("praPiso", (PRA, 0.2, 0.012), (16, 6), "tijolo", "rejunte", "tijolo", 3.0)
caixa("praRua", (PRA, 12, 0.01), (3.4, 18, 0.03), "asfalto", 0)
for i in range(6): caixa(f"praFaixa{i}", (PRA, 5 + i * 3, 0.03), (0.18, 1.4, 0.01), "faixa", 0)
BQ["predio"]("tribunal", (PRA, 22, 0), 7, 4, 7, "creme", varanda=False)
for dx in (-2.4, -0.8, 0.8, 2.4): cil(f"colTrib{dx}", (PRA + dx, 19.7, 1.6), 0.28, 3.2, "branco", 12)
bplaca("pTribunal", "TRIBUNAL", (PRA, 19.5, 4.1), 3.6, 0.7, "azul", "branco")
for i, (x, y) in enumerate(((-6, 1.6), (5.8, 1.8), (-3.5, 8), (3.6, 9), (-3, 15), (3.2, 16))): BQ["arvore"](f"praArv{i}", (PRA + x, y, 0), 1.1, 3 + i)
BQ["nuvem"]("praN", (PRA - 3, 30, 13), 2.5, 4)
cil("poste", (PRA + 1.3, 1.0, 1.8), 0.08, 3.6, "cinza_esc", 8)
SETAS = [("INSS", 3.2, 25), ("POLÍCIA", 2.85, -30), ("BANCO", 2.5, 35), ("TRT", 2.15, -20), ("PREFEITURA", 1.8, 28), ("TJ", 1.45, -35), ("CORREIOS", 1.1, 18)]
setas = {}
for i, (txt, z, rz) in enumerate(SETAS):
    piv = bvazio(f"seta{i}", (PRA + 1.3, 0.96, z), rot=(0, 0, RAD(rz)))
    p = bplaca(f"pSeta{i}", txt, (0.8 if i % 2 else -0.8, 0, 0), 1.5, 0.3, CORES[i % 8], "branco", prof=0.05); p.parent = piv
    setas[txt] = piv
    if txt not in ("TRT", "TJ"):   # "escolhe uma área": as placas que não são de tribunal caem
        chave(piv, "location", Q(9.6) + i, (PRA + 1.3, 0.96, z)); chave(piv, "location", Q(9.6) + 14 + i, (PRA + 1.3, 0.6, 0.15))
        chave(piv, "rotation_euler", Q(9.6) + i, (0, 0, RAD(rz))); chave(piv, "rotation_euler", Q(9.6) + 14 + i, (RAD(80), RAD(20 * (i % 3 - 1)), RAD(rz)))
pInterroga = bplaca("pInterroga", "?", (PRA - 1.2, 0.3, 2.95), 0.6, 0.6, "amarelo", "preto"); iv(pInterroga, [(0.4, 3.4)])
pTribunais = bplaca("pTribunais", "TRIBUNAIS", (PRA + 1.3, 0.85, 3.85), 2.6, 0.55, "azul", "branco"); iv(pTribunais, [(7.6, None)])
pMaterias = bplaca("pMaterias", "MATÉRIAS", (PRA - 2.4, 7.0, 1.4), 2.0, 0.45, "amarelo", "preto", haste=0.9); iv(pMaterias, [(12.3, None)])
pBanca = bplaca("pBanca", "BANCA", (PRA + 2.4, 10.0, 1.4), 1.6, 0.45, "laranja", "branco", haste=0.9); iv(pBanca, [(13.1, None)])
# BIBLIOTECA: estante enorme (amplo) com o NÚCLEO brilhando; cantinho do "gosto"; abacaxi
sala(BIB, "bege", larg=18)
caixa("estante", (BIB - 1.0, 3.2, 2.2), (10.0, 0.7, 4.4), "madeira_esc", 0.03)
for r_ in range(4):
    caixa(f"prat{r_}", (BIB - 1.0, 2.9, 0.35 + r_ * 1.05), (9.8, 0.6, 0.06), "madeira", 0)
    x = BIB - 5.7
    while x < BIB + 3.6:
        w = 0.14 + ((int(x * 37) + r_) % 4) * 0.03; h = 0.62 + ((int(x * 53) + r_) % 3) * 0.1
        caixa(f"liv{r_}_{x:.2f}", (x + w / 2, 2.85, 0.39 + r_ * 1.05 + h / 2), (w - 0.02, 0.4, h), CORES[(int(x * 91) + r_) % 8], 0.005)
        x += w
nucleo = bvazio("nucleo", (BIB - 1.0, 2.2, 2.1))
caixa("nucleoCaixa", (0, 0, 0), (2.4, 0.5, 1.6), M3("nucleoLuz", "amarelo", emis=1.6), 0.04, nucleo)
bplaca("pNucleo", "NÚCLEO", (BIB - 1.0, 1.9, 3.3), 2.6, 0.65, "preto", "amarelo")
iv(nucleo, [(18.5, None)], 1.0); iv(bpy.data.objects["pNucleo"], [(19.4, None)])
for i, (txt, t) in enumerate((("PORTUGUÊS", 22.1), ("CONSTITUCIONAL", 22.9), ("ADMINISTRATIVO", 23.9))):
    p = bplaca(f"pMat{i}", txt, (BIB - 1.0, 1.5, 2.55 - i * 0.62), 3.6, 0.55, ("azul", "vermelho", "dinheiro")[i], "branco"); iv(p, [(t, 27.2)])
pAmplo = bplaca("pAmplo", "ESTUDO AMPLO", (BIB + 0.8, 1.6, 4.15), 4.2, 0.7, "branco", "preto"); iv(pAmplo, [(16.9, 27.2)])
caixa("cantoGosto", (BIB + 5.6, 2.9, 1.0), (2.2, 0.8, 2.0), "menta", 0.03)
for i in range(6): caixa(f"livGosto{i}", (BIB + 4.8 + i * 0.3, 2.6, 2.3), (0.22, 0.4, 0.62), "vermelho" if i % 2 else "laranja", 0.005)
pGosto = bplaca("pGosto", "SÓ O QUE EU GOSTO", (BIB + 5.2, 2.2, 3.1), 3.4, 0.6, "vermelho", "branco"); iv(pGosto, [(28.4, None)])
abacaxi = bvazio("abacaxi", (BIB - 3.2, 1.2, 0))
bola("abaCorpo", (0, 0, 1.25), 1.0, M3("abaPele", "#E8A93A"), 1, escala=(0.9, 0.9, 1.25), pai=abacaxi, seed=4, ruido=0.08)
for i in range(7):
    a = i * 2 * math.pi / 7
    caixa(f"abaFolha{i}", (0.22 * math.cos(a), 0.22 * math.sin(a), 2.75), (0.16, 0.06, 1.1), "folha", 0.01, abacaxi, (RAD(25) * math.sin(a), RAD(-25) * math.cos(a), a))
iv(abacaxi, [(31.8, None)])
cascas = []
for i in range(8):
    c = caixa(f"casca{i}", (BIB - 3.2, 1.2, 1.3), (0.35, 0.08, 0.5), "#C9862A", 0.02); cascas.append(c)
    a = i * 2 * math.pi / 8
    chave(c, "scale", 1, (0, 0, 0), "CONSTANT"); chave(c, "scale", Q(33.8), (0, 0, 0), "CONSTANT"); chave(c, "scale", Q(33.8) + 1, (1, 1, 1))
    chave(c, "location", Q(33.8), (BIB - 3.2 + 0.8 * math.cos(a), 1.2 + 0.8 * math.sin(a) * 0.3, 1.3 + 0.3 * math.sin(a)))
    chave(c, "location", Q(34.5), (BIB - 3.2 + 2.6 * math.cos(a), 1.2 - 0.6, 2.4 + 1.2 * math.sin(a)))
    chave(c, "rotation_euler", Q(33.8), (0, 0, 0)); chave(c, "rotation_euler", Q(34.5), (i, i * 2, i))
# QUARTO: cama, escrivaninha, janela com lua, varão (morcego)
sala(QUA, "verde_agua")
caixa("cama", (QUA + 3.4, 1.6, 0.3), (2.0, 2.6, 0.6), "azul", 0.04); caixa("colchao", (QUA + 3.4, 1.6, 0.66), (1.9, 2.5, 0.16), "branco", 0.04)
caixa("mesaQ", (QUA - 1.2, 1.1, 0.76), (1.6, 0.8, 0.06), "madeira", 0.02)
for dx in (-0.7, 0.7): caixa(f"mesaQpe{dx}", (QUA - 1.2 + dx, 1.1, 0.37), (0.08, 0.7, 0.74), "madeira_esc", 0)
caixa("cadQ", (QUA - 2.3, 1.1, 0.46), (0.55, 0.55, 0.08), "laranja", 0.02)
for i in range(3): caixa(f"livQ{i}", (QUA - 0.8, 1.1, 0.84 + i * 0.09), (0.44, 0.32, 0.08), CORES[i], 0.01)
caixa("janelaQ", (QUA + 3.4, 3.48, 2.9), (1.6, 0.05, 1.3), "azul_esc", 0.01)
luaQ = bola("luaQ", (QUA + 3.4, 3.4, 3.05), 0.3, M3("lua", "amarelo", emis=0.6), 1, ruido=0.02); iv(luaQ, [(44.9, None)])
for dx in (-1.2, 1.2): cil(f"varaoPe{dx}", (QUA + 6.2 + dx, 1.4, 1.6), 0.06, 3.2, "cinza_esc", 8)
cil("varao", (QUA + 6.2, 1.4, 3.2), 0.06, 2.4, "cinza", 8, rot=(0, RAD(90), 0))
pErra = bplaca("pErra", "ONDE MAIS ERRAM", (QUA + 1.4, 2.0, 2.9), 3.6, 0.6, "vermelho", "branco"); iv(pErra, [(35.6, 37.2)])
pReal = bplaca("pReal", "ROTINA REAL", (QUA - 1.3, 2.0, 3.0), 2.8, 0.6, "dinheiro", "branco"); iv(pReal, [(38.6, 42.0)])
pIdeal = bplaca("pIdeal", "ROTINA IDEAL", (QUA + 1.9, 2.0, 3.0), 2.8, 0.6, "branco", "preto"); iv(pIdeal, [(41.0, 42.0)])
xIdeal = xis("xIdeal", (QUA + 1.9, 1.9, 3.0), 0.8); iv(xIdeal, [(41.5, 42.0)])
okReal = certo("okReal", (QUA - 1.3, 1.9, 3.75), 0.5); iv(okReal, [(39.3, 42.0)])
p6h = bplaca("p6h", "6H POR DIA", (QUA + 0.6, 2.0, 3.0), 3.0, 0.75, "vermelho", "branco"); iv(p6h, [(42.8, 48.2)])
p130 = bplaca("p130", "1H30 POR DIA", (QUA + 0.2, 2.0, 3.0), 3.2, 0.75, "dinheiro", "branco"); iv(p130, [(49.9, None)])
ok130 = certo("ok130", (QUA + 2.2, 1.9, 3.0), 0.55); iv(ok130, [(50.4, None)])
pDormir = bplaca("pDormir", "E O SONO?", (QUA + 3.4, 1.6, 1.6), 1.8, 0.4, "azul_claro", "azul"); iv(pDormir, [(45.0, 46.6)])
# TRILHO: DIA 1 · TEORIA 1 → QUESTÕES 1 → termômetro
sala(TRI, "creme", "creme", larg=18)
pDia1 = bplaca("pDia1", "DIA 1", (TRI - 2.6, 3.3, 3.35), 2.0, 0.75, "vermelho", "branco"); iv(pDia1, [(53.2, None)])
caixa("calDia1", (TRI - 2.6, 3.45, 2.75), (1.8, 0.06, 1.7), "branco", 0.02)
teoria = bvazio("teoria", (TRI - 3.4, 1.4, 0))
caixa("livroGrande", (0, 0, 0.55), (1.2, 0.9, 1.1), "azul", 0.04, teoria); caixa("livroFolhas", (0.08, -0.02, 0.55), (1.1, 0.9, 0.95), "branco", 0.02, teoria)
bplaca("pTeoria", "TEORIA 1", (TRI - 3.4, 0.85, 1.6), 2.0, 0.55, "azul", "branco"); iv(teoria, [(57.4, None)]); iv(bpy.data.objects["pTeoria"], [(57.6, None)])
quest = bvazio("questoes", (TRI + 0.4, 1.4, 0))
for i in range(8): caixa(f"folhaQ{i}", (0, 0, 0.05 + i * 0.07), (0.9, 0.7, 0.05), "branco", 0.005, quest, (0, 0, RAD((i * 13) % 9 - 4)))
okQ = certo("okQ", (TRI + 0.4, 0.95, 1.3), 0.45); iv(okQ, [(62.8, None)])
bplaca("pQuest", "QUESTÕES 1", (TRI + 0.4, 0.85, 1.0), 2.2, 0.55, "laranja", "branco"); iv(quest, [(60.3, None)]); iv(bpy.data.objects["pQuest"], [(60.5, None)])
termo = bvazio("termo", (TRI + 3.8, 1.6, 0))
cil("termoVidro", (0, 0, 1.9), 0.36, 3.2, M3("vidroT", "#DDEFF7", rough=0.2), 20, pai=termo)
bola("termoBulbo", (0, 0, 0.35), 0.55, M3("bulbo", "dinheiro", emis=0.4), 2, pai=termo, ruido=0.0)
nivel = bvazio("termoNivel", (0, -0.34, 0.5), termo)
cil("termoFluido", (0, 0, 1.4), 0.2, 2.8, M3("fluido", "dinheiro", emis=0.4), 16, pai=nivel)
for k in range(5): caixa(f"termoRisca{k}", (0.4, -0.2, 1.0 + k * 0.6), (0.25, 0.04, 0.05), "preto", 0, termo)
bplaca("pTermo", "TERMÔMETRO", (TRI + 3.8, 1.0, 3.85), 2.4, 0.45, "branco", "preto")
iv(termo, [(63.4, None)]); iv(bpy.data.objects["pTermo"], [(63.6, None)])
chave(nivel, "scale", 1, (1, 1, 0.08), "CONSTANT"); chave(nivel, "scale", Q(64.2), (1, 1, 0.08)); chave(nivel, "scale", Q(68.0), (1, 1, 1.0))
pImediato = bplaca("pImediato", "NA HORA!", (TRI + 2.0, 1.0, 2.9), 1.8, 0.5, "amarelo", "preto"); iv(pImediato, [(68.0, None)])
# SALA DE PROVA: fiscal, relógio, mar de cadeiras (20 mil)
BQ["piso_padrao"]("pisoSAL", (SAL, 8.5, 0.012), (34, 22), "creme", "bege", "ladrilho", 2.0)
caixa("lousaS", (SAL - 0.2, 0.3, 3.1), (2.6, 0.06, 1.0), "petroleo", 0.02); bplaca("pProva", "PROVA", (SAL - 0.2, 0.25, 3.1), 1.8, 0.5, "petroleo", "branco", prof=0.02)
for dx in (-1.2, 1.0): cil(f"lousaPe{dx}", (SAL - 0.2 + dx, 0.32, 1.3), 0.04, 2.6, "cinza_esc", 8)
cil("relPe", (SAL + 1.9, 0.32, 1.45), 0.04, 2.9, "cinza_esc", 8)
relogio = bvazio("relogio", (SAL + 1.9, 0.26, 3.1), rot=(RAD(90), 0, 0))
cil("relCorpo", (0, 0, 0), 0.55, 0.08, "branco", 24, pai=relogio)
ponteiro = bvazio("ponteiro", (0, 0, 0.06), relogio)
caixa("relPont", (0, 0.2, 0), (0.05, 0.42, 0.03), "vermelho", 0, ponteiro)
chave(ponteiro, "rotation_euler", Q(70.0), (0, 0, 0), "LINEAR"); chave(ponteiro, "rotation_euler", Q(85.0), (0, 0, RAD(-720)), "LINEAR")
for i in range(30):
    for j in range(16):
        x = SAL - 7.5 + i * 1.0 + (j % 2) * 0.3; y = 1.6 - j * 1.1 if False else 1.6 + j * 1.1
        if (i < 2 and j < 3) or (abs(x - (SAL + 0.3)) < 0.6 and j == 0): continue
        caixa(f"mesaS{i}_{j}", (x, y, 0.72), (0.7, 0.5, 0.05), "madeira", 0)
        if (i * 7 + j * 3) % 5:   # candidato de bloco sentado
            caixa(f"candC{i}_{j}", (x, y + 0.45, 0.85), (0.45, 0.3, 0.6), CORES[(i + j) % 8], 0.02)
            caixa(f"candH{i}_{j}", (x, y + 0.45, 1.38), (0.36, 0.34, 0.36), "pele" if (i + j) % 3 else "pele_esc", 0.03)
caixa("mesaBia", (SAL + 0.3, 1.0, 0.72), (0.8, 0.55, 0.05), "madeira", 0); caixa("mesaBiaPe", (SAL + 0.3, 1.0, 0.36), (0.08, 0.4, 0.72), "cinza_esc", 0)
caixa("cadBia", (SAL - 0.45, 1.0, 0.46), (0.5, 0.5, 0.08), "azul", 0.02)
fiscal = BQ["Bloquinho"]("Fiscal", (SAL + 3.2, -0.4, 0), -25, tipo="fiscal")
pPronta = bplaca("pPronta", "TÔ PRONTA?", (SAL - 4.3, 0.6, 2.8), 2.6, 0.6, "branco", "preto"); iv(pPronta, [(74.8, 77.2)])
pNinguem = bplaca("pNinguem", "NINGUÉM SE SENTE PRONTO", (SAL - 3.2, 0.6, 2.8), 4.6, 0.6, "amarelo", "preto"); iv(pNinguem, [(77.4, 80.0)])
p20mil = bplaca("p20mil", "+20 MIL CANDIDATOS", (SAL + 0.5, 9.0, 3.6), 7.0, 1.3, "vermelho", "branco"); iv(p20mil, [(82.0, None)])
# DEGRAUS 1 → 5
sala(DEG, "azul_claro", "creme")
DEGRAU = []
for i in range(5):
    h = 0.3 * (i + 1); x = DEG - 3.2 + i * 1.3
    caixa(f"degrau{i}", (x, 1.2, h / 2), (1.3, 1.8, h), ("creme", "amarelo", "laranja", "dinheiro", "azul")[i], 0.02)
    p = bplaca(f"pDeg{i}", str(i + 1), (x, 0.28, h - 0.18), 0.4, 0.3, "branco", "preto", prof=0.03); iv(p, [(85.3 + i * 0.25, None)])
    DEGRAU.append((x, h))
pPassos = bplaca("pPassos", "5 PASSOS", (DEG - 1.6, 2.4, 3.3), 3.0, 0.8, "dinheiro", "branco"); iv(pPassos, [(85.8, None)])
for i in range(20):
    c = caixa(f"conf{i}", (DEG - 3 + (i * 0.31) % 6, 0.8 + (i % 3) * 0.4, 6), (0.12, 0.12, 0.04), CORES[i % 5], 0)
    chave(c, "location", 1, (DEG, -60, 0), "CONSTANT"); chave(c, "location", Q(88.0) - 1, (DEG, -60, 0), "CONSTANT")
    chave(c, "location", Q(88.0), (DEG - 3 + (i * 0.31) % 6, 0.8 + (i % 3) * 0.4, 5.5))
    chave(c, "location", FIM, (DEG - 3 + (i * 0.31) % 6, 0.6 + (i % 3) * 0.4, 2.0))
    chave(c, "rotation_euler", Q(88.0), (0, 0, 0)); chave(c, "rotation_euler", FIM, (i, i * 2, i))

# ================================================================ CÂMERA (um plano por ideia, chicote nas trocas)
cam, alvo = BQ["camera"]("Cam", (PRA, -6.4, 1.9), (PRA, 1.0, 1.5), 34)
cam.data.clip_end = 400
def pose_cam(f, c, a, const=False):
    chave(cam, "location", f, c); chave(alvo, "location", f, a)
    if const:
        for o in (cam, alvo):
            for fc in _fcs(o):
                for k in fc.keyframe_points:
                    if int(round(k.co.x)) == f: k.interpolation = "CONSTANT"; INTERP[(o.name, fc.data_path, f)] = "CONSTANT"
PLANO = {
    "PRA": ((PRA, -4.6, 1.9), (PRA, 1.0, 1.9)),
    "PRAR": ((PRA - 1.1, -3.4, 3.3), (PRA - 0.3, 14.0, 0.9)),
    "BIB": ((BIB, -6.6, 2.4), (BIB, 2.0, 2.1)),
    "BIBG": ((BIB + 3.6, -5.2, 2.1), (BIB + 3.6, 1.5, 1.7)),
    "BIBA": ((BIB - 2.2, -5.4, 2.1), (BIB - 2.2, 1.2, 1.6)),
    "QUA": ((QUA + 0.4, -6.4, 2.3), (QUA + 0.4, 1.5, 1.9)),
    "QUAS": ((QUA - 0.6, -5.8, 2.2), (QUA - 0.6, 1.5, 1.8)),
    "QUAM": ((QUA + 6.0, -4.6, 2.2), (QUA + 6.0, 1.4, 2.0)),
    "TRI": ((TRI - 3.0, -5.6, 2.2), (TRI - 3.0, 1.4, 1.8)),
    "TRIT": ((TRI + 1.6, -6.4, 2.3), (TRI + 1.6, 1.4, 1.9)),
    "SAL": ((SAL - 2.4, -5.8, 2.1), (SAL - 2.4, 1.6, 1.7)),
    "SALW": ((SAL + 0.5, -7.5, 6.0), (SAL + 0.5, 7.0, 0.8)),
    "DEG": ((DEG - 0.5, -7.2, 2.6), (DEG - 0.5, 1.2, 2.0)),
}
ROTEIRO = [(1, "PRA"), (330, "PRAR"), (450, "BIB"), (820, "BIBG"), (950, "BIBA"), (1044, "QUA"), (1395, "QUAM"), (1452, "QUAS"), (1530, "TRI"),
           (1795, "TRIT"), (2100, "SAL"), (2400, "SALW"), (2550, "DEG")]
for i, (f, nome) in enumerate(ROTEIRO):
    c, a = PLANO[nome]
    fim = ROTEIRO[i + 1][0] - 5 if i + 1 < len(ROTEIRO) else FIM
    if i == 0: pose_cam(1, c, a)
    else:
        lado = 1 if i % 2 else -1
        pose_cam(f, c, (a[0] - 6 * lado, a[1], a[2])); pose_cam(f + 4, c, a)
    c2 = (c[0] + 0.2, c[1] + 0.6, c[2] - 0.05) if nome != "SALW" else (SAL + 0.5, -11.0, 8.5)
    pose_cam(fim - 1, c2, a)
    if i + 1 < len(ROTEIRO):
        lado2 = 1 if (i + 1) % 2 else -1
        pose_cam(fim + 4, c2, (a[0] + 6 * lado2, a[1], a[2]), const=True)
# placa do passo presa à câmera (canto superior esquerdo)
rel = bvazio("passoCam", (-1.55, 1.25, -4.5), cam, (RAD(-90), 0, 0))
for i, (txt, t0, t1) in enumerate((("PASSO 1", 3.7, 14.9), ("PASSO 2", 15.1, 34.6), ("PASSO 3", 34.8, 50.9), ("PASSO 4", 51.0, 69.9), ("PASSO 5", 70.2, 84.9))):
    p = bplaca(f"pPasso{i}", txt, (0, 0, 0), 1.3, 0.45, ("azul", "vermelho", "laranja", "dinheiro", "petroleo")[i], "branco")
    p.parent = rel; p.location = (0, 0, 0); p.rotation_euler = (0, 0, 0); iv(p, [(t0, t1 - 0.1)])

# ================================================================ BIA (2D articulada)
B = boneco("bia", FORA, ("frente", "perfil", "costas"))
livro = caixa("biaLivro", (0, -0.03, -0.1), (0.34, 0.04, 0.42), "azul", 0.01, B["pulsoD"])
seco(livro, [(16.0, 26.9), (57.4, 60.0), (50.4, 50.9)])
asas = []
for sx in (-1, 1):
    a = caixa(f"biaAsa{sx}", (sx * 0.55, -0.02, 0.15), (0.9, 0.03, 0.5), "preto", 0.01, B["T"], (0, RAD(-25 * sx), 0)); asas.append(a)
    seco(a, [(46.6, 47.9)])
ps(B, 0, base=REPOUSO); vista(B, 0, "frente"); rosto(B, 0, "neutro")
# gancho + passo 1 · PRAÇA (0–15 s)
lugar(B, 0, (PRA - 1.2, 0.3, 0))
rosto(B, 0.4, "confuso"); ato(B, 0.6, ombroD=155, cotovD=95, pesc=-6)            # coça a cabeça
ato(B, 2.0, ombroD=5, cotovD=4, ombroE=-5, pesc=6); rosto(B, 3.0, "neutro")
ato(B, 4.3, ombroD=-100, cotovD=0, T=-2)                                          # "escolher": aponta as placas
rosto(B, 7.6, "surpresa"); ato(B, 7.8, ombroD=-130, cotovD=0)                     # TRIBUNAIS acende
rosto(B, 9.0, "sorriso"); ato(B, 9.0, ombroD=5, cotovD=4); ps(B, 10.9)
vista(B, 11.0, "costas"); andar(B, 11.1, 14.6, (PRA - 1.2, 0.3, 0), (PRA - 0.2, 7.5, 0), perfil=False)
# passo 2 · BIBLIOTECA (15–34.6 s)
lugar(B, 15.0, (BIB + 2.2, 0.5, 0)); vista(B, 15.0, "frente"); rosto(B, 15.0, "neutro"); ps(B, 15.0, base=REPOUSO)
ato(B, 16.2, ombroD=-35, cotovD=-60); rosto(B, 16.9, "surpresa")                  # segura o livro e olha a estante enorme
rosto(B, 18.6, "neutro"); ato(B, 20.2, ombroE=-120, cotovE=0); rosto(B, 20.4, "sorriso")   # aponta o núcleo
ato(B, 25.4, ombroE=-5, cotovE=-4)
vista(B, 27.4, "perfil"); rosto(B, 27.4, "sorriso"); andar(B, 27.5, 29.3, (BIB + 2.2, 0.5, 0), (BIB + 4.6, 0.5, 0))
ps(B, 29.4, base=REPOUSO_P); ato(B, 29.8, ombroD=-60, cotovD=-80, ombroE=-55, cotovE=-80)   # abraça o livro preferido
rosto(B, 31.9, "surpresa"); vista(B, 32.0, "perfil", esquerda=True); ato(B, 32.0, ombroD=0, cotovD=0, ombroE=0, cotovE=0, T=-6)
rosto(B, 32.8, "neutro"); andar(B, 32.9, 33.7, (BIB + 4.6, 0.5, 0), (BIB - 1.6, 0.5, 0), ciclo=0.6)
ps(B, 33.75, base=REPOUSO_P); ato(B, 33.9, ombroD=-95, cotovD=-20, ombroE=-80, cotovE=-30); rosto(B, 33.9, "sorriso")
# passo 3 · QUARTO (34.8–51 s)
lugar(B, 34.8, (QUA - 0.4, 0.5, 0)); vista(B, 34.8, "frente"); rosto(B, 34.8, "neutro"); ps(B, 34.8, base=REPOUSO)
ato(B, 36.0, ombroE=-100, cotovE=0, pesc=-4)
ato(B, 38.6, ombroE=-130, cotovE=0); rosto(B, 38.8, "sorriso"); ato(B, 41.0, ombroE=-5, cotovE=-4, ombroD=130, cotovD=0); rosto(B, 41.2, "confuso")
ato(B, 42.8, ombroD=150, ombroE=-150, cotovD=0, cotovE=0); rosto(B, 42.8, "surpresa")   # "seis horas!": braços pra cima, empolgada
ato(B, 44.6, ombroD=5, ombroE=-5, cotovD=4, cotovE=-4); rosto(B, 45.0, "vazio")
# morcego: de ponta-cabeça no varão (46.6–47.9)
lugar(B, 46.6, (QUA + 6.2, 1.36, 3.25 + 0.06), ry=math.pi); rosto(B, 46.6, "vazio"); ato(B, 46.7, ombroD=10, ombroE=-10)
lugar(B, 48.0, (QUA + 6.2, 1.2, 0)); ps(B, 48.0); rosto(B, 48.0, "surpresa")
# rotina real: senta à mesa e estuda 1h30 (48.4–51)
lugar(B, 49.4, (QUA - 2.3, 1.0, 0)); vista(B, 49.4, "perfil"); ps(B, 49.4, base=dict(REPOUSO_P, **SENTA_P), ombroD=-60, cotovD=-50)
rosto(B, 49.6, "neutro"); rosto(B, 50.4, "sorriso")
# passo 4 · TRILHO (51–70 s)
lugar(B, 51.0, (TRI - 4.6, 0.5, 0)); vista(B, 51.0, "frente"); rosto(B, 51.0, "neutro"); ps(B, 51.0, base=REPOUSO)
ato(B, 53.3, ombroE=-120, cotovE=0); rosto(B, 53.4, "sorriso"); ato(B, 55.5, ombroE=-5, cotovE=-4)
vista(B, 56.6, "perfil"); andar(B, 56.6, 57.4, (TRI - 4.6, 0.5, 0), (TRI - 2.2, 0.5, 0))
vista(B, 57.45, "perfil", esquerda=True); ps(B, 57.45, base=REPOUSO_P); ato(B, 57.7, ombroD=-70, cotovD=-60, pesc=8); rosto(B, 57.7, "neutro")   # lê a teoria
vista(B, 59.8, "perfil"); ato(B, 59.8, ombroD=0, cotovD=0, pesc=0); andar(B, 59.9, 61.0, (TRI - 2.2, 0.5, 0), (TRI - 0.6, 0.5, 0))
ps(B, 61.05, base=REPOUSO_P)
for k, t in enumerate((61.3, 61.7, 62.1, 62.5)): ato(B, t, ombroD=-55 - 10 * (k % 2), cotovD=-70 + 20 * (k % 2), pesc=10)   # resolve as questões
rosto(B, 62.8, "sorriso"); ato(B, 63.4, ombroD=0, cotovD=0, pesc=0)
vista(B, 63.5, "frente"); rosto(B, 64.2, "surpresa"); ato(B, 64.2, ombroE=-110, cotovE=0)
rosto(B, 68.0, "sorriso"); ato(B, 68.0, ombroD=150, ombroE=-150, cotovD=0, cotovE=0)
# passo 5 · SALA DE PROVA (70–85 s)
lugar(B, 70.0, (SAL - 4.4, 0.4, 0)); vista(B, 70.0, "frente"); rosto(B, 70.0, "neutro"); ps(B, 70.0, base=REPOUSO)
rosto(B, 74.8, "confuso"); ato(B, 75.0, ombroD=-40, cotovD=-90, ombroE=-30, cotovE=-90)        # mãos juntas, insegura
rosto(B, 77.5, "surpresa"); ato(B, 78.2, ombroD=5, cotovD=4, ombroE=-5, cotovE=-4)
vista(B, 78.6, "perfil"); rosto(B, 78.6, "neutro"); andar(B, 78.6, 80.3, (SAL - 4.4, 0.4, 0), (SAL - 0.45, 1.0, 0))
ps(B, 80.4, base=dict(REPOUSO_P, **SENTA_P), ombroD=-55, cotovD=-60)
for k, t in enumerate((81.0, 81.4, 81.8, 82.2, 82.6, 83.0, 83.4, 83.8)): ato(B, t, cotovD=-60 + 18 * (k % 2))
rosto(B, 83.0, "sorriso")
# fecho · DEGRAUS (85–89.4 s)
lugar(B, 85.0, (DEG - 3.9, 0.6, 0)); vista(B, 85.0, "perfil"); rosto(B, 85.0, "sorriso"); ps(B, 85.0, base=REPOUSO_P)
pos = (DEG - 3.9, 0.6, 0.0)
for i, (x, h) in enumerate(DEGRAU):
    t = 85.2 + i * 0.5
    key(B["raiz"], "location", F(t), pos); key(B["raiz"], "location", F(t + 0.2), ((pos[0] + x) / 2, 0.6, h + 0.25)); key(B["raiz"], "location", F(t + 0.4), (x, 0.6, h))
    ps(B, t, quadD=35, joelhoD=-50, quadE=-10, ombroD=-25, ombroE=20); ps(B, t + 0.4, quadD=0, joelhoD=0, quadE=0, ombroD=3, ombroE=-4)
    pos = (x, 0.6, h)
vista(B, 87.8, "frente"); ps(B, 87.8, base=REPOUSO); ato(B, 88.1, ombroD=155, ombroE=-155, cotovD=0, cotovE=0); rosto(B, 88.0, "sorriso")
aplicar(B, fim=FIM); respira(B, 0, FIM / 30, amp=0.010)

# ================================================================ chaves e render
def normaliza_chaves():
    da_bia = set([B["raiz"]] + list(B["raiz"].children_recursive))
    for o in bpy.data.objects:
        ad = o.animation_data
        if o in da_bia or not (ad and ad.action): continue
        for fc in _fcs(o):
            for k in fc.keyframe_points:
                k.interpolation = INTERP.get((o.name, fc.data_path, int(round(k.co.x))), "BEZIER")
normaliza_chaves()
for a in asas + [livro]:   # peças 3D presas à Bia: troca seca
    for fc in _fcs(a):
        for k in fc.keyframe_points: k.interpolation = "CONSTANT"
s.frame_start, s.frame_end = 1, FIM
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SAIDA, "cena_5passos.blend"))
lista = [] if QUADROS == "nenhum" else range(1, FIM + 1) if QUADROS == "todos" else [int(q) for q in QUADROS.split(",")]
for q in lista:
    s.frame_set(q); s.render.filepath = os.path.join(SAIDA, "q", f"f_{q:04d}.jpg"); bpy.ops.render.render(write_still=True)
print("OK", SAIDA)
