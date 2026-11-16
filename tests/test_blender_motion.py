import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('blender_motion', ROOT / 'scripts/blender_motion.py')
bm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bm)


class BlenderMotionTests(unittest.TestCase):
    def setUp(self):
        self.plan = bm.read_json(ROOT / 'motion/blender/templates/editorial-3d.json')

    def test_three_subjects_are_synthetic_and_frame_aligned(self):
        for name in ('editorial-3d', 'personagem-3d', 'texto-3d'):
            plan = bm.read_json(ROOT / f'motion/blender/templates/{name}.json')
            self.assertTrue(plan['fixture'])
            self.assertEqual(bm.validate(plan), 96)

    def test_bad_dimensions_and_nonfinite_timing_rejected(self):
        for key, value in [('width', 123), ('fps', 25), ('duration', float('nan')), ('duration', 2.01), ('subject', 'execute-python'), ('fixture', 'true'), ('transparent', None), ('title', 'x' * 24), ('brand', 'duas\nlinhas')]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                bm.validate({**self.plan, key:value})

    def test_blender_flags_disable_autoexec_and_network(self):
        args = bm.command(Path('blender'), Path('fixture'), 'preparar')
        for flag in ('--background', '--factory-startup', '--disable-autoexec', '--offline-mode', '--python-exit-code'):
            self.assertIn(flag, args)

    def test_execution_uses_isolated_profile(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(bm.subprocess, 'run') as run:
            profile = Path(temp) / 'profile'
            bm.execute(['blender'], profile)
            env = run.call_args.kwargs['env']
            self.assertEqual(env['BLENDER_USER_RESOURCES'], str(profile))
            for key in ('CONFIG','SCRIPTS','EXTENSIONS','DATAFILES'):
                self.assertTrue(Path(env['BLENDER_USER_'+key]).is_relative_to(profile))

    def test_existing_source_and_frames_are_preserved(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            plan_path = folder / 'plan.json'
            plan_path.write_text(json.dumps(self.plan), encoding='utf-8')
            with patch.object(bm, 'execute') as execute, self.assertRaises(ValueError):
                bm.prepare(plan_path, folder, Path('blender'))
            execute.assert_not_called()
            (folder / 'plano.local.json').write_text(json.dumps(self.plan), encoding='utf-8')
            (folder / 'frames').mkdir()
            with patch.object(bm, 'execute') as execute, self.assertRaises(ValueError):
                bm.render(folder, Path('blender'))
            execute.assert_not_called()

    def test_alpha_and_missing_frames_cannot_become_mp4(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            plan_path = folder / 'plano.local.json'
            plan_path.write_text(json.dumps({**self.plan, 'transparent':True}), encoding='utf-8')
            with patch.object(bm, 'execute') as execute, self.assertRaisesRegex(ValueError, 'alfa'):
                bm.encode(folder, folder / 'sample.mp4')
            execute.assert_not_called()
            plan_path.write_text(json.dumps(self.plan), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'incompleta'):
                bm.encode(folder, folder / 'sample.mp4')


if __name__ == '__main__':
    unittest.main()
