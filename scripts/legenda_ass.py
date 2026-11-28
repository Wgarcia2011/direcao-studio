"""Protótipo: legenda cinética empilhada em ASS (libass) queimada com FFmpeg.

Alternativa ao componente Remotion `LegendaCinetica` sem navegador:
gera um .ass a partir de words.json ([{"w","t","e"}]) e queima com h264_nvenc.

    python scripts/legenda_ass.py exemplo --pasta Renders/legenda-ass-exemplo
    python scripts/legenda_ass.py gerar words.json --saida legenda.ass [--blocos blocos.json]
    python scripts/legenda_ass.py queimar video.mp4 legenda.ass --saida final.mp4

Estilo: pequenas brancas acima (à esquerda) e abaixo (à direita), palavra-chave
enorme em dourado com brilho numa linha própria. Cada palavra entra quando é dita.
"""
from __future__ import annotations

import argparse
import json
import os
import struct
import subprocess
import sys
import time
from pathlib import Path

from PIL import ImageFont

W, H = 1080, 1920
FONTS_DIR = Path(os.environ.get('LOCALAPPDATA', '')) / 'Microsoft/Windows/Fonts'
FONT_SMALL = 'PlusJakartaSans-SemiBold.ttf'
FONT_KEY = 'PlusJakartaSans-ExtraBold.ttf'
SMALL_EM = 54  # mesmos tamanhos CSS do LegendaCinetica.tsx (Remotion)
KEY_MAX_EM = 172
KEY_MAX_W = 940
CENTER_Y = 1160
GOLD = '&H004EC1F2'  # #f2c14e em BGR
PUNCT = '.,!?;:…'


def font_path(name: str) -> Path:
    for base in (FONTS_DIR, Path('C:/Windows/Fonts')):
        if (base / name).exists():
            return base / name
    raise SystemExit(f'Fonte {name} não encontrada; instale Plus Jakarta Sans.')


class Medidor:
    """Mede larguras como o libass: \\fs equivale a usWinAscent+usWinDescent (OS/2), não ao em."""

    def __init__(self, arquivo: str):
        self.path = str(font_path(arquivo))
        self.family = ImageFont.truetype(self.path, 100).getname()[0]
        d = Path(self.path).read_bytes()
        tabelas = {}
        for i in range(struct.unpack('>H', d[4:6])[0]):
            tag, _, off, _ = struct.unpack('>4sIII', d[12 + 16 * i:28 + 16 * i])
            tabelas[tag] = off
        upm = struct.unpack('>H', d[tabelas[b'head'] + 18:tabelas[b'head'] + 20])[0]
        win_a, win_d = struct.unpack('>HH', d[tabelas[b'OS/2'] + 74:tabelas[b'OS/2'] + 78])
        self.ratio = upm / (win_a + win_d)

    def fs(self, em: float) -> float:
        return em / self.ratio

    def largura(self, texto: str, em: float, espaco: float = 0) -> float:
        f = ImageFont.truetype(self.path, max(1, round(em)))
        return f.getlength(texto) + espaco * max(0, len(texto) - 1)


def ts(seg: float) -> str:
    cs = max(0, round(seg * 100))
    return f'{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}'


def limpar(w: str) -> str:
    return w.strip().rstrip(PUNCT).replace('{', '(').replace('}', ')')


def blocos_auto(words: list[dict]) -> list[list]:
    """Quebra em pontuação, pausa > 0,35 s ou 5 palavras; chave = palavra mais longa."""
    blocos, ini = [], 0
    for i, w in enumerate(words):
        fim = i == len(words) - 1
        pausa = not fim and words[i + 1]['t'] - w['e'] > 0.35
        if fim or pausa or w['w'].strip()[-1:] in PUNCT or i - ini >= 4:
            idx = list(range(ini, i + 1))
            chave = max(idx, key=lambda k: len(limpar(words[k]['w'])))
            blocos.append([ini, i, [chave]])
            ini = i + 1
    return blocos


