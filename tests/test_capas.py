import json
import sys
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "capas"))
import capas  # noqa: E402


class CapasTest(unittest.TestCase):
    def test_exemplo_valido(self):
        for p in json.loads((ROOT / "docs/templates/capas/exemplo-props.json").read_text(encoding="utf-8")):
            self.assertEqual(capas.validar(p), [])

    def test_todo_template_tem_estilo_e_fontes_no_repositorio(self):
        self.assertEqual(set(capas.TEMPLATES), set(capas.CSS))
        for lista in capas.FONTES.values():
            for _, arquivo in lista:
                self.assertTrue(arquivo.is_file(), arquivo)

    def test_todo_template_gera_pagina(self):
        for t in capas.TEMPLATES:
            html = capas.pagina({"template": t, "texto": "a <b|**forte** *itálico*", "fundo": "x"}, [260, 700])
            self.assertIn("&lt;b", html.lower())
            self.assertNotIn("&LT;", html)
            self.assertIn('id="t"', html)

    def test_campos_obrigatorios_por_estilo(self):
        p = {"template": "olhando-o-card", "fundo": "a.png", "texto": "oi", "saida": "b"}
        self.assertEqual(capas.validar(p), ["falta 'cartao'"])
        self.assertTrue(capas.validar({"template": "nada"}))

    def test_texto_fica_fora_do_rosto(self):
        rosto = [(350, 700, 380, 380)]
        self.assertLess(capas.area_do_texto("topo", rosto)[1], capas.cabeca(rosto[0])[1])
        self.assertGreater(capas.area_do_texto("peito", rosto)[0], capas.cabeca(rosto[0])[3])

    def test_avisa_texto_no_rosto_e_fora_da_grade(self):
        p = {"template": "bloco-creme", "texto": "um dois"}
        camada = Image.new("RGBA", (capas.W, capas.H))
        ImageDraw.Draw(camada).rectangle((300, 100, 800, 900), fill="white")
        avisos = " ".join(capas.conferir(camada, [(350, 700, 380, 380)], p))
        self.assertIn("ROSTO", avisos)
        self.assertIn("grade 3:4", avisos)

    def test_enquadrar_sempre_9x16(self):
        for tam in ((1920, 1080), (720, 1280), (800, 800)):
            img = capas.enquadrar(Image.new("RGB", tam, "gray"), (.1, .9), 1.3, 200)
            self.assertEqual(img.size, (capas.W, capas.H))


if __name__ == "__main__":
    unittest.main()
