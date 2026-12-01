"""ELAINE EDIÇÃO YOUTUBE · executor das etapas.
Uso (na pasta da edição, com projeto.json; ou ELAINE_PROJETO=caminho):
  python rodar.py analisar          transcrição + câmera/slide + mouse nos slides
  python rodar.py plano             EDL (edl.md, edl.csv, capitulos.txt) + props das legendas
  python rodar.py preview LT1 L07   frames de checkpoint em preview/
  python rodar.py render [sufixo]   overlays, peças, câmera nos slides, áudio, final e verificação
Pare no checkpoint: só rode `render` depois do ok humano na EDL e nos frames."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from projeto import CFG, RM, W, REPO  # noqa: E402

def py(script, *args):
    print(f'== {script} {" ".join(args)}', flush=True)
    subprocess.run([sys.executable, '-X', 'utf8', str(AQUI / script), *args], check=True)

def overlays():
    O = W / 'overlays'; O.mkdir(exist_ok=True); R = W / 'remotion'
    opts = ['--codec=prores', '--prores-profile=4444', '--pixel-format=yuva444p10le', '--image-format=png', '--gl=angle', '--log=error']
    npx = 'npx.cmd' if os.name == 'nt' else 'npx'
    jobs = [('LowerThirdBasico', R / 'LT.json', O / 'LT.mov')]
    jobs += [('LegendaElaineYoutube', j, O / f'{j.stem}.mov') for j in sorted(R.glob('*.json')) if j.stem != 'LT']
    for comp, props, out in jobs:
        # refaz só o que mudou desde o último render
        if out.exists() and out.stat().st_mtime > props.stat().st_mtime: continue
        subprocess.run([npx, 'remotion', 'render', 'src/index.ts', comp, str(out), f'--props={props}', *opts], cwd=RM, check=True)
        print('overlay', out.name, flush=True)

def camera_paralela(k=4):
    import json
    N = json.load(open(W / 'plano.json', encoding='utf-8'))['out_frames']
    step = -(-N // k)
    def um(i):
        a, b = i * step, min(N, (i + 1) * step)
        code = (f"import sys; sys.path.insert(0, r'{AQUI}'); import camera_slides as C; "
                f"C.render({a}, {b}, out=C.W / 'cam_{i}.mp4')")
        subprocess.run([sys.executable, '-X', 'utf8', '-c', code], check=True)
    with ThreadPoolExecutor(k) as ex: list(ex.map(um, range(k)))
    (W / 'cam.txt').write_text(''.join(f"file 'cam_{i}.mp4'\n" for i in range(k)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'cam.txt', '-c', 'copy', 'video_camera.mp4'], cwd=W, check=True)

if __name__ == '__main__':
    etapa = sys.argv[1] if len(sys.argv) > 1 else ''
    if etapa == 'analisar':
        py('transcrever.py'); py('planos.py'); py('detectar_mouse.py')
        print('Revise work/transcricao.txt e escreva as legendas/capítulos no projeto.json.')
    elif etapa == 'plano':
        py('plano.py'); py('props.py'); py('edl_md.py')
    elif etapa == 'preview':
        py('preview.py', *sys.argv[2:])
    elif etapa == 'render':
        suf = sys.argv[2:3]
        overlays()
        py('render_pecas.py')
        py('camera_slides.py', 'plan'); camera_paralela()
        py('render_audio.py')
        py('render_final.py', *suf); py('verificar.py', *suf)
    else:
        print(__doc__)
