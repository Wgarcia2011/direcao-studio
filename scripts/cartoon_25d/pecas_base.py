# Bonecos 2D ARTICULADOS (recorte em peças): ombro→cotovelo→punho, quadril→joelho→tornozelo, cabeça e rostos
# trocáveis, vistas frente / perfil (olhando p/ direita) / costas. Mesmo acabamento do teste-cartoon
# (contorno grosso, sombra de célula, brilho de borda, ruído). Gera pecas/*.png + pecas.json.
# Base do template CARTOON 2,5D ARTICULADO: membros(), cabeças, troncos e rostos genéricos; CHAR traz 3 bonecos de exemplo.
# Saída: $CARTOON_PECAS (padrão ./pecas). Uso: python pecas_base.py  → peças de exemplo + _folha.jpg
# Espaço do boneco: 900x1300 px, pés em y=1250, centro x=450; 1 px = 0,002 m.
import sys, json, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import personagens as pg
from personagens import Tela, E, P, R, L, hexc, mix
OUT = pg.OUT
LN = (24, 28, 48)                # contorno azul-marinho (combina com a noite)
pg.LINHA = LN
Tela.linha = lambda s, d, cor=LN: s.pinta(s.mascara(d), cor)
META = {}

def U(*fs):
    return lambda d, k: [f(d, k) for f in fs]
def tubo(a, b, w):   # segmento com pontas redondas
    return U(L([a, b], w), E(a[0], a[1], w / 2, w / 2), E(b[0], b[1], w / 2, w / 2))

# juntas no espaço local de cada peça (todas desenhadas em x=450)
J = dict(ombro=470, cotovelo=625, punho=752, quadril=765, joelho=1000, tornozelo=1200)

def membros(n, c):
    t = Tela(); t.forma(tubo((450, J["ombro"]), (450, J["cotovelo"]), c["braco_w"]), c["manga"], linha=8, sombra=0.25, brilho=0.12)
    t.salva(f"{n}_bsup", (450, J["ombro"]), META)
    t = Tela(); t.forma(tubo((450, J["cotovelo"]), (450, J["punho"] - 8), c["braco_w"] * 0.92), c["manga2"], linha=8, sombra=0.25, brilho=0.12)
    if c.get("punho"): t.forma(R(450 - c["braco_w"] * 0.62, J["punho"] - 34, 450 + c["braco_w"] * 0.62, J["punho"] - 8, 6), c["punho"], linha=6, sombra=0.2, brilho=0.2)
    t.salva(f"{n}_bant", (450, J["cotovelo"]), META)
    # mãos: aberta (luva-mitene com polegar) e punho fechado
    t = Tela(); t.forma(E(470, J["punho"] + 10, 15, 13), c["pele"], linha=7, sombra=0.2)
    t.forma(E(450, J["punho"] + 28, 27, 32), c["pele"], linha=8, sombra=0.22, brilho=0.2); t.salva(f"{n}_mao", (450, J["punho"]), META)
    t = Tela(); t.forma(E(450, J["punho"] + 22, 25, 24), c["pele"], linha=8, sombra=0.25, brilho=0.2)
    t.linha(L([(434, J["punho"] + 18), (462, J["punho"] + 18)], 4), mix(c["pele"], 0.45)); t.salva(f"{n}_punho", (450, J["punho"]), META)
    # pernas
    t = Tela(); t.forma(tubo((450, J["quadril"]), (450, J["joelho"]), c["perna_w"]), c["calca"], linha=8, sombra=0.25, brilho=0.1)
    t.salva(f"{n}_coxa", (450, J["quadril"]), META)
    t = Tela(); t.forma(tubo((450, J["joelho"]), (450, J["tornozelo"]), c["perna_w"] * 0.9), c["calca"], linha=8, sombra=0.25, brilho=0.1)
    if c.get("meia"): t.forma(R(450 - 15, J["tornozelo"] - 30, 450 + 15, J["tornozelo"] + 5, 6), c["meia"], linha=6, sombra=0.2)
    t.salva(f"{n}_canela", (450, J["joelho"]), META)
    tz = J["tornozelo"]
    t = Tela(); t.forma(U(E(478, tz + 30, 50, 22), R(440, tz + 4, 500, tz + 40, 14)), c["sapato"], linha=8, sombra=0.25, brilho=0.25)
    t.forma(R(434, tz + 42, 530, tz + 52, 5), mix(c["sapato"], 0.55, (255, 255, 255)), linha=5, sombra=0, brilho=0)   # sola
    t.salva(f"{n}_pe_perfil", (450, tz), META)
    t = Tela(); t.forma(U(E(450, tz + 30, 34, 22), R(428, tz + 2, 472, tz + 36, 14)), c["sapato"], linha=8, sombra=0.25, brilho=0.25)
    t.forma(R(418, tz + 44, 482, tz + 53, 5), mix(c["sapato"], 0.55, (255, 255, 255)), linha=5, sombra=0, brilho=0)
    t.salva(f"{n}_pe_frente", (450, tz), META)

