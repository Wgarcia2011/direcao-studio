import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "antes_agora_neon"))
import neon  # noqa: E402
import rodar  # noqa: E402

EXEMPLO = ROOT / "docs" / "templates" / "antes-agora-neon" / "exemplo-props.json"

# Fala sintética do exemplo: cada palavra dura 0,4 s e há 1 s de pausa entre os trechos.
PECAS = [
    "hoje eu vou te mostrar o que mudou na minha rotina",
    "olha só as mudanças",
    "antes eu estudava só teoria e resumo agora eu faço questões revisão e simulado",
    "eram duas horas por dia agora são quatro horas para todo mundo da turma e a prática vale mais que a teoria",
    "o material era um só agora ele divide em vídeo para quem começa e PDF para os demais",
    "e no fim sempre questões sempre questões",
]


def palavras_sinteticas():
    ws, t = [], 0.0
    for txt in PECAS:
        for w in txt.split():
            ws.append(dict(w=w, s=round(t, 2), e=round(t + 0.35, 2)))
            t += 0.4
        t += 1.0
    return ws


class AntesAgoraNeonTest(unittest.TestCase):
    def setUp(self):
        self.props = json.loads(EXEMPLO.read_text(encoding="utf-8"))
        self.corte = rodar.montar_corte(self.props, palavras_sinteticas())

    def test_exemplo_valido(self):
        self.assertEqual(neon.validar(self.props), [])
        self.assertEqual(neon.validar(self.props, self.corte), [])

    def test_corte_junta_trechos(self):
        self.assertEqual(len(self.corte["trechos"]), 6)
        self.assertLess(self.corte["duracao"], 35.0)  # as pausas entre trechos saem
        self.assertEqual(len(self.corte["palavras"]), sum(len(p.split()) for p in PECAS))

    def test_gera_cenas_e_timelines(self):
        arquivos = neon.gerar(self.props, self.corte, com_sfx=True)
        esperado = {"index.html", "compositions/abertura.html", "compositions/contador.html", "compositions/b1.html",
                    "compositions/b2.html", "compositions/b3.html", "compositions/fecho.html", "compositions/legendas.html"}
        self.assertEqual(set(arquivos), esperado)
        for rel, html in arquivos.items():
            cid = "main" if rel == "index.html" else Path(rel).stem
            self.assertIn(f'window.__timelines["{cid}"]', html, rel)
            if rel != "index.html":
                self.assertTrue(html.startswith("<template>"), rel)
        self.assertIn("assets/sfx/pop.wav", arquivos["index.html"])
        self.assertIn("1/3", arquivos["compositions/b1.html"])
        self.assertIn("4h", arquivos["compositions/b2.html"])
        self.assertIn("AGORA SÃO DOIS", arquivos["compositions/b3.html"])
        self.assertIn("#39ff5a", arquivos["compositions/legendas.html"])

    def test_sem_sfx(self):
        arquivos = neon.gerar(self.props, self.corte, com_sfx=False)
        self.assertNotIn("assets/sfx/", arquivos["index.html"])

    def test_ancora_inexistente(self):
        self.props["blocos"][1]["selo"]["em"] = "inexistente"
        erros = neon.validar(self.props, self.corte)
        self.assertTrue(any("inexistente" in e for e in erros), erros)
        with self.assertRaises(ValueError):
            neon.gerar(self.props, self.corte)

    def test_trocas_e_enfase_na_legenda(self):
        ws = neon.aplicar_trocas(self.corte["palavras"], [["quem começa", "quem está começando"]])
        textos = [w["w"] for w in ws]
        self.assertIn("começando", textos)
        self.assertNotIn("começa", textos)
        leg = neon.gerar(self.props, self.corte)["compositions/legendas.html"]
        self.assertIn("simulados", leg)
        self.assertIn(">SEMPRE</span>", leg)
        self.assertIn(">QUESTÕES</span>", leg)
        self.assertIn('class="grp enf"', leg)

    def test_legenda_quebra_na_emenda(self):
        _, ws, _ = neon.plano(self.props, self.corte)
        emendas = [t["corte_ini"] for t in self.corte["trechos"][1:]]
        for a, b, _ in neon.grupos_legenda(ws, [], emendas):
            for t in emendas:
                self.assertFalse(ws[a]["s"] < t - 0.02 <= ws[b]["s"], (ws[a]["w"], ws[b]["w"]))

    def test_sem_abertura_nem_fecho(self):
        self.props.pop("abertura")
        self.props.pop("fecho")
        self.props.pop("contador")
        self.props["trechos"] = [[a, b, "motion"] for a, b, _ in self.props["trechos"]]
        corte = rodar.montar_corte(self.props, palavras_sinteticas())
        arquivos = neon.gerar(self.props, corte)
        self.assertNotIn("compositions/abertura.html", arquivos)
        self.assertNotIn("compositions/fecho.html", arquivos)
        self.assertNotIn('id="cam"', arquivos["index.html"])

    def test_erros_de_estrutura(self):
        self.props["trechos"][0][2] = "motion"
        self.props["blocos"][0]["tipo"] = "grafico"
        erros = neon.validar(self.props)
        self.assertTrue(any("abertura exige" in e for e in erros))
        self.assertTrue(any("tipo precisa" in e for e in erros))


if __name__ == "__main__":
    unittest.main()
