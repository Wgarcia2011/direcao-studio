# Bonecos 2D em peças (recorte/cutout) com acabamento: contorno marrom grosso, sombra de célula,
# brilho de borda e textura leve. Gera PNGs + pecas.json (posição e pivô em px do "espaço do boneco").
# Espaço do boneco: tela 900x1300 px, pés em y=1250, centro x=450. 1 px = 0,002 m.
import json, math, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

SS = 2; CW, CH = 900, 1300; PAD = 200
OUT = os.environ.get("CARTOON_PECAS", "pecas")   # pasta das peças (fora do Git)
LINHA = (58, 34, 22); RNG = np.random.default_rng(3)

def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(c, k, alvo=(0, 0, 0)): return tuple(int(a + (b - a) * k) for a, b in zip(c, alvo))

class Tela:
    def __init__(s): s.rgba = np.zeros(((CH + PAD) * SS, CW * SS, 4), np.float32)
    def mascara(s, desenha):
        im = Image.new("L", (CW * SS, CH * SS), 0); d = ImageDraw.Draw(im)
        desenha(d, lambda v: v * SS); return np.pad(np.array(im) > 127, ((PAD * SS, 0), (0, 0)))
    def pinta(s, m, cor, a=1.0):
        c = np.array([*cor, 255], np.float32) / 255; c[3] *= a
        s.rgba[m] = s.rgba[m] * (1 - c[3]) + c * c[3] if a < 1 else c
    def forma(s, desenha, cor, linha=11, sombra=0.22, dir_luz=(-1, -1), brilho=0.18, grad=True, ruido=True, clip=None):
        m = s.mascara(desenha)
        if clip is not None: m &= clip
        if not m.any(): return m
        if linha:
            r = linha * SS; y, x = np.ogrid[-r:r + 1, -r:r + 1]
            s.pinta(ndimage.binary_dilation(m, structure=(x * x + y * y) <= r * r), LINHA)
        base = np.zeros(m.shape + (3,), np.float32) + np.array(cor, np.float32)
        if grad:   # degradê suave: mais claro em cima/esquerda
            ys, xs = np.nonzero(m); y0, y1 = ys.min(), ys.max() + 1; x0, x1 = xs.min(), xs.max() + 1
            gy = np.linspace(1.06, 0.9, y1 - y0)[:, None]; gx = np.linspace(1.03, 0.97, x1 - x0)[None, :]
            base[y0:y1, x0:x1] *= (gy * gx)[..., None]
        if sombra:  # célula de sombra: borda oposta à luz
            dx, dy = -dir_luz[0], -dir_luz[1]; k = max(int(0.16 * math.sqrt(m.sum()) ), 6)
            sh = m & ~np.roll(np.roll(m, -dy * k, 0), -dx * k, 1)
            base[sh] *= (1 - sombra)
        if brilho:
            k = max(int(0.05 * math.sqrt(m.sum())), 3)
            hl = m & ~np.roll(np.roll(m, -dir_luz[1] * k, 0), -dir_luz[0] * k, 1)
            base[hl] = base[hl] + (255 - base[hl]) * brilho
        if ruido: base *= (1 + RNG.normal(0, 0.018, m.shape))[..., None]
        s.rgba[m, :3] = np.clip(base[m], 0, 255) / 255; s.rgba[m, 3] = 1
        return m
    def linha(s, desenha, cor=LINHA):
        m = s.mascara(desenha); s.pinta(m, cor)
    def cola(s, png, cx, base_y, larg):
        im = Image.open(png).convert("RGBA"); im = im.crop(im.getbbox())
        h = int(im.height * larg / im.width); im = im.resize((int(larg * SS), int(h * SS)), Image.LANCZOS)
        a = np.array(im, np.float32) / 255; x0 = int((cx - larg / 2) * SS); y0 = int((base_y - h + PAD) * SS)
        reg = s.rgba[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]; al = a[..., 3:4]
        reg[..., :3] = reg[..., :3] * (1 - al) + a[..., :3] * al; reg[..., 3:4] = reg[..., 3:4] * (1 - al) + al
    def salva(s, nome, pivo, meta):
        im = Image.fromarray((np.clip(s.rgba, 0, 1) * 255).astype(np.uint8), "RGBA").resize((CW, CH + PAD), Image.LANCZOS)
        os.makedirs(OUT, exist_ok=True); bb = im.getbbox(); im = im.crop(bb); im.save(f"{OUT}/{nome}.png")
        meta[nome] = {"bbox": [bb[0], bb[1] - PAD, bb[2], bb[3] - PAD], "pivo": pivo}

