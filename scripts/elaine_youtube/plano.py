"""ELAINE EDIÇÃO YOUTUBE · gera o plano de edição (EDL): cortes de pausa, zooms, legendas,
lower thirds, transições, SFX e capítulos. Tudo em frames do fps exato da fonte.
Saída: work/plano.json, edl.md, edl.csv, capitulos.txt"""
import json, re, subprocess, csv
from fractions import Fraction
from pathlib import Path

import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # BASE, W, SRC, SONS, RM, CFG, AJ, REPO, fps_fonte, nome_final
FPS, DUR = fps_fonte()
NFR = int(DUR * FPS)  # frames da fonte
WORK = W

def fr(t):  # segundos -> frame mais próximo
    return int(round(t * FPS))
def sec(f):
    return float(f / FPS)

# ---------------- 1. Cortes de pausa ----------------
PAUSA_MIN, MARGEM_IN, MARGEM_OUT, NOISE = AJ['pausa_min'], AJ['margem_in'], AJ['margem_out'], AJ['ruido_db']
log = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(WORK / 'audio16k.wav'), '-af',
                      f'silencedetect=noise={NOISE}dB:d={PAUSA_MIN}', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
words = [w for s in json.load(open(WORK / 'transcricao.json', encoding='utf-8'))['segments'] for w in s['words']]
cuts = []
for a, b in zip(starts, ends):
    ca, cb = fr(a + MARGEM_IN), fr(b - MARGEM_OUT)
    if cb - ca >= fr(0.18):
        cuts.append((ca, cb))
keep = []  # [fa, fb) em frames da fonte
cur = 0
for ca, cb in cuts:
    if ca > cur: keep.append([cur, ca])
    cur = cb
if cur < NFR: keep.append([cur, NFR])

def src2out(f):
    """frame da fonte -> frame de saída (se cair num corte, vai para o início do próximo trecho)."""
    acc = 0
    for a, b in keep:
        if f < a: return acc
        if f < b: return acc + f - a
        acc += b - a
    return acc
OUT_NFR = sum(b - a for a, b in keep)

# ---------------- 2. Planos (câmera x slide) ----------------
runs = json.load(open(WORK / 'planos_runs.json'))
def is_cam(t):
    return any(r['k'] == 'cam' and r['s'] <= t < r['e'] for r in runs)

# ---------------- 3. Legendas (tempos de fala da fonte) ----------------
def wt(txt, near):
    """início da palavra mais próxima de `near` que começa com txt."""
    c = [w for w in words if w['w'].lower().strip(',.?!').startswith(txt.lower()) and abs(w['s'] - near) < 3]
    if not c: raise SystemExit(f'palavra {txt!r} não achada perto de {near}')
    return min(c, key=lambda w: abs(w['s'] - near))['s']
def we(txt, near):
    c = [w for w in words if w['w'].lower().strip(',.?!').startswith(txt.lower()) and abs(w['s'] - near) < 3]
    return min(c, key=lambda w: abs(w['s'] - near))['e']

# (id, lado, [(texto, tipo, palavra-gatilho, tempo aprox)], (palavra final, tempo), hit, motivo)
# tipo: n = linha comum branca; k = palavra-chave verde grande
LEG = [(g['id'], g['lado'], [tuple(l) for l in g['linhas']], tuple(g['fim']), g.get('hit', False), g.get('motivo', ''))
       for g in CFG['legendas']]
HOLD = AJ['segura_legenda']  # segura depois da última palavra
legendas = []
for lid, lado, linhas, (wend, tend), hit, motivo in LEG:
    ls = []
    for txt, tipo, gat, tap in linhas:
        ls.append({'txt': txt, 'tipo': tipo, 'src': wt(gat, tap)})
    src_end = we(wend, tend) + HOLD
    src_in = ls[0]['src'] - 0.05
    run = next((r for r in runs if r['k'] == 'cam' and r['s'] <= src_in < r['e']), None)
    if run is None:
        print('AVISO fora da câmera:', lid, src_in)
    elif src_end > run['e'] - 0.1:
        src_end = run['e'] - 0.1  # corta seco antes do slide entrar
    o_in = src2out(fr(src_in)); o_end = src2out(fr(src_end))
    for l in ls: l['out'] = src2out(fr(l['src']))
    legendas.append({'id': lid, 'lado': lado, 'linhas': ls, 'src_in': src_in, 'src_end': src_end,
                     'out_in': o_in, 'out_end': max(o_end, o_in + fr(1.6)), 'hit': hit, 'motivo': motivo})