def gerar_ass(words: list[dict], blocos: list[list] | None = None) -> str:
    small, key = Medidor(FONT_SMALL), Medidor(FONT_KEY)
    blocos = blocos or blocos_auto(words)
    linhas = [
        '[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}',
        'WrapStyle: 2', 'ScaledBorderAndShadow: yes', '',
        '[V4+ Styles]',
        'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, '
        'BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, '
        'BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
        f'Style: Pequena,{small.family},{small.fs(SMALL_EM):.1f},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,'
        '0,0,0,0,100,100,-1,0,1,0,4,7,0,0,0,1',
        f'Style: Chave,{key.family},{key.fs(KEY_MAX_EM):.1f},{GOLD},{GOLD},{GOLD},&H00000000,'
        '0,0,0,0,100,100,-2,0,1,0,0,5,0,0,0,1',
        '', '[Events]',
        'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text',
    ]
    for n, (a, b, chaves) in enumerate(blocos):
        ini = words[a]['t']
        prox = words[blocos[n + 1][0]]['t'] if n + 1 < len(blocos) else words[b]['e'] + 0.6
        fim = min(prox, words[b]['e'] + 0.6)
        k0, k1 = min(chaves), max(chaves)
        antes = list(range(a, k0))
        depois = list(range(k1 + 1, b + 1))
        texto_chave = ' '.join(limpar(words[i]['w']) for i in range(k0, k1 + 1)).upper()
        # Tamanho da chave pelo número de letras, limitado pela largura útil.
        em = min(KEY_MAX_EM, 1000 // (max(4, len(texto_chave)) * 0.62))
        while key.largura(texto_chave, em, -em * 0.035) > KEY_MAX_W:
            em -= 4
        kw = key.largura(texto_chave, em, -em * 0.035)
        fs, fs_p = key.fs(em), small.fs(SMALL_EM)
        frase = lambda ids: ' '.join(limpar(words[i]['w']) for i in ids)
        larg = max([kw] + [small.largura(frase(g), SMALL_EM, -1) for g in (antes, depois) if g])
        esq, dir_ = (W - larg) / 2, (W + larg) / 2
        alt_chave = fs * 0.78
        y_antes = CENTER_Y - alt_chave / 2 - fs_p * 1.15
        y_depois = CENTER_Y + alt_chave / 2 + fs_p * 0.05
        saida = r'\t({0},{1},\alpha&HFF&)'.format(int((fim - ini) * 1000) - 90,
                                                     int((fim - ini) * 1000))

        def linha_pequena(ids, x, y, an):
            partes = []
            for i in ids:
                t = int((words[i]['t'] - ini) * 1000)
                partes.append(r'{\alpha&HFF&\t(%d,%d,\alpha&H00&)%s}%s'
                              % (t, t + 120, saida, limpar(words[i]['w'])))
            tags = r'{\an%d\pos(%d,%d)\b600}' % (an, x, y)
            linhas.append(f'Dialogue: 1,{ts(ini)},{ts(fim)},Pequena,,0,0,0,,{tags}' + ' '.join(partes))

        if antes:
            linha_pequena(antes, esq, y_antes, 7)
        if depois:
            linha_pequena(depois, dir_, y_depois, 9)
        tk = int((words[k0]['t'] - ini) * 1000)
        pop = (r'\alpha&HFF&\fscx135\fscy135\t(%d,%d,\alpha&H00&)'
               r'\t(%d,%d,0.6,\fscx100\fscy100)' % (tk, tk + 60, tk, tk + 220))
        base = r'\an5\pos(%d,%d)\fs%.1f\fsp%.1f\b800' % (W / 2, CENTER_Y, fs, -em * 0.035)
        # Camada de brilho (contorno dourado desfocado) + texto nítido por cima.
        linhas.append(f'Dialogue: 0,{ts(ini)},{ts(fim)},Chave,,0,0,0,,'
                      r'{%s\bord10\blur22\1a&HFF&\3a&H80&\3c%s&%s%s}%s' % (base, GOLD, pop, saida, texto_chave))
        # Contorno fino escuro separa as letras do próprio brilho.
        linhas.append(f'Dialogue: 2,{ts(ini)},{ts(fim)},Chave,,0,0,0,,'
                      r'{%s\bord2.5\blur0.6\3c&H00142030&\shad0%s%s}%s' % (base, pop, saida, texto_chave))
    return '\n'.join(linhas) + '\n'


def ff_path(p: Path) -> str:
    """Escapa caminho para o filtro ass do FFmpeg no Windows."""
    return str(p.resolve()).replace('\\', '/').replace(':', r'\:')


def queimar(video: Path, ass: Path, saida: Path) -> float:
    fontes = ff_path(font_path(FONT_KEY).parent)
    vf = f"ass='{ff_path(ass)}':fontsdir='{fontes}'"
    cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', str(video), '-vf', vf,
           '-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '19', '-pix_fmt', 'yuv420p',
           '-c:a', 'copy', str(saida)]
    t0 = time.perf_counter()
    subprocess.run(cmd, check=True)
    return time.perf_counter() - t0