def E(cx, cy, rx, ry): return lambda d, k: d.ellipse([k(cx - rx), k(cy - ry), k(cx + rx), k(cy + ry)], fill=255)
def P(pts): return lambda d, k: d.polygon([(k(x), k(y)) for x, y in pts], fill=255)
def R(x0, y0, x1, y1, r=0): return lambda d, k: d.rounded_rectangle([k(x0), k(y0), k(x1), k(y1)], radius=k(r), fill=255)
def L(pts, w): return lambda d, k: d.line([(k(x), k(y)) for x, y in pts], fill=255, width=int(k(w)), joint="curve")

PELE = hexc("F2C9A0")
def boneco(nome, camisa, calca, bota, chapeu, extra):
    meta = {}
    # cabeça (frente e costas)
    for lado in ("frente", "costas"):
        t = Tela()
        t.forma(E(450 - 158, 312, 26, 34), PELE, linha=9, sombra=0.25)          # orelhas
        t.forma(E(450 + 158, 312, 26, 34), PELE, linha=9, sombra=0.25)
        m = t.forma(E(450, 300, 165, 158), PELE, linha=12, sombra=0.2, brilho=0.22)
        if lado == "costas": t.forma(E(450, 250, 150, 90), mix(hexc("6B4128"), 0.0), linha=0, sombra=0.25, clip=m)  # cabelo atrás
        else:
            t.forma(E(450 - 92, 372, 30, 17), mix(PELE, 0.25, (230, 120, 110)), linha=0, sombra=0, brilho=0, grad=False, clip=m)
            t.forma(E(450 + 92, 372, 30, 17), mix(PELE, 0.25, (230, 120, 110)), linha=0, sombra=0, brilho=0, grad=False, clip=m)
        t.salva(f"{nome}_cabeca_{lado}", (450, 440), meta)
    t = Tela(); t.cola(f"{KIE}/{chapeu}.png", 450, 228, 440); t.salva(f"{nome}_chapeu", (450, 200), meta)
    # tronco (frente/costas)
    for lado in ("frente", "costas"):
        t = Tela()
        m = t.forma(E(450, 605, 122, 178), camisa, linha=12, sombra=0.24, brilho=0.15)
        extra(t, m, lado)
        t.forma(R(320, 730, 580, 768, 6), hexc("5A3420"), linha=0, sombra=0.25, brilho=0.1, clip=m)    # cinto
        if lado == "frente":
            t.forma(R(425, 724, 475, 774, 8), hexc("E0B24A"), linha=6, sombra=0.3, brilho=0.4)          # fivela
        t.salva(f"{nome}_tronco_{lado}", (450, 760), meta)
    # braços (pendurados; pivô no ombro)
    for lado, sx in (("E", -1), ("D", 1)):
        t = Tela(); ox = 450 + sx * 108
        t.forma(L([(ox, 470), (ox + sx * 30, 610), (ox + sx * 40, 735)], 21), camisa, linha=8, sombra=0.25, brilho=0.12)
        t.forma(E(ox + sx * 42, 765, 30, 32), hexc("F4F1EA"), linha=9, sombra=0.22, brilho=0.25)       # luva
        t.salva(f"{nome}_braco{lado}", (ox, 470), meta)
    # pernas (pivô no quadril)
    for lado, sx in (("E", -1), ("D", 1)):
        t = Tela(); ox = 450 + sx * 42
        t.forma(L([(ox, 740), (ox + sx * 4, 1000), (ox + sx * 2, 1205)], 30), calca, linha=9, sombra=0.25, brilho=0.1)
        t.forma(R(ox - 24, 1165, ox + 24, 1230, 10), bota, linha=9, sombra=0.25, brilho=0.2)                  # cano da bota
        t.forma(E(ox + sx * 30, 1232, 52, 22), bota, linha=9, sombra=0.28, brilho=0.22)                         # pé virado para fora
        t.forma(R(ox - 22 + sx * 8, 1180, ox + 22 + sx * 8, 1192, 4), mix(bota, 0.35, (255, 220, 160)), linha=0, sombra=0, brilho=0)  # costura
        t.salva(f"{nome}_perna{lado}", (ox, 740), meta)
    return meta

