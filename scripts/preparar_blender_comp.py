"""Congela um MP4 3D local para composição em HyperFrames ou Remotion."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def prepare(video, folder, engine):
    if folder.exists():
        raise ValueError('Pasta já existe; preserve a versão anterior')
    if engine not in ('hyperframes', 'remotion') or not video.is_file() or video.suffix.lower() != '.mp4':
        raise ValueError('Use MP4 local e motor hyperframes ou remotion')
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(video)]))
    streams = [s for s in probe['streams'] if s['codec_type'] == 'video']
    if len(streams) != 1:
        raise ValueError('Use vídeo com uma faixa de imagem')
    s = streams[0]
    numerator, denominator = map(int, s['r_frame_rate'].split('/'))
    fps = numerator / denominator
    if fps not in (24, 30, 60):
        raise ValueError('FPS deve ser 24, 30 ou 60')
    width, height = s['width'], s['height']
    if (width, height) not in ((960,540), (1920,1080), (540,960), (1080,1920)):
        raise ValueError('Dimensões não suportadas pelo template de composição')
    frames = int(s['nb_frames'])
    digest = hashlib.sha256(video.read_bytes()).hexdigest()
    identity = json.loads((ROOT / 'motion/identity/editorial-v1/tokens.json').read_text(encoding='utf-8'))
    mono = Path(os.environ.get('WINDIR','C:/Windows')) / 'Fonts' / identity['typography']['mono']['localFile']
    if engine == 'hyperframes' and not mono.is_file():
        raise ValueError('Fonte mono local ausente')
    folder.mkdir(parents=True)
    (folder / 'assets').mkdir()
    shutil.copyfile(video, folder / 'assets/render3d.mp4')
    props = {'width':width, 'height':height, 'fps':int(fps), 'durationInFrames':frames}
    if engine == 'hyperframes':
        replacements = {'WIDTH':str(width),'HEIGHT':str(height),'DURATION':str(frames/fps),'FONTSIZE':str(width*.015),'INK':identity['colors']['ink'],'PAPER':identity['colors']['paper']}
        pattern = re.compile('|'.join(replacements))
        page = pattern.sub(lambda m:replacements[m.group()],(ROOT / 'motion/hyperframes/templates/blender-composite.html').read_text(encoding='utf-8'))
        (folder / 'index.html').write_text(page,encoding='utf-8')
        (folder / 'hyperframes.json').write_text('{}\n',encoding='utf-8')
        shutil.copyfile(ROOT / 'motion/hyperframes/node_modules/gsap/dist/gsap.min.js',folder / 'gsap.min.js')
        shutil.copyfile(mono,folder / 'assets/mono.ttf')
    else:
        relative = f'motion-assets/blender/{digest}.mp4'
        target = ROOT / 'motion/remotion/public' / relative
        target.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists():
            shutil.copyfile(video,target)
        elif hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError('Asset anterior alterado; não sobrescrever')
        props['video'] = relative
        (folder / 'props.local.json').write_text(json.dumps(props,indent=2),encoding='utf-8')
    (folder / 'manifest.local.json').write_text(json.dumps({'engine':engine,'upstreamEngine':'blender','editor':'concat','reviewStatus':'pending','sourceSha256':digest,**props},indent=2),encoding='utf-8')
    return props


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video',type=Path,required=True)
    parser.add_argument('--pasta',type=Path,required=True)
    parser.add_argument('--motor',choices=('hyperframes','remotion'),required=True)
    args=parser.parse_args()
    try:
        print(json.dumps(prepare(args.video.resolve(),args.pasta.resolve(),args.motor)))
    except (ValueError,OSError,KeyError,subprocess.CalledProcessError) as exc:
        parser.exit(1,str(exc)+'\n')
