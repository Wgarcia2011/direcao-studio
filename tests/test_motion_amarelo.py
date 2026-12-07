import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "motion_amarelo"))
import amarelo  # noqa: E402

EXEMPLO = ROOT / "docs" / "templates" / "motion-amarelo" / "exemplo-props.json"


class MotionAmareloTest(unittest.TestCase):
    def setUp(self):
        self.props = json.loads(EXEMPLO.read_text(encoding="utf-8"))

    def test_exemplo_valido(self):
        self.assertEqual(amarelo.validar(self.props), [])

    def test_gera_uma_composicao_por_cena(self):
        arq = amarelo.gerar(self.props)
        self.assertEqual(set(arq), {"index.html", "compositions/legendas.html",
                                    "compositions/cena0.html", "compositions/cena1.html", "compositions/cena2.html"})
        for rel, html in arq.items():
            cid = "main" if rel == "index.html" else Path(rel).stem
            self.assertIn(f'window.__timelines["{cid}"]', html, rel)

    def test_caixa_e_texto_da_camera_abaixo_do_queixo(self):
        arq = amarelo.gerar(self.props)
        self.assertIn('class="cx"', arq["compositions/cena0.html"])
        self.assertIn(f"top:{float(amarelo.CAMERA_TEXTO_TOP)}px", arq["compositions/cena1.html"])
        self.assertIn('id="s2btn"', arq["compositions/cena2.html"])

    def test_cenas_com_buraco(self):
        self.props["cenas"][1]["inicio"] = 2.2
        self.assertTrue(any("anterior termina" in e for e in amarelo.validar(self.props)))

    def test_texto_fora_da_cena(self):
        self.props["cenas"][1]["linhas"][0]["em"] = 5.0
        self.assertTrue(any("fora da cena" in e for e in amarelo.validar(self.props)))
        with self.assertRaises(ValueError):
            amarelo.gerar(self.props)

    def test_modo_faixa(self):
        self.props["camera"].update(layout="faixa", aspecto=1080 / 768)
        arq = amarelo.gerar(self.props)
        self.assertIn("#camwrap { top:300px; height:768.0px;", arq["index.html"])
        self.assertIn("top:1112.0px", arq["compositions/cena1.html"])
        self.assertEqual(amarelo._partes("TU [BATEU]?"), [("TU", False), ("BATEU?", True)])
