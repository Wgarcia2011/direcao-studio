"""Renderiza o vídeo cortado (sem overlays) em peças e concatena.
Cada peça é um trecho contíguo da fonte com um único tratamento: normal, zoom 115%,
ou meia-transição (saída/entrada) zoomin ou hblur. Áudio fica para render_audio.py."""
import json, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # BASE, W, SRC, SONS, RM, CFG, AJ, REPO, fps_fonte, nome_final
P = W / 'pecas'; P.mkdir(exist_ok=True)
p = json.load(open(W / 'plano.json', encoding='utf-8'))
NUM, DEN = p['fps']; F = NUM / DEN
keep = p['keep']
TR = 6  # frames de cada meia-transição

# fronteiras no tempo de saída
bounds = {0, p['out_frames']}
acc = 0
for a, b in keep:
    bounds.add(acc); acc += b - a; bounds.add(acc)
for a, b, s in p['zoom']: bounds |= {a, b}
trans = {}
for t in p['transicoes']:
    o = t['out']
    bounds |= {o - TR, o, o + TR}
    trans[(o - TR, o)] = ('out', t['tipo']); trans[(o, o + TR)] = ('in', t['tipo'])
bounds = sorted(b for b in bounds if 0 <= b <= p['out_frames'])

def out2src(o):
    acc = 0
    for a, b in keep:
        if o < acc + (b - a): return a + (o - acc)
        acc += b - a
    raise ValueError(o)
def contiguous(o1, o2):
    return out2src(o2 - 1) - out2src(o1) == o2 - o1 - 1
def zoom_at(o): return any(a <= o < b for a, b, s in p['zoom'])

pecas = []
for o1, o2 in zip(bounds, bounds[1:]):
    if o2 <= o1: continue
    # garante contiguidade (uma emenda dentro de uma meia-transição quebra a peça)
    start = o1
    for o in range(o1 + 1, o2 + 1):
        if o == o2 or out2src(o) != out2src(o - 1) + 1:
            pecas.append({'o1': start, 'o2': o, 's': out2src(start), 'zoom': zoom_at(start),
                          'tr': next((v for (a, b), v in trans.items() if a <= start < b), None),
                          'tr_pos': None})
            start = o
for pc in pecas:
    if pc['tr']:
        a = next(a for (a, b) in trans if a <= pc['o1'] < b)
        pc['tr_off'] = pc['o1'] - a  # deslocamento dentro da meia-transição
assert sum(pc['o2'] - pc['o1'] for pc in pecas) == p['out_frames']

_zc = AJ['zoom_camera']; _cw = int(round(1920 / _zc / 2)) * 2; _ch = int(round(1080 / _zc / 2)) * 2
Z = f'crop={_cw}:{_ch}:{(1920 - _cw) // 2}:{min(40, 1080 - _ch)},scale=1920:1080:flags=lanczos'
def vf(pc):
    n = pc['o2'] - pc['o1']
    parts = []
    if pc['zoom'] and not pc['tr']: parts.append(Z)
    if pc['tr']:
        lado, tipo = pc['tr']; off = pc.get('tr_off', 0)
        # progresso 0..1 em direção ao corte: saída cresce, entrada decresce
        def prog(i):
            k = (off + i + 1) / TR
            return k if lado == 'out' else 1 - (off + i) / TR
        cmds = []
        for i in range(n):
            g = prog(i)
            t = i / F
            if tipo == 'zoomin':
                cmds.append(f'{t:.4f} gblur sigma {0.1 + 10 * g * g:.2f}')
            else:
                cmds.append(f'{t:.4f} gblur sigma {0.1 + 60 * g * g:.2f}')
        if tipo == 'zoomin':
            z0 = 1.15 if pc['zoom'] else 1.0
            zs = '+'.join([])  # zoom por frame via zoompan
            # z(on) = z0 * (1 + 0.35*g^2)
            if lado == 'out':
                zexp = f"{z0}*(1+0.35*pow(({off}+on+1)/{TR},2))"
            else:
                zexp = f"{z0}*(1+0.35*pow(1-({off}+on)/{TR},2))"
            parts.append(f"zoompan=z='{zexp}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps={NUM}/{DEN}")
        sv = '0.01' if tipo == 'hblur' else '-1'
        parts.append("sendcmd=c='" + ';'.join(cmds) + f"',gblur=sigma=0.1:sigmaV={sv}")
    parts.append('tpad=stop_mode=clone:stop=8,format=yuv420p')
    return ','.join(parts)

def render(i_pc):
    i, pc = i_pc
    out = P / f'{i:04d}.mp4'
    n = pc['o2'] - pc['o1']
    if out.exists() and out.stat().st_size > 0: return
    ss = pc['s'] * DEN / NUM
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{ss:.6f}', '-i', SRC, '-an', '-frames:v', str(n),
           '-vf', vf(pc), '-r', f'{NUM}/{DEN}', '-c:v', 'h264_nvenc', '-preset', 'p5', '-rc', 'vbr', '-cq', '13', '-b:v', '0',
           '-g', '60', '-bf', '0', '-video_track_timescale', str(NUM), str(out) + '.tmp.mp4']
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f'peça {i}: {r.stderr[-800:]}')
    got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries',
                              'stream=nb_read_frames', '-of', 'csv=p=0', str(out) + '.tmp.mp4'], capture_output=True, text=True).stdout.strip())
    if got != n: raise RuntimeError(f'peça {i}: {got} frames, esperado {n}')
    os.replace(str(out) + '.tmp.mp4', out)

if __name__ == '__main__':
    print(len(pecas), 'peças;', sum(1 for x in pecas if x['zoom']), 'com zoom;', sum(1 for x in pecas if x['tr']), 'de transição', flush=True)
    if '--dry' in sys.argv: sys.exit()
    done = 0
    with ThreadPoolExecutor(4) as ex:
        for _ in ex.map(render, enumerate(pecas)):
            done += 1
            if done % 50 == 0: print(done, flush=True)
    with open(W / 'pecas.txt', 'w') as f:
        for i in range(len(pecas)): f.write(f"file 'pecas/{i:04d}.mp4'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(W / 'pecas.txt'), '-c', 'copy',
                    str(W / 'video_cortado.mp4')], check=True, cwd=W)
    print('ok video_cortado.mp4')
