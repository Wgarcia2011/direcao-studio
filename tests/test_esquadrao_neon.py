import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "esquadrao_neon"))
import esq_neon as gogo  # noqa: E402

EXEMPLO = ROOT / "docs" / "templates" / "esquadrao-neon" / "exemplo-props.json"


class EsquadraoNeonTest(unittest.TestCase):
    def setUp(self):
        self.props = json.loads(EXEMPLO.read_text(encoding="utf-8"))

    def test_exemplo_valido(self):
        self.assertEqual(gogo.validar(self.props), [])

    def test_gera_cenas_e_timelines(self):
        arquivos = gogo.gerar(self.props)
        self.assertEqual(set(arquivos), {"index.html", "compositions/topo1.html", "compositions/legendas.html",
                                         "compositions/compara.html", "compositions/recap.html"})
        for rel, html in arquivos.items():
            cid = "main" if rel == "index.html" else Path(rel).stem
            self.assertIn(f'window.__timelines["{cid}"]', html, rel)
            if rel != "index.html":
                self.assertTrue(html.startswith("<template>"), rel)
        self.assertIn('data-duration="16.0"', arquivos["index.html"])
        self.assertIn("PLANEJAR", arquivos["compositions/topo1.html"])

    def test_palavra_fora_do_grupo(self):
        self.props["legenda"]["grupos"][0] = [0.15, 1.3, "Primeiro@0.2|depois@3.0"]
        self.assertTrue(any("fora do grupo" in e for e in gogo.validar(self.props)))
        with self.assertRaises(ValueError):
            gogo.gerar(self.props)

    def test_sem_comparacao_nem_recap(self):
        for k in ("comparacao", "recap"):
            self.props.pop(k)
        arquivos = gogo.gerar(self.props)
        self.assertNotIn("compositions/compara.html", arquivos)
        self.assertNotIn('id="compara"', arquivos["index.html"])

    def test_abertura_site_e_tela_cheia(self):
        self.props["abertura_site"] = {"url": "site.exemplo", "nome": "SITE", "manchete": "A <MANCHETE>",
                                       "destaques": ["<MANCHETE>"], "fim": 4.0}
        self.props["tela_cheia"] = True
        self.assertEqual(gogo.validar(self.props), [])
        arquivos = gogo.gerar(self.props)
        site = arquivos["compositions/site.html"]
        self.assertIn('window.__timelines["site"]', site)
        self.assertIn("<mark>&lt;MANCHETE&gt;</mark>", site)
        raiz = arquivos["index.html"]
        self.assertIn('id="site"', raiz)
        self.assertIn('id="scrim"', raiz)
        self.assertNotIn("left:", raiz.split("const tl")[1].split("</script>")[0])  # só transform/clip-path
        self.assertIn("#cp-r1 { top:1050px; }", arquivos["compositions/compara.html"])
        self.assertIn("#legwrap", arquivos["compositions/legendas.html"])
        self.assertIn(",4.0);", arquivos["compositions/topo1.html"])  # título entra depois da abertura

    def test_abertura_site_curta(self):
        self.props["abertura_site"] = {"url": "a", "nome": "b", "manchete": "c", "fim": 1.0}
        self.assertTrue(any("abertura_site.fim" in e for e in gogo.validar(self.props)))

    def test_texto_escapado(self):
        self.props["titulo"]["linha1"] = "A<B"
        self.assertIn("A&lt;B", gogo.gerar(self.props)["compositions/topo1.html"])


if __name__ == "__main__":
    unittest.main()


class TelaCheiaAbaixoDoRostoTest(unittest.TestCase):
    def test_textos_e_quadros_descem(self):
        props = json.loads(EXEMPLO.read_text(encoding="utf-8"))
        arq = gogo.gerar(props)
        self.assertIn("top:1076px", arq["compositions/topo1.html"])
        self.assertIn("#cp-r1 { top:1050px; }", arq["compositions/compara.html"])
        self.assertIn("#00d4b8", arq["index.html"] + arq["compositions/legendas.html"])