def extra_heroi(t, m, lado):
    if lado == "frente":
        t.forma(P([(372, 430), (528, 430), (450, 545)]), hexc("F2B632"), linha=8, sombra=0.25, brilho=0.25)   # lenço amarelo
        t.forma(E(450, 440, 20, 14), hexc("D99A1E"), linha=6, sombra=0.2)
        for x in (385, 515):                                                                                   # bolsos
            t.forma(R(x - 34, 560, x + 34, 615, 8), mix(hexc("C8312B"), 0.12), linha=6, sombra=0.2, clip=m)
            t.linha(L([(x - 28, 575), (x + 28, 575)], 4))
        for y in (600, 650, 700): t.forma(E(450, y, 7, 7), hexc("F4E3B8"), linha=3, sombra=0, brilho=0)
    else:
        t.forma(P([(372, 432), (528, 432), (450, 470)]), hexc("F2B632"), linha=8, sombra=0.25, brilho=0.25)
        t.linha(L([(345, 520), (450, 560), (555, 520)], 5), mix(hexc("C8312B"), 0.3))

def extra_rival(t, m, lado):
    if lado == "frente":
        t.forma(P([(395, 430), (505, 430), (480, 770), (420, 770)]), hexc("F3EEDF"), linha=6, sombra=0.15, clip=m)  # camisa branca
        for sx in (-1, 1):
            t.forma(P([(450 + sx * 55, 430), (450 + sx * 130, 470), (450 + sx * 128, 760), (450 + sx * 32, 770), (450 + sx * 40, 520)]),
                    hexc("2E7D6E"), linha=7, sombra=0.25, brilho=0.15, clip=m)                                         # colete
            t.forma(E(450 + sx * 75, 640, 6, 6), hexc("E0B24A"), linha=3, sombra=0)
        t.linha(L([(450, 445), (450, 560)], 5)); t.forma(E(450, 470, 16, 16), hexc("6FB7C7"), linha=5, sombra=0.2, brilho=0.4)  # bolo tie
    else:
        t.forma(E(450, 600, 118, 170), hexc("2E7D6E"), linha=0, sombra=0.25, brilho=0.1, clip=m)

