"""Blender local: preparar cena procedural, renderizar PNGs e gerar amostra MP4."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
IDENTITY = ROOT / 'motion/identity/editorial-v1'
SCENE = ROOT / 'motion/blender/editorial_scene.py'


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def find_blender(explicit=None):
    requested = explicit or os.environ.get('BLENDER_EXECUTABLE')
    if requested:
        path = Path(requested)
        if not path.is_file():
            raise ValueError('Executável Blender informado não existe')
        return path.resolve()
    binary = shutil.which('blender')
    if binary:
        return Path(binary)
    base = Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'Blender Foundation'
    candidates = sorted(base.glob('Blender */blender.exe'), reverse=True)
    if not candidates:
        raise ValueError('Blender ausente. Instale pelo site oficial ou use --blender CAMINHO')
    return candidates[0]


def validate(p):
    if not isinstance(p, dict) or p.get('version') != 1 or p.get('templateId') != 'editorial-3d':
        raise ValueError('Plano deve usar templateId editorial-3d, version 1')
    if p.get('subject') not in ('elementos', 'personagem', 'texto'):
        raise ValueError('subject deve ser elementos, personagem ou texto')
    if (p.get('width'), p.get('height')) not in ((960, 540), (1920, 1080), (540, 960), (1080, 1920)):
        raise ValueError('Use 960x540, 1920x1080, 540x960 ou 1080x1920')
    if p.get('fps') not in (24, 30, 60):
        raise ValueError('fps: 24, 30 ou 60')
    duration = p.get('duration')
    if type(duration) not in (int, float) or not math.isfinite(duration) or not 2 <= duration <= 15:
        raise ValueError('duration: de 2 a 15 segundos')
    if not math.isclose(duration * p['fps'], round(duration * p['fps']), abs_tol=1e-7):
        raise ValueError('duration deve corresponder a frames inteiros')
    for key, limit in [('title', 44), ('brand', 24)]:
        value = p.get(key)
        if not isinstance(value, str) or not value.strip() or len(value) > limit or any(ord(c) < 32 and c != '\n' for c in value):
            raise ValueError(f'{key}: texto obrigatório de até {limit} caracteres')
    if len(p['title'].split('\n')) > 2 or any(not line.strip() or len(line) > 23 for line in p['title'].split('\n')) or '\n' in p['brand']:
        raise ValueError('Título: até duas linhas de 23 caracteres. Marca: uma linha')
    if type(p.get('fixture')) is not bool or type(p.get('transparent')) is not bool:
        raise ValueError('fixture e transparent devem ser booleanos explícitos')
    return round(duration * p['fps'])


def command(binary, folder, mode):
    return [str(binary), '--background', '--factory-startup', '--offline-mode', '--disable-autoexec', '--python-exit-code', '1', '--python', str(folder / 'editorial_scene.py'), '--', '--pasta', str(folder), '--modo', mode]


def execute(args, profile=None):
    env = os.environ.copy()
    if profile:
        # Isola extensões/configuração; nunca usa ou altera o perfil pessoal.
        profile.mkdir(parents=True, exist_ok=True)
        env['BLENDER_USER_RESOURCES'] = str(profile)
        for name, relative in [('CONFIG', 'config'), ('SCRIPTS', 'scripts'), ('EXTENSIONS', 'extensions'), ('DATAFILES', 'datafiles')]:
            path = profile / relative
            path.mkdir(exist_ok=True)
            env[f'BLENDER_USER_{name}'] = str(path)
        env['XDG_CACHE_HOME'] = str(profile / 'cache')
    subprocess.run([str(x) for x in args], check=True, env=env)


def prepare(plan_path, destination, binary):
    p = read_json(plan_path)
    validate(p)
    if destination.exists():
        raise ValueError('Pasta já existe. Use outra pasta para preservar a versão anterior')
    identity = read_json(IDENTITY / 'tokens.json')
    for role in ('paper', 'ink', 'accent'):
        if not re.fullmatch(r'#[0-9A-Fa-f]{6}', identity['colors'][role]):
            raise ValueError('Cor inválida na identidade compartilhada')
    fonts = {}
    overrides = p.get('fontFiles', {})
    if not isinstance(overrides, dict) or set(overrides) - {'display', 'sans', 'mono'}:
        raise ValueError('fontFiles aceita display, sans e mono')
    for role, data in identity['typography'].items():
        supplied = overrides.get(role)
        if supplied is not None and (not isinstance(supplied, str) or '://' in supplied):
            raise ValueError('Use fontes locais TTF ou OTF')
        font = (plan_path.parent / supplied).resolve() if supplied else Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / data['localFile']
        if not font.is_file() or font.suffix.lower() not in ('.ttf', '.otf'):
            raise ValueError(f'Fonte ausente: {role}; configure fontFiles no plano')
        fonts[role] = font
    destination.mkdir(parents=True)
    (destination / 'assets').mkdir()
    for role, font in fonts.items():
        shutil.copyfile(font, destination / 'assets' / f'{role}{font.suffix.lower()}')
    for source, target in [(SCENE, 'editorial_scene.py'), (IDENTITY / 'tokens.json', 'tokens.json'), (IDENTITY / 'DESIGN.md', 'DESIGN.md')]:
        shutil.copyfile(source, destination / target)
    (destination / 'plano.local.json').write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding='utf-8')
    execute(command(binary, destination, 'preparar'), destination / '.blender-user')
    if not (destination / 'cena.blend').is_file():
        raise ValueError('Blender não gerou cena.blend; confira o log')
    sources = {f.relative_to(destination).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(destination.rglob('*')) if f.is_file() and '.blender-user' not in f.relative_to(destination).parts}
    manifest = {'engine': 'blender', 'editor': 'concat', 'templateId': p['templateId'], 'reviewStatus': 'pending', 'identityId': identity['id'], 'fixture': p['fixture'], 'transparent': p['transparent'], 'fps': p['fps'], 'width': p['width'], 'height': p['height'], 'duration': p['duration'], 'frames': validate(p), 'files': sources}
    (destination / 'manifest.local.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    return manifest


def render(folder, binary):
    p = read_json(folder / 'plano.local.json')
    count = validate(p)
    frames = folder / 'frames'
    if frames.exists():
        raise ValueError('frames já existe; não repita render após falha/timeout sem conferir o estado. Prepare nova pasta')
    frames.mkdir()
    execute(command(binary, folder, 'renderizar'), folder / '.blender-user')
    found = sorted(frames.glob('*.png'))
    expected = [f'{i:04d}.png' for i in range(1, count + 1)]
    if [f.name for f in found] != expected or any(f.stat().st_size == 0 for f in found):
        raise ValueError('Sequência PNG incompleta; confira o log sem sobrescrever os arquivos')
    return count


def encode(folder, output):
    p = read_json(folder / 'plano.local.json')
    count = validate(p)
    if p['transparent']:
        raise ValueError('MP4 não preserva alfa. Use os PNGs RGBA num criador de motion e valide a composição antes do Concat')
    if output.exists():
        raise ValueError('Saída existe; use novo nome')
    if output.suffix.lower() != '.mp4':
        raise ValueError('Amostra opaca exige saída .mp4')
    if [f.name for f in sorted((folder / 'frames').glob('*.png'))] != [f'{i:04d}.png' for i in range(1, count + 1)]:
        raise ValueError('Sequência PNG incompleta')
    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        raise ValueError('FFmpeg ausente no PATH')
    output.parent.mkdir(parents=True, exist_ok=True)
    execute([ffmpeg, '-hide_banner', '-loglevel', 'error', '-n', '-framerate', p['fps'], '-start_number', '1', '-i', folder / 'frames/%04d.png', '-frames:v', count, '-an', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', output])
    record = {'reviewStatus': 'pending', 'engine': 'blender', 'file': output.name, 'sha256': hashlib.sha256(output.read_bytes()).hexdigest(), 'frames': count, 'fps': p['fps'], 'duration': p['duration']}
    output.with_suffix('.review.local.json').write_text(json.dumps(record, indent=2), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blender', type=Path)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('doctor')
    for name in ('validar', 'preparar'):
        item = sub.add_parser(name)
        item.add_argument('plano', type=Path)
        if name == 'preparar':
            item.add_argument('--pasta', type=Path, required=True)
    for name in ('renderizar', 'amostra'):
        item = sub.add_parser(name)
        item.add_argument('--pasta', type=Path, required=True)
        if name == 'amostra':
            item.add_argument('--saida', type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == 'doctor':
            binary = find_blender(args.blender)
            version = subprocess.check_output([str(binary), '--version'], text=True).splitlines()[0]
            print(json.dumps({'blender': str(binary), 'version': version, 'ffmpeg': bool(shutil.which('ffmpeg')), 'editor': 'concat'}, ensure_ascii=False))
        elif args.command == 'validar':
            print(f'Plano válido: {validate(read_json(args.plano))} frames')
        elif args.command == 'preparar':
            prepare(args.plano.resolve(), args.pasta.resolve(), find_blender(args.blender))
        elif args.command == 'renderizar':
            print(f'{render(args.pasta.resolve(), find_blender(args.blender))} frames renderizados')
        else:
            encode(args.pasta.resolve(), args.saida.resolve())
    except (ValueError, OSError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