# ---------- cabeças ----------
def cabeca_frente(n, c):
    t = Tela(); cab = c["cabelo"]
    if c["estilo"] == "nina":
        t.forma(E(450, 118, 62, 52), cab, linha=11, sombra=0.25)                                       # coque
        t.forma(U(E(450, 300, 182, 168), R(275, 300, 625, 445, 60)), cab, linha=12, sombra=0.25)        # cabelo atrás (chanel)
    if c["estilo"] in ("balconista", "velho"):
        for sx in (-1, 1): t.forma(E(450 + sx * 160, 315, 26, 34), c["pele"], linha=9, sombra=0.25)
    m = t.forma(E(450, 300, 160, 154), c["pele"], linha=12, sombra=0.2, brilho=0.22)
    for sx in (-1, 1): t.forma(E(450 + sx * 92, 372, 28, 16), mix(c["pele"], 0.28, (230, 110, 110)), linha=0, sombra=0, brilho=0, grad=False, clip=m)
    if c["estilo"] == "nina":
        t.forma(P([(285, 300), (300, 170), (380, 132), (470, 124), (560, 140), (610, 200), (618, 300), (590, 200), (510, 160), (455, 178), (410, 158), (320, 195)]), cab, linha=0, sombra=0.25, brilho=0.18, clip=m)
        t.linha(U(L([(320, 195), (410, 158), (455, 178)], 6), L([(455, 178), (510, 160), (590, 200)], 6)))
    elif c["estilo"] == "balconista":
        for sx in (-1, 1): t.forma(E(450 + sx * 150, 250, 40, 55), cab, linha=9, sombra=0.25, brilho=0.2)
        t.linha(L([(395, 170), (430, 160)], 5), mix(c["pele"], 0.35)); t.linha(L([(470, 160), (505, 172)], 5), mix(c["pele"], 0.35))
    elif c["estilo"] == "velho":
        for sx in (-1, 1): t.forma(E(450 + sx * 148, 250, 42, 62), cab, linha=9, sombra=0.2, brilho=0.25)
        t.forma(U(E(420, 150, 40, 26), E(470, 142, 36, 24)), cab, linha=8, sombra=0.2, brilho=0.25)
        t.forma(U(E(450, 405, 125, 72), E(380, 360, 50, 50), E(520, 360, 50, 50), E(450, 470, 60, 40)), cab, linha=9, sombra=0.22, brilho=0.25)   # barba
    t.salva(f"{n}_cabeca_frente", (450, 440), META)

def cabeca_perfil(n, c):
    t = Tela(); cab = c["cabelo"]
    if c["estilo"] == "nina":
        t.forma(E(330, 150, 60, 52), cab, linha=11, sombra=0.25)
        t.forma(U(E(420, 300, 175, 165), R(290, 300, 560, 445, 60)), cab, linha=12, sombra=0.25)
    t.forma(E(640, 330, 22, 22), c["pele"], linha=9, sombra=0.2, brilho=0.2)                       # nariz
    m = t.forma(E(470, 300, 158, 154), c["pele"], linha=12, sombra=0.2, brilho=0.22)
    t.forma(E(560, 372, 26, 15), mix(c["pele"], 0.28, (230, 110, 110)), linha=0, sombra=0, brilho=0, grad=False, clip=m)
    if c["estilo"] == "nina":
        t.forma(P([(300, 320), (320, 180), (400, 138), (500, 128), (585, 150), (622, 190), (560, 168), (500, 182), (450, 260), (400, 330)]), cab, linha=0, sombra=0.25, brilho=0.18, clip=m)
        t.linha(L([(622, 190), (560, 168), (500, 182), (450, 260)], 6))
    else:
        t.forma(E(395, 315, 26, 34), c["pele"], linha=9, sombra=0.25)                              # orelha
        t.forma(E(355, 270, 50, 70), cab, linha=9, sombra=0.25, brilho=0.2, clip=m)
        if c["estilo"] == "velho": t.forma(U(E(520, 410, 100, 70), E(450, 370, 50, 60)), cab, linha=9, sombra=0.22, brilho=0.25)
    t.salva(f"{n}_cabeca_perfil", (450, 440), META)

