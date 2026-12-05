# CIDADE CARTOON · amostra mínima (4 s): Bia 2D anda na calçada de blocos até o TRIBUNAIS e acena; fiscal 3D ao lado.
#   1) python personagem_bia.py   (gera as peças em $CARTOON_PROJETO)
#   2) blender -b --factory-startup -P amostra.py -- <saida>
import os, sys
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAIDA = argv[0] if argv else r"C:/Users/wagne/Videos/cidade_cartoon_trabalho/amostra"
os.makedirs(SAIDA, exist_ok=True)
__file__ = os.path.join(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P") + 1])), "mescla.py")
exec(open(__file__, encoding="utf-8").read())
s = iniciar(os.environ.get("CARTOON_PROJETO", r"C:/Users/wagne/Videos/cidade_cartoon_trabalho/cartoon"), fim=120)

BQ["chao"]("grama", (80, 60), "grama")
BQ["piso_padrao"]("calcada", (0, 0.6, 0.012), (16, 6), "tijolo", "rejunte", "tijolo", 3.0)
BQ["predio"]("tribunal", (2.5, 5.0, 0), 5, 3, 6, "creme")
iv(BQ["placa"]("pTrib", "TRIBUNAIS", (2.5, 3.4, 4.2), 3.0, 0.6, "azul", "branco"), [(2.4, None)])
BQ["arvore"]("arv", (-4.5, 2.5, 0), 1.2, 3)
BQ["Bloquinho"]("Fiscal", (3.2, 1.2, 0), -20, tipo="fiscal")

B = boneco("bia", (-3.0, 0.4, 0), ("frente", "perfil", "costas"))
vista(B, 0, "perfil"); rosto(B, 0, "neutro"); ps(B, 0, base=REPOUSO_P)
andar(B, 0.2, 2.2, (-3.0, 0.4, 0), (0.0, 0.4, 0))
vista(B, 2.3, "frente"); rosto(B, 2.4, "sorriso"); ps(B, F(2.3), base=REPOUSO); ato(B, 2.8, ombroD=150, cotovD=20)
aplicar(B, fim=120); respira(B, 0, 4)
cam, alvo = BQ["camera"]("Cam", (0, -6.0, 2.0), (0, 1.0, 1.6), 34)
BQ["chave"](cam, "location", 1, (0, -6.0, 2.0)); BQ["chave"](cam, "location", 120, (0.3, -5.4, 1.95))
normaliza_chaves([B])
for q in (20, 50, 100):
    s.frame_set(q); s.render.filepath = os.path.join(SAIDA, f"a_{q:03d}.jpg"); bpy.ops.render.render(write_still=True)
print("OK", SAIDA)
