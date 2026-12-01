"""Câmera virtual nos slides: zoom ~1,65x seguindo o cursor e os riscos do apresentador.
Uso: camera_slides.py plan            -> work/camera.npy (z, cx, cy por frame de saída)
     camera_slides.py render [o1 o2]   -> aplica sobre work/video_cortado.mp4 (trecho = prévia)"""
import json, subprocess, sys
import numpy as np
from pathlib import Path
from scipy.ndimage import gaussian_filter1d, median_filter
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # BASE, W, SRC, SONS, RM, CFG, AJ, REPO, fps_fonte, nome_final

p = json.load(open(W / 'plano.json', encoding='utf-8')); NUM, DEN = p['fps']; F = NUM / DEN
ZMAX = AJ['zoom_slide']
keep = p['keep']; N = p['out_frames']
o2s = np.concatenate([np.arange(a, b) for a, b in keep])[:N]

def plan():
    a = np.load(W / 'atividade.npz'); n, cx, cy, cena = a['n'], a['cx'], a['cy'], a['cena']
    S = len(n)
    s = np.minimum(o2s, S - 1)
    kind = np.array(['?'] * S, object)
    for r in json.load(open(W / 'planos_runs.json')): kind[int(r['s'] * F):int(r['e'] * F) + 1] = r['k']
    # janelas com a câmera do professor em miniatura (PiP) no slide: movimento contínuo no quadro à esquerda
    pipbox = (n > 0) & (cx < 0.22) & (cy > 0.2) & (cy < 0.8)
    pipdens = np.convolve(pipbox.astype(float), np.ones(60) / 60, 'same')
    pip = np.convolve((pipdens > 0.45).astype(float), np.ones(61), 'same') > 0
    ok = (kind[s] == 'slide') & ~pip[s]
    for t in p['transicoes']:
        ok[max(0, t['out'] - 12):t['out'] + 12] = False
    ev = ok & (n[s] >= 4)
    # engajado: >= 6 eventos numa janela de 1 s
    dens = np.convolve(ev.astype(float), np.ones(31), 'same')
    eng = (dens >= 6) & ok
    # segmentos: troca de slide, mudança câmera/slide, transições
    brk = np.zeros(N, bool); brk[0] = True
    brk[1:] |= (ok[1:] != ok[:-1])
    brk |= (cena[s] == 1) & ok
    seg_id = np.cumsum(brk)
    # preenche buracos < 2 s e remove engajamentos < 1,5 s (dentro do segmento)
    def runs(mask):
        r, i = [], 0
        while i < N:
            if mask[i]:
                j = i
                while j < N and mask[j] and seg_id[j] == seg_id[i]: j += 1
                r.append([i, j]); i = j
            else: i += 1
        return r
    rr = runs(eng)
    for (a1, b1), (a2, b2) in zip(rr, rr[1:]):
        if a2 - b1 < 2.0 * F and seg_id[a2] == seg_id[b1 - 1]: eng[b1:a2] = True
    for a1, b1 in runs(eng):
        if b1 - a1 < 1.5 * F: eng[a1:b1] = False
        else: eng[b1:min(N, b1 + int(0.8 * F))] &= (seg_id[b1:min(N, b1 + int(0.8 * F))] == seg_id[a1]) & ok[b1:min(N, b1 + int(0.8 * F))]
    # centro: segura o último evento; mediana + gaussiana por segmento
    X = np.full(N, .5, np.float32); Y = np.full(N, .5, np.float32); Z = np.ones(N, np.float32)
    for sid in np.unique(seg_id):
        idx = np.where(seg_id == sid)[0]
        if not ok[idx[0]]: continue
        e = ev[idx] & eng[idx]
        if not e.any(): continue
        px, py = cx[s[idx]].copy(), cy[s[idx]].copy()
        lastx, lasty = px[np.argmax(e)], py[np.argmax(e)]
        for k in range(len(idx)):
            if e[k]: lastx, lasty = px[k], py[k]
            px[k], py[k] = lastx, lasty
        px = gaussian_filter1d(median_filter(px, size=13, mode='nearest'), 0.55 * F, mode='nearest')
        py = gaussian_filter1d(median_filter(py, size=13, mode='nearest'), 0.55 * F, mode='nearest')
        zt = np.where(eng[idx], ZMAX, 1.0).astype(np.float32)
        z = gaussian_filter1d(zt, 0.22 * F, mode='nearest')
        z = np.where(zt.max() > 1, z, 1.0)
        X[idx], Y[idx], Z[idx] = px, py, z
    Z = np.clip(Z, 1.0, ZMAX)
    hw, hh = 0.5 / Z, 0.5 / Z
    X = np.clip(X, hw, 1 - hw); Y = np.clip(Y, hh, 1 - hh)
    np.save(W / 'camera.npy', np.stack([Z, X, Y], 1))
    zz = Z > 1.01
    print(f'zoom em {zz.sum() / F:.0f} s de slide; trechos:', int(((zz[1:]) & ~zz[:-1]).sum()))

def render(o1=0, o2=N, out=None):
    import cv2
    cam = np.load(W / 'camera.npy')
    out = out or W / 'video_camera.mp4'
    Wd, Hd = 1920, 1080
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, (o1 - 0.25) / F):.6f}', '-i', str(W / 'video_cortado.mp4'), '-frames:v', str(o2 - o1),
                            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10**8)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{Wd}x{Hd}', '-r', f'{NUM}/{DEN}', '-i', '-',
                            '-c:v', 'h264_nvenc', '-preset', 'p5', '-rc', 'vbr', '-cq', '12', '-b:v', '0', '-pix_fmt', 'yuv420p',
                            '-video_track_timescale', str(NUM), str(out)], stdin=subprocess.PIPE)
    fs = Wd * Hd * 3
    for o in range(o1, o2):
        b = dec.stdout.read(fs)
        if len(b) < fs: raise RuntimeError(f'faltou frame {o}')
        z, x, y = cam[o]
        if z > 1.001:
            f = np.frombuffer(b, np.uint8).reshape(Hd, Wd, 3)
            M = np.float32([[z, 0, Wd / 2 - z * x * Wd], [0, z, Hd / 2 - z * y * Hd]])
            b = cv2.warpAffine(f, M, (Wd, Hd), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes()
        enc.stdin.write(b)
        if (o - o1) % 3000 == 0: print(o, flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()
    print('ok', out)

if __name__ == '__main__':
    if sys.argv[1] == 'plan': plan()
    else:
        a = [int(x) for x in sys.argv[2:4]] if len(sys.argv) > 3 else [0, N]
        render(*a, out=(W / 'prev_camera.mp4') if len(sys.argv) > 3 else None)