def cabeca_costas(n, c):
    t = Tela(); cab = c["cabelo"]
    for sx in (-1, 1): t.forma(E(450 + sx * 160, 315, 26, 34), c["pele"], linha=9, sombra=0.25)
    t.forma(E(450, 300, 160, 154), c["pele"], linha=12, sombra=0.2)
    if c["estilo"] == "nina":
        t.forma(U(E(450, 290, 182, 168), R(275, 300, 625, 445, 60)), cab, linha=12, sombra=0.25, brilho=0.2)
        t.forma(E(450, 118, 62, 52), cab, linha=11, sombra=0.25, brilho=0.2)
    t.salva(f"{n}_cabeca_costas", (450, 440), META)

# ---------- troncos ----------
def tronco(n, c, vista):
    t = Tela(); rx = c["tronco_rx"] * (0.72 if vista == "perfil" else 1)
    cx = 450 if vista != "perfil" else 455
    m = t.forma(U(E(cx, 615, rx, 180), R(cx - rx * 0.9, 640, cx + rx * 0.9, 800, 40)), c["roupa"], linha=12, sombra=0.24, brilho=0.15)
    c["extra"](t, m, vista, cx, rx)
    t.salva(f"{n}_tronco_{vista}", (450, J["quadril"]), META)

def extra_nina(t, m, v, cx, rx):
    am = hexc("C98F1C")
    if v == "frente":
        t.forma(P([(370, 438), (450, 520), (530, 438), (560, 470), (450, 560), (340, 470)]), mix(hexc("E8B33A"), 0.12), linha=7, sombra=0.2, brilho=0.2)   # gola
        t.linha(L([(450, 540), (450, 790)], 5), am)
        for y in (585, 650, 715): t.forma(R(462, y - 9, 492, y + 9, 5), hexc("6B4A22"), linha=4, sombra=0, brilho=0)
        for sx in (-1, 1): t.forma(R(450 + sx * 70 - 34, 690, 450 + sx * 70 + 34, 745, 8), mix(hexc("E8B33A"), 0.1), linha=6, sombra=0.2, clip=m)
    elif v == "perfil":
        t.forma(E(cx - rx * 0.85, 470, 55, 45), mix(hexc("E8B33A"), 0.1), linha=8, sombra=0.22)     # capuz
        t.forma(R(cx - 10, 690, cx + 55, 745, 8), mix(hexc("E8B33A"), 0.1), linha=6, sombra=0.2, clip=m)
    else:
        t.forma(U(E(450, 470, 120, 70)), mix(hexc("E8B33A"), 0.12), linha=8, sombra=0.25, brilho=0.15)   # capuz nas costas
        t.linha(L([(450, 540), (450, 790)], 5), am)

def extra_balc(t, m, v, cx, rx):
    if v == "frente":
        t.forma(P([(395, 432), (505, 432), (485, 800), (415, 800)]), hexc("EDEBE4"), linha=6, sombra=0.15, clip=m)
        for sx in (-1, 1):
            t.forma(P([(450 + sx * 50, 432), (450 + sx * 125, 470), (450 + sx * 122, 800), (450 + sx * 28, 800), (450 + sx * 38, 530)]), hexc("5B3A78"), linha=7, sombra=0.25, brilho=0.15, clip=m)
            t.forma(E(450 + sx * 70, 650, 6, 6), hexc("E0B24A"), linha=3, sombra=0)
        t.forma(U(P([(410, 445), (450, 465), (410, 485)]), P([(490, 445), (450, 465), (490, 485)])), hexc("2E8A86"), linha=5, sombra=0.2, brilho=0.3)   # gravata borboleta
    elif v == "perfil":
        t.forma(P([(cx + 10, 432), (cx + rx, 470), (cx + rx, 800), (cx - rx, 800), (cx - rx, 470)]), hexc("5B3A78"), linha=0, sombra=0.25, brilho=0.15, clip=m)
        t.forma(P([(cx + rx * 0.4, 432), (cx + rx, 470), (cx + rx * 0.9, 560)]), hexc("EDEBE4"), linha=5, sombra=0.15, clip=m)

