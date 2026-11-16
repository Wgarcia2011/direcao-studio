"""A publicação não deve incluir dados de trabalho ou assets pessoais."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('audit', ROOT / 'scripts/auditar-publicacao.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class PublicacaoTests(unittest.TestCase):
    def test_private_data_is_rejected_even_with_public_extensions(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / 'synthetic.txt'
            source.write_text('synthetic fixture', encoding='utf-8')
            for name in (
                'videos/example/transcricao.json',
                'skills-locais/example/SKILL.md',
                '.models/example/config.json',
                'motion/remotion/public/local/frame.png',
                'motion/remotion/public/fonts/example.ttf',
                'motion/remotion/public/motion-assets/frame.png',
                'motion/remotion/public/projects/plan.json',
                'motion/remotion/templates/props.local.json',
                'config.local.json',
                'vendor/concat/portable/settings.json',
            ):
                with self.subTest(name=name):
                    self.assertTrue(audit.problem(Path(name), source))
            self.assertFalse(audit.problem(Path('motion/blender/templates/fixture.json'), source))


if __name__ == '__main__':
    unittest.main()
