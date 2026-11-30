"""Frames de checkpoint: fonte (com corte/zoom do plano) + still do Remotion."""
import json, subprocess, sys
from pathlib import Path
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # BASE, W, SRC, SONS, RM, CFG, AJ, REPO, fps_fonte, nome_final
R = W / 'remotion'; PV = BASE / 'preview'
p = json.load(open(W / 'plano.json', encoding='utf-8')); F = p['fps'][0] / p['fps'][1]
keep = p['keep']
def out2src(o):
    acc = 0
    for a, b in keep:
        if o < acc + (b - a): return a + (o - acc)
        acc += b - a
def zoom_at(o): return any(a <= o < b for a, b, s in p['zoom'])
_zc = AJ['zoom_camera']; _cw = int(round(1920 / _zc / 2)) * 2; _ch = int(round(1080 / _zc / 2)) * 2
ZF = f"crop={_cw}:{_ch}:{(1920 - _cw) // 2}:{min(40, 1080 - _ch)},scale=1920:1080:flags=lanczos,"
GRADE = "eq=contrast=1.08:saturation=1.15,unsharp=5:5:0.6:5:5:0.0"
def frame(nome, o, still):
    s = out2src(o) / F
    vf = (ZF if zoom_at(o) else '') + GRADE
    base = PV / f'{nome}_base.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.4f}', '-i', SRC, '-frames:v', '1', '-vf', vf, str(base)], check=True)
    out = PV / f'{nome}.jpg'
    if still:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(base), '-i', str(still), '-filter_complex', 'overlay', '-q:v', '2', str(out)], check=True)
    else:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(base), '-q:v', '2', str(out)], check=True)
    base.unlink()
    print(nome, f'saída {o/F:.2f}s  fonte {s:.2f}s  zoom={zoom_at(o)}')
def still(entry, comp, props, rel_s, nome):
    png = R / f'{nome}_still.png'
    subprocess.run(['npx.cmd', 'remotion', 'still', entry, comp, str(png), f'--props={props}', f'--frame={int(rel_s*30)}', '--gl=angle', '--log=error'], cwd=RM, check=True)
    return png
for lid in sys.argv[1:]:
    if lid.startswith('LT'):
        l = next(x for x in p['lower'] if x['id'] == lid)
        png = still('src/index.ts', 'LowerThirdBasico', R / 'LT.json', 2.5, lid)
        frame(f'{lid}', l['out_in'] + round(2.5 * F), png)
    else:
        g = next(x for x in p['legendas'] if x['id'] == lid)
        rel = (g['out_end'] - g['out_in']) / F - 0.35
        png = still('src/index.ts', 'LegendaElaineYoutube', R / f'{lid}.json', rel, lid)
        frame(f'{lid}', g['out_in'] + round(rel * F), png)
