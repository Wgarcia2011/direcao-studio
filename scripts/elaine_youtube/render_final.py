"""Composição final: vídeo cortado + cor + overlays ProRes 4444 nos tempos do plano + áudio final."""
import json, subprocess
from pathlib import Path
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # BASE, W, SRC, SONS, RM, CFG, AJ, REPO, fps_fonte, nome_final
O = W / 'overlays'
p = json.load(open(W / 'plano.json', encoding='utf-8')); NUM, DEN = p['fps']; F = NUM / DEN
FINAL = nome_final(_s.argv[1] if len(_s.argv) > 1 else '')
ov = [(O / 'LT.mov', l['out_in']) for l in p['lower']] + [(O / f"{g['id']}.mov", g['out_in']) for g in p['legendas']]
cmd = ['ffmpeg', '-v', 'error', '-stats', '-y', '-i', str(W / 'video_camera.mp4' if (W / 'video_camera.mp4').exists() else W / 'video_cortado.mp4'), '-i', str(W / 'audio_final.wav')]
for f, o in ov:
    assert f.exists(), f
    cmd += ['-itsoffset', f'{o / F:.6f}', '-i', str(f)]
fc = ['[0:v]eq=contrast=1.08:saturation=1.15,unsharp=5:5:0.6:5:5:0.0[b0]']
for k in range(len(ov)):
    fc.append(f'[b{k}][{k + 2}:v]overlay=eof_action=pass:repeatlast=0:format=auto[b{k + 1}]')
fc.append(f'[b{len(ov)}]format=yuv420p[v]')
cmd += ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '1:a',
        '-c:v', 'h264_nvenc', '-preset', 'p7', '-tune', 'hq', '-rc', 'vbr', '-cq', str(AJ['cq_final']), '-b:v', '0',
        '-maxrate', '30M', '-bufsize', '60M', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', f'{NUM}/{DEN}',
        '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', str(FINAL)]
subprocess.run(cmd, check=True)
print('ok', FINAL)
