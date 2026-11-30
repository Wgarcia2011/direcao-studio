"""Áudio final: cortes com precisão de amostra (iguais aos do vídeo), fades de 6 ms nas emendas,
afftdn, SFX nos tempos do plano e loudnorm −14 LUFS em 2 passadas."""
import json, re, subprocess, wave
import numpy as np
from pathlib import Path
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # BASE, W, SRC, SONS, RM, CFG, AJ, REPO, fps_fonte, nome_final

SR = 48000
assert SONS and SONS.exists(), 'defina "sons" no projeto.json (pasta com pop.wav, impacto.wav, whoosh.wav)'
p = json.load(open(W / 'plano.json', encoding='utf-8')); NUM, DEN = p['fps']
def smp(f): return int(round(f * DEN / NUM * SR))

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).reshape(-1, 2)
fade = int(0.006 * SR); ramp = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
parts = []
for fa, fb in p['keep']:
    seg = a[smp(fa):smp(fb)].copy()
    if len(seg) > 2 * fade:
        seg[:fade] *= ramp; seg[-fade:] *= ramp[::-1]
    parts.append(seg)
fala = np.concatenate(parts)
alvo = smp(p['out_frames'])
fala = np.pad(fala, ((0, max(0, alvo - len(fala))), (0, 0)))[:alvo]
print('amostras', len(fala), 'duração', len(fala) / SR)

def wav_write(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())
wav_write(W / 'fala_cortada.wav', fala)
# redução de ruído suave
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(W / 'fala_cortada.wav'), '-af', 'afftdn=nr=10:nf=-45:tn=1',
                '-c:a', 'pcm_f32le', str(W / 'fala_limpa.wav')], check=True)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(W / 'fala_limpa.wav'), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
mix = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()[:alvo]

def load(nome):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(SONS / nome), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).reshape(-1, 2).copy()
    return x / max(1e-6, np.abs(x).max())
SFX = {'pop': (load('pop.wav'), -15), 'hit': (load('impacto.wav'), -13), 'whoosh': (load('whoosh.wav'), -15),
       'whoosh_leve': (load('whoosh.wav'), -21)}
for s in p['sfx']:
    x, db = SFX[s['tipo']]
    i = max(0, smp(s['out']))
    j = min(len(mix), i + len(x))
    mix[i:j] += x[:j - i] * (10 ** (db / 20))
wav_write(W / 'mix.wav', mix)

# loudnorm 2 passadas
alvo_ln = 'I=-14:TP=-1.5:LRA=11'
log = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(W / 'mix.wav'), '-af', f'loudnorm={alvo_ln}:print_format=json', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
m = json.loads(log[log.rindex('{'):log.rindex('}') + 1])
print('medido', m['input_i'], m['input_tp'], m['input_lra'])
af = (f"loudnorm={alvo_ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(W / 'mix.wav'), '-af', af, '-c:a', 'pcm_s24le', str(W / 'audio_final.wav')], check=True)
log = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(W / 'audio_final.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
print('final:', ' '.join(re.findall(r'(I:\s+[-\d.]+ LUFS|Peak:\s+[-\d.]+ dBFS)', log[-1500:])))