def extra_velho(t, m, v, cx, rx):
    if v == "frente":
        t.forma(P([(400, 432), (500, 432), (470, 560), (430, 560)]), hexc("C9D3DC"), linha=6, sombra=0.15, clip=m)   # camisa
        for sx in (-1, 1): t.forma(P([(450 + sx * 20, 560), (450 + sx * 55, 432), (450 + sx * 75, 445), (450 + sx * 30, 600)]), mix(hexc("7A5A3C"), 0.15), linha=6, sombra=0.2, clip=m)
        t.linha(L([(450, 560), (450, 800)], 5), mix(hexc("7A5A3C"), 0.4))
        for y in (610, 670, 730): t.forma(E(462, y, 8, 8), hexc("D8C59A"), linha=3, sombra=0, brilho=0)
        t.forma(R(500, 680, 560, 740, 8), mix(hexc("7A5A3C"), 0.12), linha=6, sombra=0.2, clip=m)                      # bolso
    elif v == "perfil":
        t.forma(R(cx, 680, cx + 55, 740, 8), mix(hexc("7A5A3C"), 0.12), linha=6, sombra=0.2, clip=m)

# ---------- rostos ----------
def rostos(n, c, vista):
    pele = c["pele"]; boca_y = c.get("boca_y", 392)
    def olho(t, cx, cy, rx, ry, px=0, py=0, pr=16, palp=0.0):
        t.forma(E(cx, cy, rx, ry), (255, 255, 255), linha=6, sombra=0.08, brilho=0, grad=False, ruido=False)
        t.forma(E(cx + px, cy + py, pr, pr * 1.08), (24, 22, 30), linha=0, sombra=0, brilho=0, grad=False, ruido=False)
        t.forma(E(cx + px - pr * 0.35, cy + py - pr * 0.4, pr * 0.32, pr * 0.32), (255, 255, 255), linha=0, sombra=0, brilho=0, grad=False, ruido=False)
        if palp:
            yb = cy - ry + 2 * ry * palp
            t.forma(P([(cx - rx - 8, cy - ry - 8), (cx + rx + 8, cy - ry - 8), (cx + rx + 8, yb), (cx - rx - 8, yb)]), pele, linha=0, sombra=0.1, brilho=0, ruido=False)
            t.linha(L([(cx - rx - 4, yb), (cx + rx + 4, yb)], 6))
        if c["estilo"] == "nina":   # cílio sempre para fora do rosto
            d_ = 1 if cx > 450 else -1; t.linha(L([(cx + d_ * rx * 0.5, cy - ry + 2), (cx + d_ * (rx + 12), cy - ry - 10)], 5))
    def fechado(t, cx, cy, feliz=False):
        if feliz: t.linha(L([(cx - 24, cy + 6), (cx, cy - 12), (cx + 24, cy + 6)], 7))
        else: t.linha(L([(cx - 24, cy), (cx, cy + 10), (cx + 24, cy)], 7))
    def sob(t, a, b, w=10): t.linha(L([a, b], w), mix(c["cabelo"], 0.35))
    def lente(t, cx, cy):
        t.pinta(t.mascara(E(cx, cy, 44, 44)), (120, 240, 255), 0.33)
        t.linha(U(L([(cx - 44, cy), (cx - 43, cy - 8)], 2)), LN)
        m = t.mascara(E(cx, cy, 48, 48)) & ~t.mascara(E(cx, cy, 41, 41)); t.pinta(m, hexc("B58A3A"))
    if vista == "frente":
        OX = (397, 503); OY = 272
        expr = {
          "neutro": dict(o=(26, 32, 2, 3, 16, 0.0), s=[((370, 222), (420, 214)), ((480, 214), (530, 222))], b="reta"),
          "piscar": dict(o="fechado", s=[((370, 232), (420, 228)), ((480, 228), (530, 232))], b="reta"),
          "triste": dict(o=(26, 30, 0, 6, 15, 0.12), s=[((372, 226), (420, 200)), ((480, 200), (528, 226))], b="triste"),
          "surpresa": dict(o=(34, 40, 0, 0, 12, 0), s=[((368, 205), (420, 196)), ((480, 196), (532, 205))], b="o"),
          "choro": dict(o="fechado", s=[((372, 222), (420, 206)), ((480, 206), (528, 222))], b="onda", lagrima=True),
          "sorriso": dict(o="feliz", s=[((370, 222), (420, 216)), ((480, 216), (530, 222))], b="sorriso"),
          "fala": dict(o=(26, 32, 2, 3, 16, 0.0), s=[((370, 226), (420, 222)), ((480, 222), (530, 226))], b="aberta"),
          "confuso": dict(o=(26, 32, -6, 2, 15, 0.15), s=[((370, 230), (420, 230)), ((480, 210), (530, 200))], b="torta"),
          "vazio": dict(o=(26, 30, 0, 4, 9, 0.42), s=[((370, 232), (420, 232)), ((480, 232), (530, 232))], b="reta"),
          "fala_triste": dict(o=(26, 30, 0, 6, 15, 0.12), s=[((372, 226), (420, 200)), ((480, 200), (528, 226))], b="aberta"),
        }
        for en, e in expr.items():
            t = Tela()
            for cx in OX:
                if e["o"] == "fechado": fechado(t, cx, OY)
                elif e["o"] == "feliz": fechado(t, cx, OY, True)
                else: olho(t, cx, OY, *e["o"])
            for a, b in e["s"]: sob(t, (a[0], a[1] - 14), (b[0], b[1] - 14))
            t.linha(L([(444, 318), (454, 345), (442, 350)], 6), mix(pele, 0.45))
            by = boca_y
            if e["b"] == "reta": t.linha(L([(428, by), (472, by)], 7))
            elif e["b"] == "triste": t.linha(L([(425, by + 8), (450, by - 2), (475, by + 8)], 7))
            elif e["b"] == "o": t.forma(E(450, by + 6, 17, 22), (90, 30, 40), linha=6, sombra=0, brilho=0)
            elif e["b"] == "onda": t.linha(L([(420, by + 4), (435, by - 4), (450, by + 4), (465, by - 4), (480, by + 4)], 6))
            elif e["b"] == "sorriso": t.linha(L([(420, by - 6), (450, by + 10), (480, by - 6)], 7))
            elif e["b"] == "aberta": t.forma(U(E(450, by + 4, 22, 13)), (90, 30, 40), linha=6, sombra=0, brilho=0)
            elif e["b"] == "torta": t.linha(L([(425, by + 2), (450, by - 4), (478, by + 6)], 7))
            if e.get("lagrima"):
                for cx in OX: t.forma(U(P([(cx + 4, OY + 18), (cx + 18, OY + 58), (cx - 10, OY + 58)]), E(cx + 4, OY + 62, 15, 15)), hexc("8FD3F5"), linha=5, sombra=0.1, brilho=0.4)
            if c["estilo"] == "balconista":
                for cx in OX: lente(t, cx, OY)
                t.linha(L([(441, OY - 4), (459, OY - 4)], 6), hexc("B58A3A"))
            t.salva(f"{n}_rosto_frente_{en}", (450, 440), META)
    else:
        ox, oy = 555, 272
        expr = {"neutro": ((22, 30, 6, 3, 15, 0.0), "reta"), "piscar": ("fechado", "reta"), "triste": ((22, 28, 4, 6, 14, 0.3), "triste"),
                "surpresa": ((28, 36, 4, 0, 11, 0), "o"), "fala": ((22, 30, 6, 3, 15, 0.0), "aberta"), "sorriso": ("feliz", "sorriso")}
        for en, (o, b) in expr.items():
            t = Tela()
            if o == "fechado": fechado(t, ox, oy)
            elif o == "feliz": fechado(t, ox, oy, True)
            else: olho(t, ox, oy, *o)
            sob(t, (525, 225 if en != "triste" else 218), (585, 228 if en != "triste" else 236))
            by = boca_y; mx_ = 585
            if b == "reta": t.linha(L([(mx_ - 18, by), (mx_ + 14, by)], 7))
            elif b == "triste": t.linha(L([(mx_ - 18, by + 6), (mx_ + 14, by)], 7))
            elif b == "o": t.forma(E(mx_, by + 4, 13, 18), (90, 30, 40), linha=6, sombra=0, brilho=0)
            elif b == "aberta": t.forma(E(mx_, by + 2, 15, 11), (90, 30, 40), linha=6, sombra=0, brilho=0)
            elif b == "sorriso": t.linha(L([(mx_ - 20, by - 4), (mx_ - 2, by + 8), (mx_ + 14, by - 2)], 7))
            if c["estilo"] == "balconista": lente(t, ox + 4, oy)
            t.salva(f"{n}_rosto_perfil_{en}", (450, 440), META)

