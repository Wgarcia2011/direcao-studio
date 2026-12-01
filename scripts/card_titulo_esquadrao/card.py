"""Funções puras do template CARD TÍTULO ESQUADRÃO (sem ffmpeg/Remotion), testáveis com fixtures sintéticas."""
from fractions import Fraction
import json
import re
from pathlib import Path

MAX_WORDS, MAX_CHARS, GAP_BREAK = 3, 19, 0.35
MAX_LINHA_TITULO = 26


def carregar_projeto(path):
    path = Path(path)
    cfg = json.loads(path.read_text(encoding='utf-8'))
    base = path.parent
    for c in cfg.get('cortes', []):
        for k in ('horizontal', 'vertical', 'legenda', 'saida'):
            if c.get(k):
                c[k] = str((base / c[k]).resolve()) if not Path(c[k]).is_absolute() else c[k]
    cfg['_base'] = str(base)
    return cfg


def validar_projeto(cfg, checar_arquivos=True):
    erros = []
    cortes = cfg.get('cortes') or []
    if not cortes:
        erros.append('projeto sem cortes')
    ids = [c.get('id') for c in cortes]
    if len(set(ids)) != len(ids) or not all(ids):
        erros.append('cada corte precisa de um id único')
    card, trans = cfg.get('card_segundos', 6), cfg.get('transicao', 0.45)
    if not (1 <= card <= 15):
        erros.append('card_segundos deve ficar entre 1 e 15')
    if not (0.1 <= trans <= 1.5):
        erros.append('transicao deve ficar entre 0,1 e 1,5 s')
    for c in cortes:
        cid = c.get('id', '?')
        linhas = [l for l in (c.get('titulo') or '').split('\n') if l.strip()]
        if not 1 <= len(linhas) <= 2:
            erros.append(f'{cid}: o título deve ter 1 ou 2 linhas')
        for l in linhas:
            if len(l.strip()) > MAX_LINHA_TITULO:
                erros.append(f'{cid}: linha do título com mais de {MAX_LINHA_TITULO} caracteres: {l.strip()!r}')
        for k in ('horizontal', 'vertical'):
            if not c.get(k):
                erros.append(f'{cid}: falta {k}')
            elif checar_arquivos and not Path(c[k]).exists():
                erros.append(f'{cid}: arquivo não encontrado ({k}): {c[k]}')
        if c.get('legenda') and checar_arquivos and not Path(c['legenda']).exists():
            erros.append(f'{cid}: legenda não encontrada: {c["legenda"]}')
        if c.get('saida') and c.get('vertical') and Path(c['saida']).resolve() == Path(c['vertical']).resolve():
            erros.append(f'{cid}: a saída não pode sobrescrever o vertical original')
    return erros


def _limpar(w):
    w = w.strip().strip('"“”')
    w = re.sub(r'[.,;:!?…]+$', '', w)
    return w.upper()


def blocos_de_palavras(words):
    """Agrupa palavras ({w,s,e} ou {text,start,end}) em blocos curtos, igual à legenda azul do vertical."""
    words = [{'w': x.get('w', x.get('text', '')), 's': float(x.get('s', x.get('start'))), 'e': float(x.get('e', x.get('end')))}
             for x in words]
    out, cur = [], []
    for i, w in enumerate(words):
        txt = _limpar(w['w'])
        if not txt:
            continue
        cur.append({'w': txt, 's': w['s'], 'e': w['e']})
        nxt = words[i + 1] if i + 1 < len(words) else None
        chars = sum(len(x['w']) for x in cur) + len(cur) - 1
        fim_frase = bool(re.search(r'[.!?…]$', w['w'].strip()))
        virgula = w['w'].strip().endswith(',')
        cheio = len(cur) >= MAX_WORDS or (nxt and chars + 1 + len(_limpar(nxt['w'])) > MAX_CHARS)
        pausa = nxt is None or nxt['s'] - w['e'] > GAP_BREAK
        if fim_frase or (virgula and len(cur) >= 2) or cheio or pausa:
            out.append({'s': cur[0]['s'], 'e': cur[-1]['e'], 'words': cur})
            cur = []
    for k, b in enumerate(out):
        nxt = out[k + 1]['s'] if k + 1 < len(out) else None
        b['e'] = nxt if nxt is not None and nxt - b['e'] < 0.6 else b['e'] + 0.35
        if nxt is not None:
            b['e'] = min(b['e'], nxt)
    return out


def blocos_da_legenda(path, ate):
    """Lê props do LegendaPalavraAzul ({"blocks": ...}) ou transcrição ({"words": ...}); só o que começa antes de `ate`."""
    if not path:
        return []
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    blocos = data['blocks'] if 'blocks' in data else blocos_de_palavras(data.get('words', []))
    return [b for b in blocos if b['s'] < ate]


def fps_de(texto):
    """'60000/1001' -> Fraction."""
    n, _, d = str(texto).partition('/')
    return Fraction(int(n), int(d or 1))


def quadros_do_card(card, transicao, fps):
    """Número inteiro de quadros do card (a emenda com o vertical cai exatamente nesse quadro)."""
    return round(Fraction(str(card)) * fps + Fraction(str(transicao)) * fps)


def filtro_emenda(n, fps):
    fr = f'{fps.numerator}/{fps.denominator}'
    return (f'[0:v]fps={fr},format=yuv420p,setsar=1,trim=end_frame={n},setpts=PTS-STARTPTS[a];'
            f'[1:v]fps={fr},format=yuv420p,setsar=1,trim=start_frame={n},setpts=PTS-STARTPTS[b];'
            f'[a][b]concat=n=2:v=1:a=0[v]')


def saida_padrao(corte, cfg):
    if corte.get('saida'):
        return Path(corte['saida'])
    pasta = cfg.get('saida_pasta')
    v = Path(corte['vertical'])
    if pasta:
        p = Path(pasta)
        p = p if p.is_absolute() else Path(cfg['_base']) / p
        return p / v.name
    return v.parent / 'Com card' / v.name


def props_card(corte, cfg, n, fps, blocos):
    return {
        'duration': float(n / fps), 'fps': float(fps),
        'cardEnd': cfg.get('card_segundos', 6), 'transition': cfg.get('transicao', 0.45),
        'srcH': 'local/card-titulo/h.mp4', 'srcV': 'local/card-titulo/v.mp4',
        'logo': cfg.get('logo', 'motion-assets/marca/logo-esq-branco.png'),
        'titulo': corte['titulo'].strip(), 'blocks': blocos,
        **({'green': cfg['verde']} if cfg.get('verde') else {}),
    }
