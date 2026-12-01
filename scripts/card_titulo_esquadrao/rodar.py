"""Template CARD TÍTULO ESQUADRÃO: card de abertura nos Shorts verticais legendados.

Uso (na raiz do repositório):
  python scripts/card_titulo_esquadrao/rodar.py validar  --projeto C:/edicao/projeto.json
  python scripts/card_titulo_esquadrao/rodar.py amostra  --projeto ... C01
  python scripts/card_titulo_esquadrao/rodar.py lote     --projeto ...
  python scripts/card_titulo_esquadrao/rodar.py verificar --projeto ...
  python scripts/card_titulo_esquadrao/rodar.py logo  logo-colorido.png  logo-branco.png

Os originais só são lidos. Cada saída é: card do Remotion (CardTituloTopo) nos primeiros
card_segundos + transicao, emendado no quadro exato com o vertical legendado (NVENC quando houver),
e o áudio do vertical copiado inteiro, sem alteração.
"""
import argparse, json, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import card as C  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
REMOTION = ROOT / 'motion' / 'remotion'
PUB = REMOTION / 'public' / 'local' / 'card-titulo'


def run(cmd, **kw):
    print('>', ' '.join(str(c) for c in cmd)[:200], flush=True)
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def probe(f):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries',
                          'format=duration:stream=codec_type,nb_read_packets,width,height,r_frame_rate',
                          '-of', 'json', str(f)], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next(s for s in d['streams'] if s['codec_type'] == 'video')
    return {'dur': float(d['format']['duration']), 'quadros': int(v['nb_read_packets']),
            'res': f'{v["width"]}x{v["height"]}', 'fps': v['r_frame_rate']}


def tem_nvenc():
    r = subprocess.run(['ffmpeg', '-hide_banner', '-encoders'], capture_output=True, text=True)
    return 'h264_nvenc' in r.stdout


def checar_midia(cfg):
    erros = []
    for c in cfg['cortes']:
        h, v = probe(c['horizontal']), probe(c['vertical'])
        if abs(h['dur'] - v['dur']) > 0.1:
            erros.append(f'{c["id"]}: horizontal ({h["dur"]:.2f} s) e vertical ({v["dur"]:.2f} s) não têm a mesma duração')
        if v['res'] != '1080x1920':
            erros.append(f'{c["id"]}: o vertical deve ser 1080x1920 (é {v["res"]})')
    return erros


def render_corte(corte, cfg, nvenc):
    fps = C.fps_de(probe(corte['vertical'])['fps'])
    card, trans = cfg.get('card_segundos', 6), cfg.get('transicao', 0.45)
    n = C.quadros_do_card(card, trans, fps)
    dur = float(n / fps)
    PUB.mkdir(parents=True, exist_ok=True)
    for src, dst in ((corte['horizontal'], PUB / 'h.mp4'), (corte['vertical'], PUB / 'v.mp4')):
        # GOP curto e sem B-frames: o Remotion busca quadros sem estourar o tempo limite
        run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-t', f'{dur + 1.5:.3f}', '-an', '-c:v', 'libx264',
             '-preset', 'veryfast', '-crf', '12', '-g', '15', '-bf', '0', '-pix_fmt', 'yuv420p', dst])
    work = Path(cfg['_base']) / 'work' / corte['id']
    work.mkdir(parents=True, exist_ok=True)
    blocos = C.blocos_da_legenda(corte.get('legenda'), card + trans)
    (work / 'props.json').write_text(json.dumps(C.props_card(corte, cfg, n, fps, blocos), ensure_ascii=False, indent=1),
                                     encoding='utf-8')
    mov = work / 'card.mov'
    npx = 'npx.cmd' if sys.platform == 'win32' else 'npx'
    run([npx, 'remotion', 'render', 'src/index.ts', 'CardTituloTopo', mov, '--props', work / 'props.json',
         '--codec', 'prores', '--prores-profile', 'hq', '--concurrency', '50%', '--timeout', '120000'], cwd=REMOTION)
    dst = C.saida_padrao(corte, cfg)
    dst.parent.mkdir(parents=True, exist_ok=True)
    venc = (['-c:v', 'h264_nvenc', '-preset', 'p6', '-rc', 'vbr', '-cq', '19', '-b:v', '0'] if nvenc else
            ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18'])
    run(['ffmpeg', '-v', 'error', '-y', '-i', mov, '-i', corte['vertical'], '-filter_complex', C.filtro_emenda(n, fps),
         '-map', '[v]', '-map', '1:a?', *venc, '-r', f'{fps.numerator}/{fps.denominator}', '-c:a', 'copy',
         '-movflags', '+faststart', dst])
    mov.unlink(missing_ok=True)
    return dst


def md5_audio(f):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-map', '0:a?', '-f', 'md5', '-'],
                          capture_output=True, text=True, check=True).stdout.strip()