EXEMPLO = [
    ('Hoje', 0.40), ('eu', 0.62), ('vou', 0.80), ('te', 0.98), ('mostrar', 1.15),
    ('o', 1.90), ('jeito', 2.05), ('mais', 2.35), ('rápido', 2.60), ('de', 3.10), ('legendar', 3.30),
    ('seus', 4.20), ('vídeos', 4.45), ('sem', 4.95), ('abrir', 5.15), ('navegador', 5.50), ('nenhum.', 6.05),
    ('Tudo', 7.00), ('direto', 7.30), ('no', 7.65), ('FFmpeg', 7.85), ('pela', 8.40), ('placa.', 8.62),
]
EXEMPLO_BLOCOS = [[0, 4, [4]], [5, 10, [7, 8]], [11, 16, [15]], [17, 22, [20]]]


def exemplo(pasta: Path) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    words = [{'w': w, 't': t, 'e': t + 0.22 if i + 1 == len(EXEMPLO) else EXEMPLO[i + 1][1] - 0.03}
             for i, (w, t) in enumerate(EXEMPLO)]
    (pasta / 'words.json').write_text(json.dumps(words, ensure_ascii=False, indent=1), 'utf-8')
    ass = pasta / 'legenda.ass'
    ass.write_text(gerar_ass(words, EXEMPLO_BLOCOS), 'utf-8')
    fundo = pasta / 'fundo-sintetico.mp4'
    subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'lavfi', '-i',
                    f'gradients=s={W}x{H}:d=10:r=30:speed=0.015:c0=0x1d2b3a:c1=0x4a3b2a:c2=0x101820',
                    '-c:v', 'h264_nvenc', '-pix_fmt', 'yuv420p', str(fundo)], check=True)
    seg = queimar(fundo, ass, pasta / 'amostra-legenda-ass.mp4')
    print(f'Amostra: {pasta / "amostra-legenda-ass.mp4"}  (queima de 10 s em {seg:.2f} s)')


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    e = sub.add_parser('exemplo'); e.add_argument('--pasta', type=Path, default=Path('Renders/legenda-ass-exemplo'))
    g = sub.add_parser('gerar'); g.add_argument('words', type=Path); g.add_argument('--saida', type=Path, required=True)
    g.add_argument('--blocos', type=Path)
    q = sub.add_parser('queimar'); q.add_argument('video', type=Path); q.add_argument('ass', type=Path)
    q.add_argument('--saida', type=Path, required=True)
    a = ap.parse_args()
    if a.cmd == 'exemplo':
        exemplo(a.pasta)
    elif a.cmd == 'gerar':
        words = json.loads(a.words.read_text('utf-8'))
        blocos = json.loads(a.blocos.read_text('utf-8')) if a.blocos else None
        a.saida.write_text(gerar_ass(words, blocos), 'utf-8')
        print(a.saida)
    else:
        if a.saida.exists():
            sys.exit(f'{a.saida} já existe; escolha outro nome.')
        print(f'{queimar(a.video, a.ass, a.saida):.2f} s')


if __name__ == '__main__':
    main()
