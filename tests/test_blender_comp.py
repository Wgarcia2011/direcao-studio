import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('blender_comp', ROOT / 'scripts/preparar_blender_comp.py')
comp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(comp)


class BlenderCompositeTests(unittest.TestCase):
    def test_bad_fps_and_dimensions_are_not_silently_retimed(self):
        for values in [{'r_frame_rate':'30000/1001','width':960,'height':540}, {'r_frame_rate':'24/1','width':123,'height':540}]:
            with tempfile.TemporaryDirectory() as tmp:
                base = Path(tmp)
                video = base / 'fixture.mp4'
                video.write_bytes(b'synthetic-video')
                probe = {'streams':[{'codec_type':'video','nb_frames':'96',**values}]}
                with patch.object(comp.subprocess,'check_output',return_value=json.dumps(probe).encode()), self.assertRaises(ValueError):
                    comp.prepare(video,base/'project','remotion')
                self.assertFalse((base/'project').exists())
                self.assertEqual(video.read_bytes(), b'synthetic-video')

    def test_handoff_keeps_exact_duration_and_freezes_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            identity = base / 'motion/identity/editorial-v1'
            identity.mkdir(parents=True)
            (identity/'tokens.json').write_text((ROOT/'motion/identity/editorial-v1/tokens.json').read_text(encoding='utf-8'), encoding='utf-8')
            video=base/'fixture.mp4'
            video.write_bytes(b'synthetic-video')
            probe={'streams':[{'codec_type':'video','r_frame_rate':'24/1','width':960,'height':540,'nb_frames':'96'}]}
            with patch.object(comp,'ROOT',base), patch.object(comp.subprocess,'check_output',return_value=json.dumps(probe).encode()):
                props=comp.prepare(video,base/'project','remotion')
                with self.assertRaises(ValueError):
                    comp.prepare(video,base/'project','remotion')
            self.assertEqual((props['fps'],props['durationInFrames']),(24,96))
            self.assertEqual((base/'project/assets/render3d.mp4').read_bytes(),video.read_bytes())
            self.assertEqual((base/'motion/remotion/public'/props['video']).read_bytes(),video.read_bytes())
            manifest=json.loads((base/'project/manifest.local.json').read_text(encoding='utf-8'))
            self.assertEqual(manifest['sourceSha256'],comp.hashlib.sha256(video.read_bytes()).hexdigest())
            self.assertEqual(manifest['reviewStatus'],'pending')


if __name__ == '__main__':
    unittest.main()