legendas.sort(key=lambda g: g['out_in'])
for g, h in zip(legendas, legendas[1:]):
    if g['out_end'] > h['out_in'] - fr(0.15):
        g['out_end'] = h['out_in'] - fr(0.15)
    assert g['out_end'] - g['out_in'] >= fr(1.2), ('legenda curta demais', g['id'], h['id'])

# ---------------- 4. Lower thirds ----------------
LT = [(l['id'], l['inicio'], l['fim'], l.get('motivo', '')) for l in CFG.get('lower_thirds', [])]
lower = [{'id': i, 'src_in': a, 'src_end': b, 'out_in': src2out(fr(a)), 'out_end': src2out(fr(b)), 'motivo': m} for i, a, b, m in LT]
for l in lower:
    for g in legendas:
        assert g['out_end'] <= l['out_in'] or g['out_in'] >= l['out_end'], ('colisão LT', l['id'], g['id'])

# ---------------- 5. Capítulos e transições ----------------
CAP = [tuple(c) for c in CFG.get('capitulos', [])]
_snap_cache = WORK / 'snap_cache.json'
_snap = json.load(open(_snap_cache)) if _snap_cache.exists() else {}
def snap_boundary(t):
    """ajusta o instante para o primeiro frame do novo plano (maior salto do scdet em ±1,2 s)."""
    k = f'{t:.2f}'
    if k not in _snap:
        a = max(0.0, t - 1.2)
        log = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', '2.4', '-i', SRC, '-an', '-vf',
                              'scale=320:-1,scdet=threshold=1,metadata=print:file=-', '-f', 'null', '-'],
                             capture_output=True, text=True).stdout
        best, bt = -1.0, t
        cur_t = None
        for line in log.splitlines():
            m = re.search(r'pts_time:([\d.]+)', line)
            if m: cur_t = float(m.group(1))
            m = re.search(r'lavfi\.scd\.score=([\d.]+)', line)
            if m and cur_t is not None and float(m.group(1)) > best:
                best, bt = float(m.group(1)), a + cur_t
        _snap[k] = bt
        json.dump(_snap, open(_snap_cache, 'w'))
    return _snap[k]
capitulos, transicoes = [], []
kinds = ['zoomin', 'hblur']
for t, nome, tr in CAP:
    if tr: t = snap_boundary(t)
    o = src2out(fr(t))
    if nome: capitulos.append({'src': t, 'out': o, 'nome': nome})
    if tr:
        transicoes.append({'src': t, 'out': o, 'tipo': kinds[len(transicoes) % 2], 'motivo': 'troca de tópico'})

# ---------------- 6. Zooms (só na câmera) ----------------
# Regra: 115% durante cada legenda (frase de ênfase); fora delas, alterna 100/115 a cada
# 3-5 s, preferindo as emendas dos jump cuts. Nunca dá zoom em slide.
cut_out = sorted({src2out(b) for a, b in keep})  # emendas no tempo de saída
def out2src(o):
    acc = 0
    for a, b in keep:
        if o < acc + (b - a): return a + (o - acc)
        acc += b - a
    return keep[-1][1]
leg_iv = [(g['out_in'], g['out_end']) for g in legendas]
trans_out = {t['out'] for t in transicoes}
zoom = []  # [o_a, o_b, escala]
o, state, since = 0, 1.0, 0
step = fr(0.5)
blocks = []
while o < OUT_NFR:
    t = sec(out2src(o))
    cam = is_cam(t)
    in_leg = any(a <= o < b for a, b in leg_iv)
    blocks.append((o, cam, in_leg)); o += 1
# percorre frame a frame para decidir estado
z = [1.0] * OUT_NFR
held = 0; s = 1.0
cutset = set(cut_out)
for o, cam, in_leg in blocks:
    if not cam:
        s = 1.0; held = 0
    elif in_leg:
        if s != 1.15: s = 1.15; held = 0
    else:
        if held >= fr(3.0) and (o in cutset or held >= fr(5.0)):
            s = 1.0 if s == 1.15 else 1.15; held = 0
    z[o] = s; held += 1
