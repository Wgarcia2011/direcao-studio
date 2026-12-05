# Amostra sintética do estilo CIDADE DE BLOQUINHOS (conteúdo original, só para validar o visual).
# blender -b --factory-startup -P amostra.py -- <pasta_saida> [quadros: "1,45,90" | "todos"]
import bpy, os, sys, math
AQUI = os.path.dirname(os.path.abspath(__file__))
for f in ("mundo.py", "bloquinho.py"):
    exec(open(os.path.join(AQUI, f), encoding="utf-8").read())

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAIDA = argv[0] if argv else os.path.join(AQUI, "_amostra")
QUADROS = argv[1] if len(argv) > 1 else "1,40,75,100"
os.makedirs(SAIDA, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
s = preparar_render(fim=120)
luz_sol()

# ---- cenário: calçada de tijolo, rua, prédios pastel, árvores e nuvens low-poly
chao("grama", (80, 80), "grama")
piso_padrao("calcada", (0, 0, 0.01), (14, 6), "tijolo", "rejunte", "tijolo", 3.0)
caixa("rua", (0, -5.5, 0.0), (40, 5, 0.04), "asfalto", 0)
for x in range(-16, 18, 4): caixa(f"faixa{x}", (x, -5.5, 0.025), (1.8, 0.18, 0.01), "faixa", 0)
predio("predioA", (-5.5, 6, 0), 5, 3, 9, "verde_agua")
predio("predioB", (0.5, 7.5, 0), 6, 3, 12, "laranja", varanda=False)
predio("predioC", (6.5, 6, 0), 5, 3, 8, "creme")
caixa("muro", (0, 3.2, 0.5), (14, 0.3, 1.0), "vermelho", 0.02)
arvore("arv1", (-4.2, 2.4, 0), 1.3, 1); arvore("arv2", (4.6, 2.6, 0), 1.1, 2); arvore("arv3", (9, 3, 0), 1.4, 3)
nuvem("n1", (-6, 25, 14), 2.5, 4); nuvem("n2", (8, 28, 17), 3.0, 5)

# ---- placas-rótulo (o recurso central do estilo)
placa("pBanco", "BANCO", (0.5, 5.9, 5.2), 3.2, 0.8, "azul", "branco")
placa("pFiscal", "FISCAL", (1.25, 0.9, 2.3), 1.0, 0.32, "azul", "branco", haste=1.0)

# ---- personagens
heroi = Bloquinho("Heroi", (-1.0, 0.0, 0), rz=0, tipo="protagonista")
fiscal = Bloquinho("Fiscal", (1.55, 0.3, 0), rz=20, tipo="fiscal")
pilha_dinheiro("grana", (-0.55, -1.0, 0.0), 3, 2, 3)
mala("mala", (-0.1, -0.3, 0), rz=-15)

# ---- atuação: entra, mostra a grana, fiscal aponta, susto + tontura
heroi.neutro(1); heroi.rosto(1, "feliz")
heroi.andar(1, 30, (-3.5, 0.3, 0), (-1.0, 0.0, 0))
heroi.comemorar(34)
fiscal.neutro(1); fiscal.rosto(1, "normal")
fiscal.apontar(50, "D"); fiscal.rosto(50, "bravo"); fiscal.falar(52, 72)
heroi.neutro(60); heroi.rosto(62, "susto"); heroi.pose(62, tr=(8, 0, 0), omD=(-30, 55, 0), omE=(-30, -55, 0))
heroi.estrelas(80, 112)

# ---- câmera: plano médio frontal, levemente de cima, push-in lento + chicote no fim
cam, alvo = camera("Cam", (0.2, -5.0, 1.9), (0.2, 0.3, 1.25), 30)
empurra(cam, alvo, 1, 108, (0.2, -5.0, 1.9), (0.0, -4.3, 1.75), (0.2, 0.3, 1.25), (0.1, 0.3, 1.15))
chicote(alvo, 108, (7, 0, 0), 6)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SAIDA, "amostra.blend"))
lista = range(s.frame_start, s.frame_end + 1) if QUADROS == "todos" else [int(q) for q in QUADROS.split(",")]
for q in lista:
    s.frame_set(q); s.render.filepath = os.path.join(SAIDA, "q", f"f_{q:04d}.png")
    bpy.ops.render.render(write_still=True)
print("OK", SAIDA)
