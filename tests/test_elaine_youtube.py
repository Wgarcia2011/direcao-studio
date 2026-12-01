"""Template ELAINE EDIÇÃO YOUTUBE: exemplo sintético e leitura do projeto.json."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / 'docs/templates/elaine-edicao-youtube'
SCRIPTS = ROOT / 'scripts/elaine_youtube'


def carregar_projeto(cfg_path):
    os.environ['ELAINE_PROJETO'] = str(cfg_path)
    sys.modules.pop('projeto', None)
    spec = importlib.util.spec_from_file_location('projeto', SCRIPTS / 'projeto.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ElaineYoutubeTests(unittest.TestCase):
    def test_exemplo_tem_campos_do_template(self):
        cfg = json.loads((DOC / 'exemplo-projeto.json').read_text(encoding='utf-8'))
        for k in ('video', 'saida', 'sons', 'lower_third', 'lower_thirds', 'legendas', 'capitulos'):
            self.assertIn(k, cfg)
        ids = [g['id'] for g in cfg['legendas']]
        self.assertEqual(len(ids), len(set(ids)))
        for g in cfg['legendas']:
            self.assertIn(g['lado'], ('esq', 'dir'))
            self.assertTrue(any(l[1] == 'k' for l in g['linhas']), g['id'])
            for txt, tipo, gatilho, t in g['linhas']:
                self.assertIn(tipo, ('n', 'k'))
                self.assertTrue(txt.strip() and gatilho.strip())
                self.assertGreaterEqual(t, 0)
        for c in cfg['capitulos']:
            self.assertIn(c[2], (None, 'boundary', 'scene'))

    def test_scripts_sem_caminhos_pessoais(self):
        for f in SCRIPTS.glob('*.py'):
            s = f.read_text(encoding='utf-8')
            self.assertNotRegex(s, r'[A-Z]:\\\\Users\\\\', f.name)
            self.assertFalse('2997' in s, f'fps fixo em {f.name}')

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'ffmpeg ausente')
    def test_projeto_le_fps_exato_da_fonte(self):
        with tempfile.TemporaryDirectory() as d:
            video = Path(d) / 'fixture.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=size=320x180:rate=2997/100:duration=1',
                            '-pix_fmt', 'yuv420p', str(video)], check=True)
            cfg = json.loads((DOC / 'exemplo-projeto.json').read_text(encoding='utf-8'))
            cfg.update(video=str(video), saida=str(Path(d) / 'saida'), nome_final='teste')
            p = Path(d) / 'projeto.json'
            p.write_text(json.dumps(cfg), encoding='utf-8')
            mod = carregar_projeto(p)
            fps, dur = mod.fps_fonte()
            self.assertEqual(fps, Fraction(2997, 100))
            self.assertAlmostEqual(dur, 1.0, delta=0.1)
            self.assertTrue((Path(d) / 'saida' / 'work').is_dir())
            self.assertEqual(mod.nome_final(' v2').name, 'teste v2.mp4')
            self.assertEqual(mod.AJ['zoom_slide'], 1.65)


if __name__ == '__main__':
    unittest.main()