# remove trechos de zoom curtos demais (< 1,2 s), exceto nas legendas
runs_z = []
for o, v in enumerate(z):
    if runs_z and runs_z[-1][2] == v: runs_z[-1][1] = o + 1
    else: runs_z.append([o, o + 1, v])
for r in runs_z:
    if r[2] == 1.15 and r[1] - r[0] < fr(1.2) and not any(a <= r[0] < b for a, b in leg_iv):
        r[2] = 1.0
merged = []
for r in runs_z:
    if merged and merged[-1][2] == r[2]: merged[-1][1] = r[1]
    else: merged.append(list(r))
zoom = [r for r in merged if r[2] != 1.0]

# ---------------- 7. SFX ----------------
sfx = []
for g in legendas:
    sfx.append({'out': g['out_in'], 'tipo': 'pop', 'motivo': f"entrada {g['id']}"})
    if g['hit']:
        k = next(l for l in g['linhas'] if l['tipo'] == 'k')
        sfx.append({'out': k['out'], 'tipo': 'hit', 'motivo': f"ênfase {g['id']}: {k['txt']}"})
for t in transicoes:
    sfx.append({'out': t['out'] - fr(0.25), 'tipo': 'whoosh', 'motivo': f"transição {t['tipo']}"})
for l in lower:
    sfx.append({'out': l['out_in'], 'tipo': 'whoosh_leve', 'motivo': f"entrada {l['id']}"})
sfx.sort(key=lambda x: x['out'])

plano = {'fps': [FPS.numerator, FPS.denominator], 'src_frames': NFR, 'out_frames': OUT_NFR, 'keep': keep, 'cuts': cuts,
         'legendas': legendas, 'lower': lower, 'zoom': zoom, 'transicoes': transicoes,
         'capitulos': capitulos, 'sfx': sfx}
json.dump(plano, open(WORK / 'plano.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------- 8. EDL legível ----------------
def tc(f):
    s = sec(f); m, s = divmod(s, 60); h, m = divmod(int(m), 60)
    return f'{h:d}:{int(m):02d}:{s:05.2f}' if h else f'{int(m):02d}:{s:05.2f}'
def ts(t):
    m, s = divmod(t, 60); return f'{int(m):02d}:{s:05.2f}'
rows = []
for ca, cb in cuts:
    rows.append((src2out(ca), 'corte de pausa', f'{ts(sec(ca))}–{ts(sec(cb))} na fonte ({sec(cb-ca):.2f} s)', 'pausa > 0,4 s'))
for g in legendas:
    txt = ' / '.join(l['txt'] for l in g['linhas'])
    rows.append((g['out_in'], 'legenda', f"{txt} · {g['lado']} · até {tc(g['out_end'])}", g['motivo']))
for l in lower:
    rows.append((l['out_in'], 'lower third', f"{' / '.join(x for x in (CFG['lower_third']['nome'], CFG['lower_third']['linha2'], CFG['lower_third'].get('linha3')) if x)} · até {tc(l['out_end'])}", l['motivo']))
for a, b, sc in zoom:
    rows.append((a, 'zoom 115%', f'até {tc(b)}', 'ênfase/ritmo na câmera'))
for t in transicoes:
    rows.append((t['out'], f"transição {t['tipo']}", f"fonte {ts(t['src'])}", t['motivo']))
for s in sfx:
    rows.append((s['out'], f"SFX {s['tipo']}", '', s['motivo']))
for c in capitulos:
    rows.append((c['out'], 'capítulo', c['nome'], ''))
rows.sort(key=lambda r: (r[0], r[1]))
with open(BASE / 'edl.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['saida', 'tipo', 'detalhe', 'motivo'])
    for r in rows: w.writerow([tc(r[0]), r[1], r[2], r[3]])
cap_txt = '\n'.join(f"{tc(c['out']).split('.')[0]} {c['nome']}" for c in capitulos)
(BASE / 'capitulos.txt').write_text(cap_txt + '\n', encoding='utf-8')
print(f'fonte {ts(DUR)} -> saída {ts(sec(OUT_NFR))}; cortes {len(cuts)} ({sec(sum(b-a for a,b in cuts)):.1f} s); '
      f'legendas {len(legendas)}; zooms {len(zoom)}; transições {len(transicoes)}; sfx {len(sfx)}')
