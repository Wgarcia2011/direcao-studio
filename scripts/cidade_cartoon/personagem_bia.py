# Personagem de exemplo do template CIDADE CARTOON: Bia, a concurseira (peças 2D do CARTOON 2,5D ARTICULADO).
# Saída: $CARTOON_PROJETO/pecas/*.png + pecas.json + _folha.jpg (e kie_rec/sombra.png, sem Kie).  Rodar: python personagem_bia.py
import os, sys, json
W = os.environ.get("CARTOON_PROJETO", r"C:/Users/wagne/Videos/cidade_cartoon_trabalho/cartoon").replace("\\", "/")
os.environ["CARTOON_PECAS"] = W + "/pecas"; os.makedirs(W + "/pecas", exist_ok=True); os.makedirs(W + "/kie_rec", exist_ok=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cartoon_25d"))
from PIL import Image, ImageDraw, ImageFilter
import pecas_base as pb
from personagens import Tela, E, P, R, L, hexc, mix
LN = (20, 20, 20); pb.pg.LINHA = LN; Tela.linha = lambda s, d, cor=LN: s.pinta(s.mascara(d), cor)
U, J, META = pb.U, pb.J, pb.META
OUT = os.environ["CARTOON_PECAS"]
CAB, LACO, ROXO, AM = hexc("3B2416"), hexc("E63323"), hexc("6C4BC4"), hexc("FFC928")

def cabeca_frente(n, c):
    t = Tela()
    t.forma(U(E(450, 290, 178, 170)), CAB, linha=12, sombra=0.25)                                   # cabelo atrás
    t.forma(E(640, 300, 52, 95), CAB, linha=11, sombra=0.25)                                         # rabo de cavalo
    t.forma(E(600, 250, 22, 22), LACO, linha=7, sombra=0.2, brilho=0.3)
    for sx in (-1, 1): t.forma(E(450 + sx * 160, 315, 26, 34), c["pele"], linha=9, sombra=0.25)
    m = t.forma(E(450, 300, 160, 154), c["pele"], linha=12, sombra=0.2, brilho=0.22)
    for sx in (-1, 1): t.forma(E(450 + sx * 92, 372, 28, 16), mix(c["pele"], 0.28, (230, 110, 110)), linha=0, sombra=0, brilho=0, grad=False, clip=m)
    t.forma(P([(286, 310), (296, 176), (380, 132), (470, 124), (560, 140), (612, 200), (618, 310), (590, 210), (500, 168), (450, 200), (400, 166), (318, 214)]), CAB, linha=0, sombra=0.25, brilho=0.18, clip=m)
    t.linha(U(L([(318, 214), (400, 166), (450, 200)], 6), L([(450, 200), (500, 168), (590, 210)], 6)))
    t.salva(f"{n}_cabeca_frente", (450, 440), META)

def cabeca_perfil(n, c):
    t = Tela()
    t.forma(U(E(420, 300, 175, 165), R(290, 300, 520, 420, 60)), CAB, linha=12, sombra=0.25)
    t.forma(P([(300, 230), (250, 260), (215, 360), (230, 430), (270, 380), (300, 300)]), CAB, linha=10, sombra=0.25, brilho=0.15)
    t.forma(E(300, 238, 20, 20), LACO, linha=7, sombra=0.2, brilho=0.3)
    t.forma(E(640, 330, 22, 22), c["pele"], linha=9, sombra=0.2, brilho=0.2)
    m = t.forma(E(470, 300, 158, 154), c["pele"], linha=12, sombra=0.2, brilho=0.22)
    t.forma(E(560, 372, 26, 15), mix(c["pele"], 0.28, (230, 110, 110)), linha=0, sombra=0, brilho=0, grad=False, clip=m)
    t.forma(P([(300, 320), (320, 180), (400, 138), (500, 128), (585, 150), (622, 190), (560, 168), (500, 182), (450, 260), (400, 330)]), CAB, linha=0, sombra=0.25, brilho=0.18, clip=m)
    t.linha(L([(622, 190), (560, 168), (500, 182), (450, 260)], 6))
    t.salva(f"{n}_cabeca_perfil", (450, 440), META)

def cabeca_costas(n, c):
    t = Tela()
    for sx in (-1, 1): t.forma(E(450 + sx * 160, 315, 26, 34), c["pele"], linha=9, sombra=0.25)
    t.forma(E(450, 300, 160, 154), c["pele"], linha=12, sombra=0.2)
    t.forma(U(E(450, 285, 168, 160)), CAB, linha=12, sombra=0.25, brilho=0.2)
    t.forma(E(450, 330, 50, 110), CAB, linha=10, sombra=0.25); t.forma(E(450, 230, 22, 22), LACO, linha=7, sombra=0.2)
    t.salva(f"{n}_cabeca_costas", (450, 440), META)

def extra_bia(t, m, v, cx, rx):   # moletom roxo com capuz e cordões, mochila amarela nas costas
    if v == "frente":
        t.forma(P([(380, 436), (450, 500), (520, 436), (548, 462), (450, 540), (352, 462)]), mix(ROXO, 0.15), linha=7, sombra=0.2, brilho=0.2)
        for sx in (-1, 1): t.linha(L([(450 + sx * 22, 500), (450 + sx * 26, 590)], 5), (245, 245, 245))
        t.forma(R(380, 690, 520, 750, 10), mix(ROXO, 0.12), linha=6, sombra=0.2, clip=m)              # bolso canguru
        for sx in (-1, 1): t.linha(L([(450 + sx * 78, 440), (450 + sx * 88, 760)], 12), mix(AM, 0.3))   # alças
    elif v == "perfil":
        t.forma(E(cx - rx * 0.85, 470, 52, 44), mix(ROXO, 0.15), linha=8, sombra=0.22)
        t.forma(R(cx - rx - 70, 480, cx - rx + 10, 740, 30), AM, linha=9, sombra=0.25, brilho=0.2)      # mochila
        t.linha(L([(cx + 8, 445), (cx + 22, 760)], 12), mix(AM, 0.35))
    else:
        t.forma(R(320, 470, 580, 760, 40), AM, linha=10, sombra=0.25, brilho=0.2)

BIA = dict(estilo="menina", pele=hexc("E8B48C"), cabelo=CAB, roupa=ROXO, manga=ROXO, manga2=ROXO, punho=mix(ROXO, 0.25),
           calca=hexc("2F4E8C"), sapato=hexc("F4F4F0"), meia=None, braco_w=40, perna_w=44, tronco_rx=108, extra=extra_bia,
           vistas=("frente", "perfil", "costas"), boca_y=392)

if __name__ == "__main__":
    n = "bia"; c = BIA
    pb.membros(n, c); cabeca_frente(n, c); cabeca_perfil(n, c); cabeca_costas(n, c)
    for v in c["vistas"]: pb.tronco(n, c, v)
    cb = dict(c, estilo="nina")   # cílios e olhos de menina do pecas_base
    pb.rostos(n, cb, "frente"); pb.rostos(n, cb, "perfil")
    json.dump({"juntas": J, "pecas": META}, open(f"{OUT}/pecas.json", "w"), indent=1)
    # rig.py exige kie_rec/tamanhos.json e sombra.png (sem Kie: só a sombra de contato, feita aqui)
    s = Image.new("RGBA", (512, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(s); d.ellipse((16, 16, 496, 112), fill=(0, 0, 0, 120))
    s.filter(ImageFilter.GaussianBlur(14)).save(W + "/kie_rec/sombra.png")
    json.dump({"sombra": [512, 128]}, open(W + "/kie_rec/tamanhos.json", "w"))
    S = Image.new("RGBA", (900 * 4, 1500), (235, 228, 210, 255))
    def cola(nome, ox, dx=0, dy=0):
        b = META[nome]["bbox"]; S.alpha_composite(Image.open(f"{OUT}/{nome}.png"), (ox + b[0] + dx, b[1] + 200 + dy))
    for i, (v, rosto) in enumerate([("frente", "neutro"), ("frente", "sorriso"), ("perfil", "fala"), ("costas", None)]):
        ox = i * 900; sx = (92, -92) if v != "perfil" else (0, 0); hx = (38, -38) if v != "perfil" else (6, -6)
        for k, s_ in enumerate((sx[1], sx[0])):
            cola(f"{n}_coxa", ox, hx[k]); cola(f"{n}_canela", ox, hx[k]); cola(f"{n}_pe_{'perfil' if v == 'perfil' else 'frente'}", ox, hx[k])
        cola(f"{n}_bsup", ox, sx[1]); cola(f"{n}_bant", ox, sx[1]); cola(f"{n}_mao", ox, sx[1])
        cola(f"{n}_tronco_{v}", ox); cola(f"{n}_bsup", ox, sx[0]); cola(f"{n}_bant", ox, sx[0]); cola(f"{n}_punho", ox, sx[0])
        cola(f"{n}_cabeca_{v}", ox)
        if rosto: cola(f"{n}_rosto_{v}_{rosto}", ox)
    S.convert("RGB").resize((S.width // 3, S.height // 3)).save(f"{OUT}/_folha.jpg", quality=88)
    print("ok", len(META))
