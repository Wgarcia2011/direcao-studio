import json
from pathlib import Path
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # BASE, W, SRC, SONS, RM, CFG, AJ, REPO, fps_fonte, nome_final
p = json.load(open(W / 'plano.json', encoding='utf-8')); F = p['fps'][0] / p['fps'][1]
def tc(f): s = f / F; return f'{int(s//60):02d}:{s%60:04.1f}'
def ts(s): return f'{int(s//60):02d}:{s%60:04.1f}'
L = [f'# EDL: {_P(SRC).stem}', '',
     f"Fonte {ts(p['src_frames'] / F)} ({F:.2f} fps) → saída **{tc(p['out_frames'])}**. Tempos de **saída** (depois dos cortes); a coluna Fonte serve para conferir no original.", '',
     '## Resumo', '',
     f"- **Cortes de pausa:** {len(p['cuts'])} pausas acima de 0,4 s, total de {sum(b-a for a,b in p['cuts'])/F:.1f} s removidos. Ficam ~0,2 s de respiro em cada emenda. A lista completa está em `edl.csv`.",
     f"- **Zoom 115%:** {len(p['zoom'])} blocos, {sum(b-a for a,b,s in p['zoom'])/F:.0f} s no total. Só na câmera, sempre durante as legendas e alternando com o plano aberto a cada 3–5 s nas emendas.",
     '- **Slides:** zoom de ~1,65x que segue o cursor e os riscos do apresentador quando ele mexe no slide. Volta ao plano aberto quando ele para ou o slide muda. A miniatura com câmera fica sem zoom.',
     f"- **Legendas:** {len(p['legendas'])}, só na câmera.",
     f"- **Lower third:** 2 entradas. **Transições:** {len(p['transicoes'])} (zoomin/hblur alternados, só nas trocas de tópico). Hard cut no resto.",
     f"- **SFX:** pop na entrada de cada legenda, hit em 6 ênfases (números e frases-chave), whoosh nas transições e no lower third. Sem música.",
     '- **Tratamento:** afftdn + loudnorm −14 LUFS (2 passadas) · eq contrast=1.08 saturation=1.15 + unsharp leve.', '',
     '## Lower third', '', '| Saída | Fonte | Texto | Motivo |', '|---|---|---|---|']
for l in p['lower']:
    L.append(f"| {tc(l['out_in'])}–{tc(l['out_end'])} | {ts(l['src_in'])} | {' / '.join(x for x in (CFG['lower_third']['nome'], CFG['lower_third']['linha2'], CFG['lower_third'].get('linha3')) if x)} | {l['motivo']} |")
L += ['', '## Legendas', '', '| # | Saída | Fonte | Legenda (linha 1 / **destaque**) | Lado | SFX | Motivo |', '|---|---|---|---|---|---|---|']
for g in p['legendas']:
    txt = ' / '.join(f"**{l['txt']}**" if l['tipo'] == 'k' else l['txt'] for l in g['linhas'])
    L.append(f"| {g['id']} | {tc(g['out_in'])}–{tc(g['out_end'])} | {ts(g['src_in'])} | {txt} | {g['lado']} | pop{' + hit' if g['hit'] else ''} | {g['motivo']} |")
L += ['', '## Transições (troca de tópico)', '', '| Saída | Fonte | Efeito |', '|---|---|---|']
for t in p['transicoes']:
    L.append(f"| {tc(t['out'])} | {ts(t['src'])} | {t['tipo']} + whoosh |")
L += ['', '## Capítulos (descrição do YouTube)', '', '```']
L += [f"{tc(c['out']).split('.')[0]} {c['nome']}" for c in p['capitulos']]
L += ['```', '']
(BASE / 'edl.md').write_text('\n'.join(L), encoding='utf-8')
print('\n'.join(L))