PELE = hexc("F2C9A0")
CHAR = {
 "nina": dict(estilo="nina", pele=hexc("EFC39B"), cabelo=hexc("5A3524"), roupa=hexc("E8B33A"), manga=hexc("E8B33A"), manga2=hexc("E8B33A"), punho=hexc("C98F1C"),
              calca=hexc("2E3A5C"), sapato=hexc("C8443A"), meia=None, braco_w=40, perna_w=46, tronco_rx=110, extra=extra_nina, vistas=("frente", "perfil", "costas")),
 "balc": dict(estilo="balconista", pele=hexc("E9C6A8"), cabelo=hexc("B9B4AE"), roupa=hexc("EDEBE4"), manga=hexc("EDEBE4"), manga2=hexc("EDEBE4"), punho=hexc("5B3A78"),
              calca=hexc("2C2433"), sapato=hexc("1E1A22"), braco_w=36, perna_w=40, tronco_rx=112, extra=extra_balc, vistas=("frente", "perfil"), boca_y=398),
 "velho": dict(estilo="velho", pele=hexc("E8BE98"), cabelo=hexc("EFEDE8"), roupa=hexc("8A6A48"), manga=hexc("8A6A48"), manga2=hexc("8A6A48"), punho=hexc("6E5034"),
               calca=hexc("4E5560"), sapato=hexc("6B3A2A"), braco_w=40, perna_w=44, tronco_rx=122, extra=extra_velho, vistas=("frente", "perfil"), boca_y=398),
}

