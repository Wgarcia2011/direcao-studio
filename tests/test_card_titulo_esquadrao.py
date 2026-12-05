import importlib.util
import json
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('card_titulo', ROOT / 'scripts/card_titulo_esquadrao/card.py')
card = importlib.util.module_from_spec(spec)
spec.loader.exec_module(card)
EXEMPLO = ROOT / 'docs/templates/card-titulo-esquadrao/exemplo-projeto.json'
NTSC60 = Fraction(60000, 1001)


class CardTituloEsquadraoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name).resolve()  # runner do GitHub usa TEMP curto (RUNNER~1); card.py resolve os caminhos
        proj = self.base / 'projeto.json'
        proj.write_text(EXEMPLO.read_text(encoding='utf-8'), encoding='utf-8')
        self.cfg = card.carregar_projeto(proj)
        for c in self.cfg['cortes']:
            for k in ('horizontal', 'vertical', 'legenda'):
                if c.get(k):
                    Path(c[k]).parent.mkdir(parents=True, exist_ok=True)
                    Path(c[k]).write_text('{"words": []}', encoding='utf-8')

    def tearDown(self):
        self.tmp.cleanup()

    def test_example_is_valid(self):
        self.assertEqual(card.validar_projeto(self.cfg), [])

    def test_relative_paths_resolve_from_project_folder(self):
        self.assertTrue(Path(self.cfg['cortes'][0]['vertical']).is_relative_to(self.base))

    def test_rejects_bad_title_missing_file_and_overwrite(self):
        c = self.cfg['cortes'][0]
        c['titulo'] = 'UMA\nDUAS\nTRÊS'
        self.cfg['cortes'][1]['titulo'] = 'UMA LINHA COMPRIDA DEMAIS PARA O CARD'
        c['saida'] = c['vertical']
        Path(self.cfg['cortes'][1]['horizontal']).unlink()
        erros = '\n'.join(card.validar_projeto(self.cfg))
        self.assertIn('1 ou 2 linhas', erros)
        self.assertIn('mais de 26 caracteres', erros)
        self.assertIn('não encontrado', erros)
        self.assertIn('sobrescrever', erros)

    def test_duplicate_ids_and_bad_timing(self):
        self.cfg['cortes'][1]['id'] = 'C01'
        self.cfg['card_segundos'] = 30
        erros = '\n'.join(card.validar_projeto(self.cfg, checar_arquivos=False))
        self.assertIn('id único', erros)
        self.assertIn('card_segundos', erros)

    def test_card_frames_match_approved_render(self):
        self.assertEqual(card.quadros_do_card(6, 0.45, NTSC60), 387)
        self.assertEqual(card.quadros_do_card(6, 0.45, Fraction(30)), 194)
        self.assertEqual(card.fps_de('60000/1001'), NTSC60)

    def test_splice_filter_cuts_both_inputs_at_same_frame(self):
        f = card.filtro_emenda(387, NTSC60)
        self.assertIn('trim=end_frame=387', f)
        self.assertIn('trim=start_frame=387', f)
        self.assertIn('fps=60000/1001', f)

    def test_default_output_never_overwrites_vertical(self):
        c = self.cfg['cortes'][0]
        out = card.saida_padrao(c, self.cfg)
        self.assertEqual(out.parent.name, 'Com card')
        self.assertEqual(out.name, Path(c['vertical']).name)
        self.cfg['saida_pasta'] = 'saidas'
        self.assertEqual(card.saida_padrao(c, self.cfg).parent, self.base / 'saidas')

    def test_caption_blocks_from_words_and_props(self):
        words = [{'w': w, 's': i * 0.3, 'e': i * 0.3 + 0.25} for i, w in enumerate('só cadastro de reserva, não tem vaga nenhuma.'.split())]
        blocos = card.blocos_de_palavras(words)
        self.assertTrue(all(1 <= len(b['words']) <= 3 for b in blocos))
        self.assertEqual(sum(len(b['words']) for b in blocos), len(words))
        self.assertTrue(all(w['w'] == w['w'].upper() and not w['w'].endswith((',', '.')) for b in blocos for w in b['words']))
        props = self.base / 'props.json'
        props.write_text(json.dumps({'blocks': [{'s': 1, 'e': 2, 'words': []}, {'s': 9, 'e': 10, 'words': []}]}), encoding='utf-8')
        self.assertEqual(len(card.blocos_da_legenda(props, 6.45)), 1)
        trans = self.base / 't.json'
        trans.write_text(json.dumps({'words': [{'text': 'olá', 'start': 0.1, 'end': 0.4}]}), encoding='utf-8')
        self.assertEqual(card.blocos_da_legenda(trans, 6.45)[0]['words'][0]['w'], 'OLÁ')
        self.assertEqual(card.blocos_da_legenda(None, 6.45), [])

    def test_props_follow_component_contract(self):
        c = self.cfg['cortes'][0]
        p = card.props_card(c, self.cfg, 387, NTSC60, [])
        self.assertAlmostEqual(p['duration'] * p['fps'], 387, places=6)
        self.assertEqual(p['cardEnd'], 6)
        self.assertEqual(p['titulo'].count('\n'), 1)
        self.assertTrue(p['srcH'].startswith('local/') and p['srcV'].startswith('local/'))
        src = (ROOT / 'motion/remotion/src/CardTituloTopo.tsx').read_text(encoding='utf-8')
        for k in ('duration', 'cardEnd', 'transition', 'srcH', 'srcV', 'logo', 'titulo', 'blocks', 'green'):
            self.assertIn(f'{k}', src)


if __name__ == '__main__':
    unittest.main()
