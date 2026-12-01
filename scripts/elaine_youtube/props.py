"""Gera os props JSON de cada legenda e do lower third a partir de work/plano.json."""
import json
from pathlib import Path
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # BASE, W, SRC, SONS, RM, CFG, AJ, REPO, fps_fonte, nome_final
R = W / 'remotion'; R.mkdir(exist_ok=True)
p = json.load(open(W / 'plano.json', encoding='utf-8'))
F = p['fps'][0] / p['fps'][1]
for g in p['legendas']:
    dur = (g['out_end'] - g['out_in']) / F
    props = {'lado': g['lado'], 'dur': round(dur, 3), 'fontSrc': CFG.get('fonte_legenda', 'local/BebasNeue-Regular.ttf'),
             'linhas': [{'txt': l['txt'], 'tipo': l['tipo'], 't': round(max(0.0, (l['out'] - g['out_in']) / F), 3)} for l in g['linhas']]}
    (R / f"{g['id']}.json").write_text(json.dumps(props, ensure_ascii=False), encoding='utf-8')
lt = json.load(open(REPO / CFG['lower_third_base'], encoding='utf-8'))
lt['durationInFrames'] = 6 * 30 + 15
lt['backgroundMode'] = 'transparent'
_l = CFG['lower_third']
lt['credits'] = [{'id': 'principal', 'name': _l['nome'], 'role': _l['linha2'], 'detail': _l.get('linha3', ''),
                  'x': _l.get('x', 72), 'width': _l.get('largura', 820), 'from': 0.0, 'to': 6.0, 'primary': True}]
(R / 'LT.json').write_text(json.dumps(lt, ensure_ascii=False, indent=1), encoding='utf-8')
print('ok', len(p['legendas']))