def rostos(nome, tipo):
    meta = {}
    def olho(t, cx, cy, rx, ry, px=0, py=0, pr=17, palp=0.0):
        t.forma(E(cx, cy, rx, ry), (255, 255, 255), linha=6, sombra=0.08, brilho=0, grad=False, ruido=False)
        t.forma(E(cx + px, cy + py, pr, pr * 1.08), (30, 20, 18), linha=0, sombra=0, brilho=0, grad=False, ruido=False)
        t.forma(E(cx + px - pr * 0.35, cy + py - pr * 0.4, pr * 0.32, pr * 0.32), (255, 255, 255), linha=0, sombra=0, brilho=0, grad=False, ruido=False)
        if palp: t.forma(P([(cx - rx - 8, cy - ry - 8), (cx + rx + 8, cy - ry - 8), (cx + rx + 8, cy - ry + 2 * ry * palp), (cx - rx - 8, cy - ry + 2 * ry * palp)]),
                         PELE, linha=0, sombra=0.1, brilho=0, ruido=False); t.linha(L([(cx - rx - 4, cy - ry + 2 * ry * palp), (cx + rx + 4, cy - ry + 2 * ry * palp)], 6))
    def sob(t, a, b, w=13): t.linha(L([a, b], w), hexc("4A2A18"))
    def bigode(t, cx, cy, l=95, h=36, cor=hexc("9A948C")):
        for sx in (-1, 1):
            for k, (dx, dy, r) in enumerate([(0.18, -0.05, 0.34), (0.45, 0.0, 0.33), (0.72, 0.15, 0.27), (0.92, 0.38, 0.17)]):
                t.forma(E(cx + sx * l * dx, cy + h * dy, l * r * 0.62, h * r * 1.5), cor, linha=6, sombra=0.25, brilho=0.25)
    def nariz(t): t.linha(L([(442, 318), (452, 345), (440, 350)], 6), mix(PELE, 0.45))
    expr = {
        "neutro": dict(olhos=(28, 34, 4, 2, 17, 0.25), sobr=[((370, 225), (420, 222)), ((480, 222), (530, 225))], boca="reta"),
        "susto": dict(olhos=(38, 44, 0, -2, 10, 0), sobr=[((365, 205), (420, 195)), ((480, 195), (535, 205))], boca="o", suor=True),
        "malicia": dict(olhos=(30, 26, 8, 4, 16, 0.45), sobr=[((370, 238), (420, 228)), ((480, 220), (532, 205))], boca="sorriso"),
        "tonto": dict(olhos=None, sobr=[((370, 220), (420, 215)), ((480, 215), (530, 220))], boca="onda"),
    }
    for en, e in expr.items():
        t = Tela()
        if e["olhos"]:
            rx, ry, px, py, pr, palp = e["olhos"]
            olho(t, 397, 270, rx, ry, px, py, pr, palp); olho(t, 503, 270, rx, ry, px, py, pr, palp)
        else:
            for cx in (397, 503):
                pts = [(cx + math.cos(a) * a * 3.2, 270 + math.sin(a) * a * 3.2) for a in np.linspace(0, 4 * math.pi, 50)]
                t.linha(L(pts, 6))
        for a, b in e["sobr"]: sob(t, a, b)
        nariz(t)
        if tipo == "rival": bigode(t, 450, 372)
        else:
            for x, y in ((370, 335), (382, 348), (520, 335), (508, 348)): t.forma(E(x, y, 4, 4), hexc("C98A5E"), linha=0, sombra=0, brilho=0)  # sardas
        my = 400 if tipo == "rival" else 392
        if e["boca"] == "reta": t.linha(L([(425, my), (475, my)], 7))
        elif e["boca"] == "o": t.forma(E(450, my + 6, 18, 24), (90, 30, 30), linha=6, sombra=0, brilho=0)
        elif e["boca"] == "sorriso": t.linha(L([(415, my - 6), (440, my + 6), (470, my + 4), (490, my - 12)], 7))
        else: t.linha(L([(420, my), (435, my - 8), (450, my), (465, my - 8), (480, my)], 6))
        if e.get("suor"): t.forma(P([(560, 180), (578, 222), (542, 222)]), hexc("8FD3F5"), linha=5, sombra=0.1, brilho=0.4); t.forma(E(560, 225, 18, 18), hexc("8FD3F5"), linha=5, sombra=0.1, brilho=0.4)
        if tipo == "rival" and en != "susto": t.linha(L([(470, 398), (540, 420)], 6), hexc("D9B98C"))   # palito
        t.salva(f"{nome}_rosto_{en}", (450, 440), meta)
    return meta

if __name__ == "__main__":
    meta = {}
    meta.update(boneco("heroi", hexc("C8312B"), hexc("3B4A6B"), hexc("6B3A1F"), "chapeu_heroi", extra_heroi))
    meta.update(boneco("rival", hexc("F3EEDF"), hexc("4B3A2E"), hexc("3A2418"), "chapeu_rival", extra_rival))
    meta.update(rostos("heroi", "heroi")); meta.update(rostos("rival", "rival"))
    # coldre e revólver
    t = Tela(); t.forma(P([(338, 745), (388, 745), (394, 875), (362, 895), (334, 865)]), hexc("7A4A26"), linha=9, sombra=0.25, brilho=0.2)
    t.forma(R(344, 708, 376, 755, 6), hexc("9A5A30"), linha=8, sombra=0.2, brilho=0.25); t.salva("heroi_coldre", (450, 760), meta)
    im = Image.open(f"{KIE}/revolver.png").convert("RGBA"); im = im.crop(im.getbbox()); im.save(f"{OUT}/revolver.png")
    meta["revolver"] = {"bbox": [0, 0, im.width, im.height], "pivo": [int(im.width * 0.22), int(im.height * 0.8)]}
    json.dump(meta, open(f"{OUT}/pecas.json", "w"), indent=1)
    # folha de conferência: boneco montado de frente
    for n in ("heroi", "rival"):
        S = Image.new("RGBA", (CW, CH + PAD), (215, 200, 170, 255))
        ordem = [f"{n}_pernaE", f"{n}_pernaD", f"{n}_bracoE", f"{n}_tronco_frente"] + ([f"{n}_coldre"] if n == "heroi" else []) + [f"{n}_bracoD", f"{n}_cabeca_frente", f"{n}_rosto_neutro", f"{n}_chapeu"]
        for p in ordem:
            b = meta[p]["bbox"]; S.alpha_composite(Image.open(f"{OUT}/{p}.png"), (b[0], b[1] + PAD))
        S.save(f"{OUT}/_montado_{n}.png")
    print("ok", len(meta))
