"""Verificação do final: durações, streams, um frame de cada overlay e frames nas emendas/transições."""
import json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # BASE, W, SRC, SONS, RM, CFG, AJ, REPO, fps_fonte, nome_final
V = BASE / 'verificacao'; V.mkdir(exist_ok=True)
FINAL = nome_final(_s.argv[1] if len(_s.argv) > 1 else '')
p = json.load(open(W / 'plano.json', encoding='utf-8')); NUM, DEN = p['fps']; F = NUM / DEN
info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,sample_rate,channels,duration,nb_frames:format=duration',
                                  '-of', 'json', str(FINAL)], capture_output=True, text=True).stdout)
print(json.dumps(info, indent=1))
print('esperado', p['out_frames'], 'frames =', p['out_frames'] / F, 's')
fnt = ImageFont.truetype('arial.ttf', 22)
def grab(t, nome, rot):
    f = V / f'{nome}.jpg'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.4f}', '-i', str(FINAL), '-frames:v', '1', '-vf', 'scale=640:-1', str(f)], check=True)
    im = Image.open(f); d = ImageDraw.Draw(im); d.rectangle([0, 0, 260, 28], fill='black'); d.text((5, 3), rot, fill='yellow', font=fnt); return im
def sheet(ims, nome, cols=4):
    w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * h))
    for i, im in enumerate(ims): S.paste(im, ((i % cols) * w, (i // cols) * h))
    S.save(V / nome, quality=85)
# um frame de cada overlay (perto do fim, texto completo)
ims = [grab(l['out_in'] / F + 2.5, l['id'], f"{l['id']} {l['out_in']/F:.1f}s") for l in p['lower']]
for g in p['legendas']:
    t = g['out_end'] / F - 0.35
    ims.append(grab(t, g['id'], f"{g['id']} {t:.1f}s"))
sheet(ims[:13], 'overlays_1.jpg'); sheet(ims[13:], 'overlays_2.jpg')
# transições: 3 frames em volta de cada uma
ims = []
for k, tr in enumerate(p['transicoes']):
    for d in (-4, 0, 3):
        t = (tr['out'] + d + 0.5) / F
        ims.append(grab(t, f'tr{k}_{d}', f"{tr['tipo']} {d:+d}f"))
sheet(ims, 'transicoes.jpg', cols=6)
print('ok')