if __name__ == "__main__":
    for n, c in CHAR.items():
        membros(n, c)
        cabeca_frente(n, c); cabeca_perfil(n, c)
        if "costas" in c["vistas"]: cabeca_costas(n, c)
        for v in c["vistas"]: tronco(n, c, v)
        rostos(n, c, "frente"); rostos(n, c, "perfil")
    json.dump({"juntas": J, "pecas": META}, open(f"{OUT}/pecas.json", "w"), indent=1)
    # folha de conferência: frente e perfil montados (braços/pernas retos)
    S = Image.new("RGBA", (900 * 5, 1500), (40, 52, 90, 255))
    def cola(nome, ox, dx=0, dy=0):
        b = META[nome]["bbox"]; S.alpha_composite(Image.open(f"{OUT}/{nome}.png"), (ox + b[0] + dx, b[1] + 200 + dy))
    for i, (n, v, rosto) in enumerate([("nina", "frente", "neutro"), ("nina", "perfil", "neutro"), ("balc", "frente", "sorriso"), ("velho", "frente", "vazio"), ("nina", "costas", None)]):
        ox = i * 900; sx = (92, -92) if v != "perfil" else (0, 0); hx = (38, -38) if v != "perfil" else (6, -6)
        for k, s in enumerate((sx[1], sx[0])):
            cola(f"{n}_coxa", ox, hx[k]); cola(f"{n}_canela", ox, hx[k]); cola(f"{n}_pe_{'perfil' if v == 'perfil' else 'frente'}", ox, hx[k])
        cola(f"{n}_bsup", ox, sx[1]); cola(f"{n}_bant", ox, sx[1]); cola(f"{n}_mao", ox, sx[1])
        cola(f"{n}_tronco_{v}", ox)
        cola(f"{n}_bsup", ox, sx[0]); cola(f"{n}_bant", ox, sx[0]); cola(f"{n}_punho", ox, sx[0])
        cola(f"{n}_cabeca_{v}", ox)
        if rosto: cola(f"{n}_rosto_{v}_{rosto}", ox)
    S.convert("RGB").resize((S.width // 3, S.height // 3)).save(f"{OUT}/_folha.jpg", quality=88)
    print("ok", len(META))