def verificar(cfg):
    qc = Path(cfg['_base']) / 'work' / 'qc'
    qc.mkdir(parents=True, exist_ok=True)
    fps0 = None
    problemas = []
    for c in cfg['cortes']:
        dst = C.saida_padrao(c, cfg)
        if not dst.exists():
            problemas.append(f'{c["id"]}: sem saída'); continue
        a, b = probe(c['vertical']), probe(dst)
        ok_v = a['quadros'] == b['quadros'] and abs(a['dur'] - b['dur']) < 0.05 and a['res'] == b['res'] and a['fps'] == b['fps']
        ok_a = md5_audio(c['vertical']) == md5_audio(dst)
        print(f'{c["id"]} | quadros {a["quadros"]}/{b["quadros"]} | dur {a["dur"]:.3f}/{b["dur"]:.3f} | '
              f'{b["res"]} {b["fps"]} | áudio {"igual" if ok_a else "DIFERENTE"}')
        if not (ok_v and ok_a):
            problemas.append(c['id'])
        fps0 = C.fps_de(b['fps'])
        n = C.quadros_do_card(cfg.get('card_segundos', 6), cfg.get('transicao', 0.45), fps0)
        sel = '+'.join(f'eq(n\\,{q})' for q in (0, n // 2, n - 8, n + 12))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(dst), '-vf', f"select='{sel}',scale=240:-1,tile=4x1",
                        '-frames:v', '1', str(qc / f'{c["id"]}.jpg')], check=True)
    print('folhas de quadros em', qc)
    print('PROBLEMAS:', problemas or 'nenhum')
    return not problemas


def logo_branco(src, dst):
    """Logo colorido do Esquadrão -> silhueta branca com as letras e o foguete vazados (como na referência)."""
    from PIL import Image, ImageFilter
    im = Image.open(src).convert('RGBA')
    px = im.load()
    mask = Image.new('L', im.size, 0)
    m = mask.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b, a = px[x, y]
            if a < 128:
                continue
            navy = b > r + 50 and g < 120 and b < 200
            if navy or (r + g + b) / 3 < 40:
                continue
            m[x, y] = 255
    mask = mask.filter(ImageFilter.MedianFilter(5))
    out = Image.new('RGBA', im.size, (255, 255, 255, 0))
    out.putalpha(mask)
    out.crop(mask.getbbox()).save(dst)
    print('logo branco:', dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('comando', choices=['validar', 'amostra', 'lote', 'verificar', 'logo'])
    ap.add_argument('args', nargs='*')
    ap.add_argument('--projeto')
    ap.add_argument('--cpu', action='store_true', help='codificar com libx264 mesmo havendo NVENC')
    a = ap.parse_intermixed_args()   # aceita "amostra --projeto X C01" e "amostra C01 --projeto X"
    if a.comando == 'logo':
        if len(a.args) != 2:
            sys.exit('uso: rodar.py logo <logo-colorido.png> <logo-branco.png>')
        return logo_branco(*a.args)
    if not a.projeto:
        sys.exit('informe --projeto C:/caminho/projeto.json')
    cfg = C.carregar_projeto(a.projeto)
    erros = C.validar_projeto(cfg)
    if not erros:
        erros = checar_midia(cfg)
    if erros:
        sys.exit('Projeto inválido:\n- ' + '\n- '.join(erros))
    if a.comando == 'validar':
        print(f'ok: {len(cfg["cortes"])} cortes')
        return
    if a.comando == 'verificar':
        sys.exit(0 if verificar(cfg) else 1)
    nvenc = not a.cpu and tem_nvenc()
    if a.comando == 'amostra':
        alvo = a.args[0] if a.args else cfg['cortes'][0]['id']
        corte = next((c for c in cfg['cortes'] if c['id'] == alvo), None)
        if not corte:
            sys.exit(f'corte {alvo} não existe no projeto')
        dst = render_corte(corte, cfg, nvenc)
        trecho = Path(cfg['_base']) / 'work' / f'amostra {alvo} (0-12s).mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-i', dst, '-t', '12', '-c', 'copy', trecho])
        print('SAIDA:', dst, '\nTRECHO:', trecho)
        return
    falhas = []
    for c in cfg['cortes']:
        dst = C.saida_padrao(c, cfg)
        if dst.exists():
            print('já existe:', dst.name, flush=True); continue
        t0 = time.time()
        for tentativa in (1, 2):
            try:
                render_corte(c, cfg, nvenc)
                break
            except subprocess.CalledProcessError as e:
                print(f'tentativa {tentativa} falhou: {c["id"]} ({e})', flush=True)
                if dst.exists():
                    dst.unlink()
        else:
            falhas.append(c['id']); continue
        print(f'feito: {c["id"]} | {time.time() - t0:.0f}s', flush=True)
    print('FALHAS:', falhas or 'nenhuma')
    sys.exit(1 if falhas else 0)


if __name__ == '__main__':
    main()
