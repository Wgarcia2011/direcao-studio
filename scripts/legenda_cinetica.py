"""Template Legenda Cinética Dourada + CTA (docs/templates/legenda-cinetica-cta/README.md).

Comandos (todos recebem o plano JSON):
  exemplo   --pasta P      cria mídia e plano sintéticos para teste
  legendas  PLANO          transcrição corrigida -> blocos empilhados (legendas.json)
  logo3d    PLANO          logo PNG com alfa -> sequência RGBA 3D no Blender
  hf        PLANO          preenche e renderiza CTA de chat e passagem (HyperFrames)
  preparar  PLANO          copia base, inserts, fontes e escreve props.json do Remotion
  renderizar PLANO [--ate S]  renderiza o motion (amostra até S segundos)
  audio     PLANO          voz em LUFS alvo + música 12 dB abaixo, subindo no CTA
  montar    PLANO          Concat: motion T1, voz T2, música T3 (salva; exporte pelo concat_rpc)
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REMOTION = ROOT / 'motion' / 'remotion'
HF_TPL = ROOT / 'motion' / 'hyperframes' / 'templates' / 'legenda-cinetica-cta'
HF_BIN = ROOT / 'motion' / 'hyperframes' / 'node_modules' / '.bin' / ('hyperframes.cmd' if sys.platform == 'win32' else 'hyperframes')
LOGO3D = ROOT / 'motion' / 'blender' / 'templates' / 'logo-3d'
FPS = 30


def run(cmd, **kw):
    print('>', ' '.join(str(c) for c in cmd)[:220], flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def load(plan_path):
    plan = json.loads(Path(plan_path).read_text(encoding='utf-8'))
    base = Path(plan_path).resolve().parent
    plan['_base'] = base
    plan['_pasta'] = (base / plan.get('pasta', '.')).resolve()
    plan['_pub'] = REMOTION / 'public' / 'projects' / plan['slug']
    return plan


def rel(plan, p):
    p = Path(p)
    p = p if p.is_absolute() else (plan['_base'] / p).resolve()
    if not p.exists() and p.suffix.lower() in ('.ttf', '.otf'):  # fontes instaladas só para o usuário
        alt = Path.home() / 'AppData' / 'Local' / 'Microsoft' / 'Windows' / 'Fonts' / p.name
        if alt.exists():
            return alt
    return p


def lufs(path, extra=()):
    r = subprocess.run(['ffmpeg', '-nostats', *extra, '-i', str(path), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, errors='replace')
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)
    return float(m[-1])


# ---------------------------------------------------------------- legendas
def cmd_legendas(plan):
    words = json.loads(rel(plan, plan['transcricao']).read_text(encoding='utf-8'))
    fix = {int(k): v for k, v in plan.get('correcoes', {}).items()}

    def tokens(i):
        w = words[i]
        txt = fix.get(i, w['w'])
        if txt == '':
            return []
        parts = txt.split()
        d = max(.06, (w['e'] - w['t']) / len(parts))
        return [{'w': p, 't': round(w['t'] + k * d, 3), 'e': round(w['t'] + (k + 1) * d, 3)} for k, p in enumerate(parts)]

    chunks = plan.get('blocos')
    if not chunks:  # automático: quebra em pontuação, pausa > 0,35 s ou 5 palavras; chave = palavra mais longa
        chunks, cur = [], []
        for i, w in enumerate(words):
            cur.append(i)
            nxt = words[i + 1] if i + 1 < len(words) else None
            if len(cur) >= 5 or re.search(r'[,.!?]$', w['w']) or nxt is None or nxt['t'] - w['e'] > .35:
                key = max(cur, key=lambda j: len(re.sub(r'\W', '', fix.get(j, words[j]['w']))))
                chunks.append([cur[0], cur[-1], [key]])
                cur = []
    blocks = []
    for a, b, kw in chunks:
        before, key, after = [], [], []
        for i in range(a, b + 1):
            tk = tokens(i)
            (key if i in kw else before if i < kw[0] else after).extend(tk)
        if not key:
            continue
        blocks.append({'start': (before or key)[0]['t'], 'end': (after or key)[-1]['e'], 'before': before, 'key': key, 'after': after})
    for k in range(len(blocks) - 1):
        blocks[k]['until'] = round(min(blocks[k + 1]['start'], blocks[k]['end'] + .6), 3)
    if blocks:
        blocks[-1]['until'] = round(blocks[-1]['end'] + .5, 3)
    plan['_pasta'].mkdir(parents=True, exist_ok=True)
    (plan['_pasta'] / 'legendas.json').write_text(json.dumps(blocks, ensure_ascii=False, indent=1), encoding='utf-8')
    for bl in blocks:
        print(f"{bl['start']:6.2f}-{bl['until']:6.2f}  {' '.join(x['w'] for x in bl['before'])} [{' '.join(x['w'] for x in bl['key'])}] {' '.join(x['w'] for x in bl['after'])}")


# ---------------------------------------------------------------- logo 3D
def cmd_logo3d(plan):
    cfg = plan.get('logo3d', {})
    logo = rel(plan, plan['logo'])
    w = plan['_pasta'] / 'blender'
    w.mkdir(parents=True, exist_ok=True)
    run([sys.executable, '-I', LOGO3D / 'contorno.py', logo, w / 'contorno.json'])
    blender = cfg.get('blender') or shutil.which('blender') or r'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
    frames = w / 'frames'
    run([blender, '-b', '--factory-startup', '-noaudio', '--python', LOGO3D / 'logo3d.py', '--', logo, w / 'contorno.json', frames, cfg.get('quadros', 90), cfg.get('resolucao', 1080)], stdout=subprocess.DEVNULL)
    print('quadros:', len(list(frames.glob('*.png'))))


# ---------------------------------------------------------------- HyperFrames
def cmd_hf(plan):
    env = {**__import__('os').environ, 'DO_NOT_TRACK': '1', 'HYPERFRAMES_NO_TELEMETRY': '1'}
    env.pop('GEMINI_API_KEY', None)
    for nome, cfg in plan.get('hf', {}).items():
        d = plan['_pasta'] / f'hf-{nome}'
        (d / 'assets' / 'fonts').mkdir(parents=True, exist_ok=True)
        (d / 'renders').mkdir(exist_ok=True)
        html = (HF_TPL / f'{nome}.html').read_text(encoding='utf-8')
        for k, v in cfg.get('campos', {}).items():
            html = html.replace('{{' + k + '}}', v)
        faltando = re.findall(r'{{(\w+)}}', html)
        if faltando:
            raise SystemExit(f'hf {nome}: campos sem valor: {sorted(set(faltando))}')
        (d / 'index.html').write_text(html, encoding='utf-8')
        (d / 'hyperframes.json').write_text('{"width": 1080, "height": 1920, "fps": 30}', encoding='utf-8')
        shutil.copy(ROOT / 'motion' / 'hyperframes' / 'node_modules' / 'gsap' / 'dist' / 'gsap.min.js', d / 'assets' / 'gsap.min.js')
        shutil.copy(rel(plan, plan['fontes']['chave']), d / 'assets' / 'fonts' / 'PlusJakartaSans-ExtraBold.ttf')
        shutil.copy(rel(plan, plan['fontes']['pequena']), d / 'assets' / 'fonts' / 'PlusJakartaSans-SemiBold.ttf')
        shutil.copy(rel(plan, plan['logo']), d / 'assets' / 'logo.png')
        for lado in ('a', 'b'):
            if lado in cfg:  # vídeo quadrado de cada círculo
                src = cfg[lado]
                run(['ffmpeg', '-v', 'error', '-y', '-ss', src['inicio'], '-i', rel(plan, src['fonte']), '-t', 4.8, '-an', '-vf',
                     'fps=30,scale=720:720:force_original_aspect_ratio=increase,crop=720:720', '-c:v', 'libx264', '-crf', 18, '-pix_fmt', 'yuv420p', d / 'assets' / f'{lado}.mp4'])
        chk = subprocess.run([str(HF_BIN), 'check'], cwd=d, env=env)
        if chk.returncode:  # sobreposição do menu e contorno da parede são intencionais; revise o relatório acima
            print(f'aviso: hyperframes check apontou itens em hf-{nome}; confira se são os intencionais (menu sobre a bolha, texto contornado).')
        run([HF_BIN, 'render', '--quality', 'delivery', '--output', f'renders/{nome}.mp4'], cwd=d, env=env)


# ---------------------------------------------------------------- preparar
def cmd_preparar(plan):
    pub = plan['_pub']
    (pub / 'ins').mkdir(parents=True, exist_ok=True)
    (pub / 'fonts').mkdir(exist_ok=True)
    base = pub / 'base.mp4'
    if not base.exists():
        run(['ffmpeg', '-v', 'error', '-y', '-i', rel(plan, plan['video']), '-an', '-vf',
             'fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,unsharp=5:5:0.6:5:5:0',
             '-c:v', 'libx264', '-crf', 14, '-pix_fmt', 'yuv420p', '-g', 15, base])
    for nome, src in plan.get('inserts', {}).items():
        dst = pub / 'ins' / f'{nome}.mp4'
        if not dst.exists():
            run(['ffmpeg', '-v', 'error', '-y', '-ss', src['inicio'], '-i', rel(plan, src['fonte']), '-t', src.get('dur', 2.6), '-an', '-vf',
                 'fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1',
                 '-c:v', 'libx264', '-crf', 17, '-pix_fmt', 'yuv420p', '-g', 10, dst])
    shutil.copy(rel(plan, plan['fontes']['chave']), pub / 'fonts' / 'key.ttf')
    shutil.copy(rel(plan, plan['fontes']['pequena']), pub / 'fonts' / 'small.ttf')
    if plan.get('logo'):
        shutil.copy(rel(plan, plan['logo']), pub / 'logo.png')
    frames = plan['_pasta'] / 'blender' / 'frames'
    props = dict(plan['remotion'])
    if frames.exists():
        (pub / 'logo3d').mkdir(exist_ok=True)
        for fr in frames.glob('*.png'):
            shutil.copy(fr, pub / 'logo3d' / fr.name)
        props['pickFrames'] = {'dir': 'logo3d/', 'count': len(list(frames.glob('*.png')))}
    for nome in plan.get('hf', {}):
        r = plan['_pasta'] / f'hf-{nome}' / 'renders' / f'{nome}.mp4'
        if r.exists():
            shutil.copy(r, pub / 'ins' / f'hf-{nome}.mp4')
    props['dir'] = f"projects/{plan['slug']}/"
    props['base'] = 'base.mp4'
    props['captions'] = json.loads((plan['_pasta'] / 'legendas.json').read_text(encoding='utf-8'))
    (plan['_pasta'] / 'props.json').write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding='utf-8')
    print('props:', plan['_pasta'] / 'props.json')


def cmd_renderizar(plan, ate=None):
    props = plan['_pasta'] / 'props.json'
    nome = 'motion-amostra.mp4' if ate else 'motion-completo.mp4'
    extra = ['--frames=0-%d' % (round(ate * FPS) - 1)] if ate else []
    npx = shutil.which('npx') or 'npx'
    run([npx, 'remotion', 'render', 'src/index.ts', 'LegendaCinetica', plan['_pasta'] / nome, f'--props={props}', '--codec=h264', '--crf=16',
         '--concurrency=6', '--timeout=180000', '--log=error', *extra], cwd=REMOTION)
    print('saída:', plan['_pasta'] / nome)


# ---------------------------------------------------------------- áudio
def cmd_audio(plan):
    a = plan['_pasta'] / 'audio'
    a.mkdir(parents=True, exist_ok=True)
    voz_src = rel(plan, plan.get('voz', plan['video']))
    alvo = plan.get('voz_lufs', -16.5)
    ganho = alvo - lufs(voz_src)
    voz = a / 'voz.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', voz_src, '-vn', '-af', f'volume={ganho:.2f}dB,alimiter=limit=0.76:attack=3:release=60:level=disabled', '-ar', 48000, '-c:a', 'pcm_s24le', voz])
    m = plan.get('musica')
    if not m:
        return
    dur = plan['remotion']['duration']
    cta = m.get('cta_em', dur)
    src = rel(plan, m['arquivo'])
    medida = lufs(src, ('-ss', str(m.get('inicio', 0)), '-t', str(min(cta, dur))))
    voz_lu = lufs(voz)
    leito = voz_lu + m.get('relativo_db', -12) - medida
    cheio = m.get('cta_lufs', -11) - lufs(src, ('-ss', str(m.get('inicio', 0) + cta), '-t', str(max(1, dur - cta))))
    sobe = m.get('subida_s', 3)
    g = f"if(lt(t,{cta}),{leito:.2f},if(lt(t,{cta + sobe}),{leito:.2f}+{cheio - leito:.2f}*pow((t-{cta})/{sobe},1.6),{cheio:.2f}))"
    run(['ffmpeg', '-v', 'error', '-y', '-ss', m.get('inicio', 0), '-t', dur, '-i', src, '-af',
         f"volume='pow(10,({g})/20)':eval=frame,afade=t=in:st=0:d=1.2,afade=t=out:st={dur - 1.4}:d=1.4,alimiter=limit=0.89:level=disabled",
         '-ar', 48000, '-ac', 2, '-c:a', 'pcm_s24le', a / 'musica.wav'])
    print(f'voz {lufs(voz):.1f} LUFS · música no leito {lufs(a / "musica.wav", ("-ss", "2", "-t", str(cta - 3))):.1f} LUFS')


# ---------------------------------------------------------------- Concat
def cmd_montar(plan):
    sys.path.insert(0, str(ROOT / 'scripts'))
    import concat_rpc as rpc
    settings = json.loads(rpc.settings_path().read_text(encoding='utf-8-sig'))
    nome = plan.get('concat_nome', plan['slug'])
    P = str(Path.home() / 'Videos' / 'Concat' / nome).replace('\\', '/')

    def call(method, **params):
        return rpc.invoke(settings, method, params, timeout=120)['result']

    def clips(d):
        return d['clips'] if 'clips' in d else next(t['clips'] for t in d['timelines'] if t['id'] == d['activeTimelineId'])

    def add(file, track):
        call('media.import', path=P, file=str(file))
        d = call('project.document', path=P)
        mid = next(m['id'] for m in d['media'] if Path(m['path']).resolve() == Path(file).resolve())
        call('edit.apply', path=P, command={'op': 'addClip', 'mediaId': mid, 'trackId': track, 'start': 0})

    call('project.create', location=str(Path(P).parent).replace('\\', '/'), name=nome, video={'width': 1080, 'height': 1920, 'rateNum': 30, 'rateDen': 1})
    motion = plan['_pasta'] / ('motion-completo.mp4' if (plan['_pasta'] / 'motion-completo.mp4').exists() else 'motion-amostra.mp4')
    add(motion, 'T1')
    add(plan['_pasta'] / 'audio' / 'voz.wav', 'T2')
    if (plan['_pasta'] / 'audio' / 'musica.wav').exists():
        add(plan['_pasta'] / 'audio' / 'musica.wav', 'T3')
    d = call('project.document', path=P)
    for c in clips(d):
        print(c['id'], c.get('trackId'), round(c['start'], 3), round(c['duration'], 3))
    call('project.save', path=P)
    (plan['_pasta'] / 'export.json').write_text(json.dumps({'path': P, 'output': P + f'/{nome}.mp4', 'preset': 'medium', 'crf': 18}), encoding='utf-8')
    (plan['_pasta'] / 'fechar.json').write_text(json.dumps({'path': P, 'save': True}), encoding='utf-8')
    print('Salvo. Exporte: python scripts/concat_rpc.py export.run --params', plan['_pasta'] / 'export.json', '--sample --wait')


# ---------------------------------------------------------------- exemplo sintético
def cmd_exemplo(pasta):
    from PIL import Image, ImageDraw
    d = Path(pasta).resolve()
    (d / 'midia').mkdir(parents=True, exist_ok=True)
    m = d / 'midia'
    # base: parede clara com duas "pessoas" (blocos) e tom de 220 Hz como voz
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0xd8cfc0:s=540x960:d=8:r=30', '-f', 'lavfi', '-i', 'sine=f=220:d=8',
         '-vf', 'drawbox=x=90:y=250:w=150:h=560:c=0x1d2433:t=fill,drawbox=x=300:y=220:w=160:h=600:c=0x26221d:t=fill,'
                'drawbox=x=120:y=150:w=90:h=110:c=0xb88a6a:t=fill,drawbox=x=335:y=120:w=90:h=110:c=0xc09070:t=fill',
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-shortest', m / 'base.mp4'])
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=s=720x1280:d=6:r=30', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', m / 'insert.mp4'])
    img = Image.new('RGBA', (600, 640), (0, 0, 0, 0))
    ImageDraw.Draw(img).polygon([(300, 620), (40, 200), (120, 40), (300, 10), (480, 40), (560, 200)], fill=(212, 160, 70, 255))
    ImageDraw.Draw(img).text((215, 260), 'LOGO', fill=(20, 16, 12, 255), font_size=72)
    img.save(m / 'logo.png')
    words = [{'w': w, 't': round(.4 + i * .42, 2), 'e': round(.4 + i * .42 + .36, 2)} for i, w in
             enumerate('esta é uma legenda sintética, palavra grande, com muito brilho dourado agora'.split())]
    (m / 'words.json').write_text(json.dumps(words, ensure_ascii=False), encoding='utf-8')
    exemplo = json.loads((ROOT / 'motion' / 'remotion' / 'templates' / 'legenda-cinetica-cta.json').read_text(encoding='utf-8'))
    exemplo['pasta'] = 'trabalho'
    for k in ('video', 'transcricao', 'logo'):
        exemplo[k] = 'midia/' + Path(exemplo[k]).name
    exemplo['inserts'] = {'demo': {'fonte': 'midia/insert.mp4', 'inicio': 0.5, 'dur': 2.6}}
    (d / 'plano.json').write_text(json.dumps(exemplo, ensure_ascii=False, indent=1), encoding='utf-8')
    print('exemplo criado:', d / 'plano.json')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['exemplo', 'legendas', 'logo3d', 'hf', 'preparar', 'renderizar', 'audio', 'montar'])
    ap.add_argument('plano', nargs='?')
    ap.add_argument('--pasta')
    ap.add_argument('--ate', type=float)
    a = ap.parse_args()
    if a.cmd == 'exemplo':
        return cmd_exemplo(a.pasta or 'Renders/legenda-cinetica-exemplo')
    plan = load(a.plano)
    {'legendas': cmd_legendas, 'logo3d': cmd_logo3d, 'hf': cmd_hf, 'preparar': cmd_preparar, 'audio': cmd_audio, 'montar': cmd_montar}.get(a.cmd, lambda p: cmd_renderizar(p, a.ate))(plan)


if __name__ == '__main__':
    main()
