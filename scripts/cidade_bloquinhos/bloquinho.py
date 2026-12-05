# CIDADE DE BLOQUINHOS · personagem "bloquinho" (cabeça cúbica, corpo de caixas, juntas por pivô)
# Requer mundo.py carregado antes:
#   exec(open(".../mundo.py", encoding="utf-8").read()); exec(open(".../bloquinho.py", encoding="utf-8").read())
# Frente = -Y local (olha para a câmera padrão em -Y). Altura total ~1,75 m.
# Sinais: ombro D (lado -X) abre com Y positivo; ombro E (lado +X) abre com Y negativo; X negativo leva o braço à frente.
import bpy, math

ROUPAS = {
    # protagonista: camisa vinho, jeans, cabelo castanho em franja
    "protagonista": dict(camisa="vinho", calca="jeans", cabelo="cabelo", pele="pele", sapato="vermelho", estilo="franja"),
    "fiscal": dict(camisa="terno", calca="terno", cabelo="cabelo_esc", pele="pele", sapato="preto", estilo="curto", oculos=True, gravata="branco"),
    "executivo": dict(camisa="terno", calca="terno", cabelo="cabelo", pele="pele", sapato="preto", estilo="topete", gravata="vermelho"),
    "loiro": dict(camisa="branco", calca="preto", cabelo="loiro", pele="pele", sapato="preto", estilo="topete", gravata="azul"),
    "frentista": dict(camisa="verde_agua", calca="jeans", cabelo="cabelo", pele="pele", sapato="preto", estilo="curto"),
    "operario": dict(camisa="laranja", calca="preto", cabelo="cabelo_esc", pele="pele_esc", sapato="preto", estilo="curto"),
}

