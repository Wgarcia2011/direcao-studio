"""Detecta, nos slides, onde o apresentador mexe (cursor e riscos) quadro a quadro na FONTE.
Saída: work/atividade.npz com, por frame da fonte: cena (troca de slide), n (pixels alterados), cx, cy (centro 0..1)."""
import subprocess, numpy as np
from pathlib import Path
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # BASE, W, SRC, SONS, RM, CFG, AJ, REPO, fps_fonte, nome_final

w, h = 480, 270
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                        stdout=subprocess.PIPE, bufsize=10**7)
prev = None
cena, n, cx, cy, bx = [], [], [], [], []
freq = np.zeros((h, w), np.int32)
ys, xs = np.mgrid[0:h, 0:w]
while True:
    b = proc.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    f = np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.int16)
    if prev is None:
        cena.append(1); n.append(0); cx.append(.5); cy.append(.5); bx.append((0, 0, 0, 0)); prev = f; continue
    d = np.abs(f - prev).max(axis=2)
    m = d > 28
    m[int(h * .93):, :] = False      # barra de controle do PowerPoint (canto inferior)
    frac = m.mean()
    cena.append(1 if frac > 0.05 else 0)
    c = int(m.sum())
    if 0 < c and frac <= 0.05:
        freq += m
        yy, xx = ys[m], xs[m]
        n.append(c); cx.append(xx.mean() / w); cy.append(yy.mean() / h)
        bx.append((xx.min() / w, yy.min() / h, xx.max() / w, yy.max() / h))
    else:
        n.append(0); cx.append(.5); cy.append(.5); bx.append((0, 0, 0, 0))
    prev = f
np.savez_compressed(W / 'atividade.npz', cena=np.array(cena, np.int8), n=np.array(n, np.int32),
                    cx=np.array(cx, np.float32), cy=np.array(cy, np.float32), bx=np.array(bx, np.float32), freq=freq)
print('frames', len(n))
