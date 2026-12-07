"""Template MOTION AMARELO: corte 9:16 que alterna câmera e tipografia cinética amarela/preta (HyperFrames).

Uso (na raiz do repositório):
  python scripts/motion_amarelo/rodar.py validar --props C:/edicao/props.json
  python scripts/motion_amarelo/rodar.py montar  --props C:/edicao/props.json [--projeto C:/edicao/projeto] [--refazer-midia]
  python scripts/motion_amarelo/rodar.py checar  --projeto C:/edicao/projeto
  python scripts/motion_amarelo/rodar.py render  --projeto C:/edicao/projeto --saida C:/edicao/corte.mp4
  python scripts/motion_amarelo/rodar.py abrir   --projeto C:/edicao/projeto     (preview editável do HyperFrames)

O original só é lido: `montar` recorta a faixa da aula (`recorte`), corta entrada/saída e
normaliza a voz em −14 LUFS dentro de <projeto>/assets. Caminhos relativos do props são lidos
a partir da pasta do props.json.
"""
import argparse, json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import amarelo as gogo  # noqa: E402

HF = "hyperframes@0.10.15"


def run(cmd, **kw):
    print(">", " ".join(str(c) for c in cmd)[:220], flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def ler_props(caminho):
    p = Path(caminho).resolve()
    return p, json.loads(p.read_text(encoding="utf-8"))


def preparar_midia(props, base, assets, refazer):
    assets.mkdir(parents=True, exist_ok=True)
    fonte = (base / props["fonte"]).resolve()
    ent, sai = float(props["entrada"]), float(props["saida"])
    aula, voz = assets / "aula.mp4", assets / "voz.m4a"
    vf = []
    if props.get("recorte"):
        vf.append(f"crop={props['recorte']}")
    vf.append("unsharp=5:5:0.6")  # mantém a resolução da faixa: as aproximações ficam mais nítidas
    if refazer or not aula.exists():
        run(["ffmpeg", "-v", "error", "-y", "-ss", ent, "-to", sai, "-i", fonte, "-vf", ",".join(vf), "-an",
             "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-g", "30", "-pix_fmt", "yuv420p", aula])
    if refazer or not voz.exists():
        dur = sai - ent
        af = f"afade=t=in:d=0.04,afade=t=out:st={dur - 0.15:.3f}:d=0.15,loudnorm=I=-14:TP=-1.5:LRA=11"
        run(["ffmpeg", "-v", "error", "-y", "-ss", ent, "-to", sai, "-i", fonte, "-vn", "-af", af,
             "-ar", "48000", "-c:a", "aac", "-b:a", "192k", voz])


def cmd_validar(a):
    _, props = ler_props(a.props)
    erros = gogo.validar(props)
    print("ok" if not erros else "\n".join(erros))
    return 1 if erros else 0


def cmd_montar(a):
    p, props = ler_props(a.props)
    projeto = Path(a.projeto).resolve() if a.projeto else p.parent / "projeto"
    arquivos = gogo.gerar(props)
    if props.get("fonte"):
        preparar_midia(props, p.parent, projeto / "assets", a.refazer_midia)
    for rel, conteudo in arquivos.items():
        f = projeto / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(conteudo, encoding="utf-8")
    (projeto / "package.json").write_text(json.dumps({
        "name": projeto.name.lower().replace(" ", "-"), "private": True, "type": "module",
        "scripts": {k: f"npx --yes {HF} {v}" for k, v in
                    {"dev": "preview", "check": "check", "render": "render --quality delivery"}.items()}},
        indent=2), encoding="utf-8")
    (projeto / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True}, "authoringSkill": "hyperframes"}, indent=2), encoding="utf-8")
    (projeto / "meta.json").write_text(json.dumps({"id": projeto.name, "name": projeto.name}, indent=2), encoding="utf-8")
    print("projeto montado em", projeto)
    return 0


def cmd_checar(a):
    return subprocess.run(["npx", "--yes", HF, "check"], cwd=a.projeto, shell=True).returncode


def cmd_render(a):
    saida = Path(a.saida).resolve()
    saida.parent.mkdir(parents=True, exist_ok=True)
    return subprocess.run(["npx", "--yes", HF, "render", "--quality", "delivery", "--fps", "30",
                           "--output", str(saida)], cwd=a.projeto, shell=True).returncode


def cmd_abrir(a):
    return subprocess.run(["npx", "--yes", HF, "preview"], cwd=a.projeto, shell=True).returncode


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("validar"); s.add_argument("--props", required=True); s.set_defaults(f=cmd_validar)
    s = sub.add_parser("montar"); s.add_argument("--props", required=True); s.add_argument("--projeto")
    s.add_argument("--refazer-midia", action="store_true"); s.set_defaults(f=cmd_montar)
    for nome, f in (("checar", cmd_checar), ("abrir", cmd_abrir)):
        s = sub.add_parser(nome); s.add_argument("--projeto", required=True); s.set_defaults(f=f)
    s = sub.add_parser("render"); s.add_argument("--projeto", required=True); s.add_argument("--saida", required=True)
    s.set_defaults(f=cmd_render)
    a = ap.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