class Bloquinho:
    J = ("qd", "tr", "pc", "omD", "omE", "coD", "coE", "pnD", "pnE", "jD", "jE")

    def __init__(self, nome, loc=(0, 0, 0), rz=0.0, tipo="protagonista", escala=1.0, **troca):
        c = {**ROUPAS[tipo], **troca}; n = nome; self.nome = n
        self.raiz = vazio(n, loc, rot=(0, 0, math.radians(rz))); self.raiz.scale = (escala,) * 3
        self.zq = 0.86
        q = self.qd = vazio(f"{n}_quadril", (0, 0, self.zq), self.raiz)
        caixa(f"{n}_pelve", (0, 0, 0.02), (0.44, 0.24, 0.16), c["calca"], 0.02, q)
        self.pn, self.jo = {}, {}
        for s, x in (("E", 0.115), ("D", -0.115)):
            pv = self.pn[s] = vazio(f"{n}_perna{s}", (x, 0, 0), q)
            caixa(f"{n}_coxa{s}", (0, 0, -0.2), (0.19, 0.2, 0.42), c["calca"], 0.02, pv)
            jo = self.jo[s] = vazio(f"{n}_joelho{s}", (0, 0, -0.4), pv)
            caixa(f"{n}_canela{s}", (0, 0, -0.2), (0.18, 0.19, 0.4), c["calca"], 0.02, jo)
            caixa(f"{n}_sapato{s}", (0, -0.04, -0.42), (0.2, 0.3, 0.1), c["sapato"], 0.03, jo)
        t = self.tr = vazio(f"{n}_tronco", (0, 0, 0.08), q)
        caixa(f"{n}_torso", (0, 0, 0.3), (0.5, 0.27, 0.58), c["camisa"], 0.03, t)
        if c.get("gravata"):
            caixa(f"{n}_camisaV", (0, -0.137, 0.47), (0.12, 0.01, 0.22), "branco", 0.0, t)
            caixa(f"{n}_gravata", (0, -0.142, 0.4), (0.06, 0.012, 0.3), c["gravata"], 0.0, t)
        self.pc = vazio(f"{n}_pescoco", (0, 0, 0.6), t)
        cab = self.cab = vazio(f"{n}_cabeca", (0, 0, 0.0), self.pc)
        caixa(f"{n}_rosto", (0, 0, 0.21), (0.4, 0.38, 0.4), c["pele"], 0.035, cab)
        self._cabelo(n, cab, c["cabelo"], c["estilo"])
        # rosto: olhos retangulares pretos, sobrancelha, boca — tudo trocável por escala
        self.olhos, self.sobr = [], []
        for s, x in (("E", 0.085), ("D", -0.085)):
            self.olhos.append(caixa(f"{n}_olho{s}", (x, -0.193, 0.24), (0.045, 0.012, 0.07), "preto", 0, cab))
            self.sobr.append(caixa(f"{n}_sobr{s}", (x, -0.193, 0.315), (0.08, 0.012, 0.022), c["cabelo"], 0, cab))
        self.boca = caixa(f"{n}_boca", (0, -0.193, 0.11), (0.09, 0.012, 0.02), "preto", 0, cab)
        if c.get("oculos"):
            for s, x in (("E", 0.085), ("D", -0.085)):
                caixa(f"{n}_lente{s}", (x, -0.205, 0.24), (0.12, 0.01, 0.1), "cinza_esc", 0.0, cab).display_type = "WIRE"
            caixa(f"{n}_ponte", (0, -0.205, 0.26), (0.06, 0.01, 0.015), "cinza_esc", 0, cab)
        self.om, self.co, self.mao = {}, {}, {}
        for s, x in (("E", 0.31), ("D", -0.31)):
            om = self.om[s] = vazio(f"{n}_ombro{s}", (x, 0, 0.53), t)
            caixa(f"{n}_braco{s}", (0, 0, -0.14), (0.13, 0.15, 0.3), c["camisa"], 0.02, om)
            co = self.co[s] = vazio(f"{n}_cotovelo{s}", (0, 0, -0.28), om)
            caixa(f"{n}_antebraco{s}", (0, 0, -0.12), (0.12, 0.14, 0.26), c["camisa"], 0.02, co)
            self.mao[s] = caixa(f"{n}_mao{s}", (0, 0, -0.3), (0.12, 0.14, 0.12), c["pele"], 0.03, co)
        self.JO = {"qd": self.qd, "tr": self.tr, "pc": self.pc, "omD": self.om["D"], "omE": self.om["E"],
                   "coD": self.co["D"], "coE": self.co["E"], "pnD": self.pn["D"], "pnE": self.pn["E"],
                   "jD": self.jo["D"], "jE": self.jo["E"]}
        self.NEUTRO = dict(omD=(0, 6, 0), omE=(0, -6, 0), coD=(-8, 0, 0), coE=(-8, 0, 0), tr=(0, 0, 0), pc=(0, 0, 0),
                           pnD=(0, 0, 0), pnE=(0, 0, 0), jD=(0, 0, 0), jE=(0, 0, 0))

    def _cabelo(self, n, cab, cor, estilo):
        if estilo == "careca": return
        caixa(f"{n}_cabeloTopo", (0, 0.02, 0.43), (0.43, 0.41, 0.09), cor, 0.03, cab)
        caixa(f"{n}_cabeloNuca", (0, 0.11, 0.3), (0.43, 0.2, 0.3), cor, 0.02, cab)
        for s, x in (("E", 0.205), ("D", -0.205)):
            caixa(f"{n}_costeleta{s}", (x, 0.04, 0.3), (0.03, 0.3, 0.2), cor, 0.0, cab)
        if estilo == "franja":
            caixa(f"{n}_franja", (0.04, -0.18, 0.37), (0.36, 0.06, 0.09), cor, 0.01, cab, (0, math.radians(-8), 0))
        elif estilo == "topete":
            caixa(f"{n}_topete", (0.0, -0.12, 0.49), (0.38, 0.18, 0.1), cor, 0.03, cab, (math.radians(-12), 0, 0))
        else:
            caixa(f"{n}_franja", (0, -0.19, 0.39), (0.4, 0.04, 0.05), cor, 0.0, cab)

    # ------------------------------------------------ animação
    def pose(self, f, interp=None, **kw):
        for k, v in kw.items():
            chave(self.JO[k], "rotation_euler", f, [math.radians(a) for a in v], interp)

    def neutro(self, f, **extra): self.pose(f, **{**self.NEUTRO, **extra})

    def segura(self, f, *juntas):
        """Repete o valor atual numa chave (evita que a interpolação comece cedo demais)."""
        for k in (juntas or self.J): chave(self.JO[k], "rotation_euler", f, tuple(self.JO[k].rotation_euler))

    def lugar(self, f, loc, rz=None):
        chave(self.raiz, "location", f, loc)
        if rz is not None: chave(self.raiz, "rotation_euler", f, (0, 0, math.radians(rz)))

    def andar(self, f0, f1, de, para, passo=6, amp=28):
        """Caminhada de brinquedo: pernas retas em tesoura, braços opostos, quique leve no quadril."""
        self.lugar(f0, de); self.lugar(f1, para)
        for i, f in enumerate(range(f0, f1, passo)):
            a = amp if i % 2 == 0 else -amp
            self.pose(f, pnD=(a, 0, 0), pnE=(-a, 0, 0), jD=(-max(0, -a) * 0.5, 0, 0), jE=(-max(0, a) * 0.5, 0, 0),
                      omD=(-a * 0.8, 6, 0), omE=(a * 0.8, -6, 0))
            chave(self.qd, "location", f, (0, 0, self.zq)); chave(self.qd, "location", f + passo // 2, (0, 0, self.zq + 0.04))
        self.neutro(f1)

    def correr(self, f0, f1, de, para, passo=4):
        self.andar(f0, f1, de, para, passo, 45); self.pose(f0, tr=(-12, 0, 0))

    def comemorar(self, f, dur=18, em=None, pulo=0.25):
        """Braços para cima (ok/vitória) com pulinho. `em` = posição da raiz nesse momento (padrão: a atual)."""
        self.neutro(f); self.pose(f + 4, omD=(0, 150, 0), omE=(0, -150, 0), coD=(0, 0, 0), coE=(0, 0, 0))
        x, y, z = em or tuple(self.raiz.location)
        if pulo:
            chave(self.raiz, "location", f + 3, (x, y, z))
            chave(self.raiz, "location", f + 8, (x, y, z + pulo))
            chave(self.raiz, "location", f + 13, (x, y, z))
        self.segura(f + dur)

    def bracos_cima(self, f):
        self.pose(f, omD=(0, 165, 0), omE=(0, -165, 0), coD=(0, 0, 0), coE=(0, 0, 0))

    def sentar(self, f, z_assento=0.5):
        chave(self.qd, "location", f, (0, 0, z_assento))
        self.pose(f, pnD=(-90, 0, 0), pnE=(-90, 0, 0), jD=(90, 0, 0), jE=(90, 0, 0))

    def tremer(self, f0, f1, amp=6):
        for i, f in enumerate(range(f0, f1, 2)):
            chave(self.tr, "rotation_euler", f, (0, math.radians(amp if i % 2 else -amp), 0))
        chave(self.tr, "rotation_euler", f1, (0, 0, 0))

    def apontar(self, f, lado="D", alto=False):
        self.pose(f, **{f"om{lado}": (-80 if not alto else -130, (8 if lado == "D" else -8), 0), f"co{lado}": (0, 0, 0)})

    def rosto(self, f, expr="normal"):
        """normal | susto | feliz | bravo | fala — escala das peças do rosto (troca seca, como no estilo)."""
        E = {"normal": ((1, 1, 1), (1, 1, 1), 0), "susto": ((1.3, 1, 1.4), (0.9, 1, 4.0), 14),
             "feliz": ((1, 1, 0.6), (1.4, 1, 1.2), 0), "bravo": ((1, 1, 0.8), (1.2, 1, 1), -18),
             "fala": ((1, 1, 1), (0.9, 1, 3.0), 0)}[expr]
        for o in self.olhos: chave(o, "scale", f, E[0], "CONSTANT")
        chave(self.boca, "scale", f, E[1], "CONSTANT")
        for i, s in enumerate(self.sobr): chave(s, "rotation_euler", f, (0, (E[2] if i else -E[2]) * math.pi / 180, 0), "CONSTANT")

    def falar(self, f0, f1, ciclo=4):
        for f in range(f0, f1, ciclo): self.rosto(f, "fala" if (f // ciclo) % 2 == 0 else "normal")
        self.rosto(f1, "normal")

    def estrelas(self, f0, f1, cor="amarelo"):
        """Tontura: anel de estrelinhas girando sobre a cabeça (golpe, multa, prisão)."""
        anel = vazio(f"{self.nome}_estrelas", (0, 0, 0.55), self.cab)
        for i in range(5):
            a = i * 2 * math.pi / 5
            s = bola_lowpoly(f"{self.nome}_estrela{i}", (math.cos(a) * 0.32, math.sin(a) * 0.32, 0), 0.085, cor, 0,
                             escala=(1, 0.4, 1), pai=anel, seed=i, ruido=0.0)
        chave(anel, "scale", f0 - 1, (0, 0, 0), "CONSTANT"); chave(anel, "scale", f0, (1, 1, 1))
        chave(anel, "scale", f1, (1, 1, 1), "CONSTANT"); chave(anel, "scale", f1 + 1, (0, 0, 0))
        chave(anel, "rotation_euler", f0, (0, 0, 0), "LINEAR"); chave(anel, "rotation_euler", f1, (0, 0, math.radians(360 * (f1 - f0) / 30)), "LINEAR")
        return anel


class Nota(Bloquinho):
    """Cédula de R$ 100 com rosto, braços e pernas (protagonista "dinheiro"). Mesma API do Bloquinho.
    Altura ~1,0 m; corpo 0,95 × 0,55 m em pé, frente = -Y."""
    def __init__(self, nome, loc=(0, 0, 0), rz=0.0, escala=1.0, valor="100", cor="dinheiro"):
        n = nome; self.nome = n
        self.raiz = vazio(n, loc, rot=(0, 0, math.radians(rz))); self.raiz.scale = (escala,) * 3
        self.zq = 0.36
        q = self.qd = vazio(f"{n}_quadril", (0, 0, self.zq), self.raiz)
        self.pn, self.jo = {}, {}
        for s, x in (("E", 0.16), ("D", -0.16)):
            pv = self.pn[s] = vazio(f"{n}_perna{s}", (x, 0, 0), q)
            caixa(f"{n}_coxa{s}", (0, 0, -0.1), (0.08, 0.08, 0.2), "grama_esc", 0.01, pv)
            jo = self.jo[s] = vazio(f"{n}_joelho{s}", (0, 0, -0.2), pv)
            caixa(f"{n}_canela{s}", (0, 0, -0.08), (0.075, 0.075, 0.16), "grama_esc", 0.01, jo)
            caixa(f"{n}_sapato{s}", (0, -0.04, -0.17), (0.13, 0.2, 0.06), "preto", 0.02, jo)
        t = self.tr = vazio(f"{n}_tronco", (0, 0, 0.02), q)
        caixa(f"{n}_corpo", (0, 0, 0.3), (0.95, 0.1, 0.56), cor, 0.02, t)
        caixa(f"{n}_moldura", (0, -0.051, 0.3), (0.86, 0.01, 0.47), "dinheiro_claro", 0.0, t)
        caixa(f"{n}_miolo", (0, -0.055, 0.3), (0.8, 0.01, 0.41), cor, 0.0, t)
        for i, (x, z) in enumerate(((-0.33, 0.47), (0.33, 0.13))):
            texto(f"{n}_valor{i}", valor, (x, -0.062, z), 0.09, "branco", t)
        self.pc = vazio(f"{n}_pescoco", (0, 0, 0.3), t)
        cab = self.cab = vazio(f"{n}_cabeca", (0, 0, 0), self.pc)
        self.olhos, self.sobr = [], []
        for s, x in (("E", 0.09), ("D", -0.09)):
            self.olhos.append(caixa(f"{n}_olho{s}", (x, -0.066, 0.05), (0.05, 0.012, 0.08), "preto", 0, cab))
            self.sobr.append(caixa(f"{n}_sobr{s}", (x, -0.066, 0.13), (0.08, 0.012, 0.022), "grama_esc", 0, cab))
        self.boca = caixa(f"{n}_boca", (0, -0.066, -0.07), (0.1, 0.012, 0.022), "preto", 0, cab)
        self.om, self.co, self.mao = {}, {}, {}
        for s, x in (("E", 0.5), ("D", -0.5)):
            om = self.om[s] = vazio(f"{n}_ombro{s}", (x, 0, 0.42), t)
            caixa(f"{n}_braco{s}", (0, 0, -0.1), (0.07, 0.07, 0.2), "grama_esc", 0.01, om)
            co = self.co[s] = vazio(f"{n}_cotovelo{s}", (0, 0, -0.2), om)
            caixa(f"{n}_antebraco{s}", (0, 0, -0.08), (0.065, 0.065, 0.16), "grama_esc", 0.01, co)
            self.mao[s] = caixa(f"{n}_mao{s}", (0, 0, -0.19), (0.09, 0.09, 0.09), "branco", 0.02, co)
        self.JO = {"qd": self.qd, "tr": self.tr, "pc": self.pc, "omD": self.om["D"], "omE": self.om["E"],
                   "coD": self.co["D"], "coE": self.co["E"], "pnD": self.pn["D"], "pnE": self.pn["E"],
                   "jD": self.jo["D"], "jE": self.jo["E"]}
        self.NEUTRO = dict(omD=(0, 12, 0), omE=(0, -12, 0), coD=(-8, 0, 0), coE=(-8, 0, 0), tr=(0, 0, 0), pc=(0, 0, 0),
                           pnD=(0, 0, 0), pnE=(0, 0, 0), jD=(0, 0, 0), jE=(0, 0, 0))

    def estrelas(self, f0, f1, cor="amarelo"):
        a = super().estrelas(f0, f1, cor); a.location = (0, 0, 0.42); return a


def nota_simples(nome, loc, rz=0.0, escala=1.0, pai=None):
    """Cédula com rosto, sem esqueleto: multidões, pilhas, chuva de notas."""
    r = vazio(nome, loc, pai, (0, 0, math.radians(rz))); r.scale = (escala,) * 3
    caixa(f"{nome}_c", (0, 0, 0.28), (0.95, 0.1, 0.56), "dinheiro", 0.02, r)
    caixa(f"{nome}_m", (0, -0.051, 0.28), (0.86, 0.01, 0.47), "dinheiro_claro", 0.0, r)
    caixa(f"{nome}_mi", (0, -0.055, 0.28), (0.8, 0.01, 0.41), "dinheiro", 0.0, r)
    for x in (0.09, -0.09): caixa(f"{nome}_o{x}", (x, -0.062, 0.33), (0.05, 0.012, 0.08), "preto", 0, r)
    caixa(f"{nome}_b", (0, -0.062, 0.21), (0.1, 0.012, 0.022), "preto", 0, r)
    return r
