"""Template ANTES × AGORA NEON: corte 9:16 "N mudanças" com motion neon verde/vermelho (HyperFrames).

Uso (na raiz do repositório):
  python scripts/antes_agora_neon/rodar.py transcrever --video C:/edicao/fonte.mp4 --saida C:/edicao/palavras.json [--inicio 1095]
  python scripts/antes_agora_neon/rodar.py validar --props C:/edicao/props.json
  python scripts/antes_agora_neon/rodar.py montar  --props C:/edicao/props.json [--projeto C:/edicao/projeto]
  python scripts/antes_agora_neon/rodar.py checar  --projeto C:/edicao/projeto
  python scripts/antes_agora_neon/rodar.py abrir   --projeto C:/edicao/projeto
  python scripts/antes_agora_neon/rodar.py render  --projeto C:/edicao/projeto --saida C:/edicao/corte.mp4 [--ate 18]

O original só é lido. `montar` corta os trechos nos limites das palavras (base.mp4 + voz.m4a em
<projeto>/assets), grava <projeto>/corte.json com as palavras no tempo do corte e gera as cenas.
`render` renderiza e normaliza a voz em −14 LUFS / −1,5 dBTP (loudnorm em 2 passadas, vídeo copiado).
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import neon  # noqa: E402

HF = "hyperframes@0.10.15"
PRE, POS = 0.06, 0.10


def run(cmd, **kw):
    print(">", " ".join(str(c) for c in cmd)[:220], flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def ler_props(caminho):
    p = Path(caminho).resolve()
    return p, json.loads(p.read_text(encoding="utf-8"))


def montar_corte(props, palavras):
    """Trechos da fonte (segundos) -> limites de corte presos às palavras + palavras no tempo do corte."""
    segs, saida, t = [], [], 0.0
    for a, b, tipo in props["trechos"]:
        idx = [i for i, w in enumerate(palavras) if a - 0.02 <= w["s"] <= b + 0.02]
        if not idx:
            raise ValueError(f"nenhuma palavra começa no trecho {a}–{b}")
        i, j = idx[0], idx[-1]
        ini = palavras[i]["s"] - PRE
        if i > 0:
            ini = max(ini, palavras[i - 1]["e"] + 0.01)
        fim = palavras[j]["e"] + POS
        if j + 1 < len(palavras):
            fim = min(fim, palavras[j + 1]["s"] - 0.01)
        segs.append(dict(ini=round(ini, 3), fim=round(fim, 3), tipo=tipo, corte_ini=round(t, 3)))
        for w in palavras[i:j + 1]:
            saida.append(dict(w=w["w"], s=round(w["s"] - ini + t, 3), e=round(w["e"] - ini + t, 3)))
        t += fim - ini
        segs[-1]["corte_fim"] = round(t, 3)
    return dict(trechos=segs, duracao=round(t, 3), palavras=saida)


def cortar_midia(fonte, corte, offset, assets):
    assets.mkdir(parents=True, exist_ok=True)
    f = []
    for k, s in enumerate(corte["trechos"]):
        a0, a1 = s["ini"] - offset, s["fim"] - offset
        f.append(f"[0:v]trim={a0:.3f}:{a1:.3f},setpts=PTS-STARTPTS[v{k}]")
        f.append(f"[0:a]atrim={a0:.3f}:{a1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={a1 - a0 - 0.015:.3f}:d=0.015[a{k}]")
    n = len(corte["trechos"])
    f.append("".join(f"[v{k}][a{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=1[v][a]")
    base = assets / "base.mp4"
    comum = ["ffmpeg", "-v", "error", "-y", "-i", fonte, "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]", "-r", "30", "-g", "30"]
    try:
        run(comum + ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "18", "-c:a", "aac", "-b:a", "256k", base])
    except subprocess.CalledProcessError:
        run(comum + ["-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "256k", base])
    run(["ffmpeg", "-v", "error", "-y", "-i", base, "-vn", "-c:a", "copy", assets / "voz.m4a"])


def cmd_transcrever(a):
    from faster_whisper import WhisperModel
    try:
        m = WhisperModel("large-v3", device="cuda", compute_type="float16")
        segs, _ = m.transcribe(a.video, language="pt", word_timestamps=True)
        segs = list(segs)
    except Exception as e:  # sem CUDA/cuBLAS: cai para a CPU
        print("GPU indisponível, usando CPU:", str(e)[:120])
        m = WhisperModel("medium", device="cpu", compute_type="int8")
        segs, _ = m.transcribe(a.video, language="pt", word_timestamps=True)
        segs = list(segs)
    ws = [dict(w=w.word.strip(), s=round(w.start + a.inicio, 2), e=round(w.end + a.inicio, 2)) for s in segs for w in s.words]
    Path(a.saida).write_text(json.dumps(ws, ensure_ascii=False, indent=0), encoding="utf-8")
    print(len(ws), "palavras em", a.saida)
    return 0


def _corte_de(props, base):
    palavras = json.loads((base / props["palavras"]).read_text(encoding="utf-8"))
    return montar_corte(props, palavras)


def cmd_validar(a):
    p, props = ler_props(a.props)
    erros = neon.validar(props)
    if not erros:
        try:
            erros = neon.validar(props, _corte_de(props, p.parent))
        except (ValueError, FileNotFoundError) as e:
            erros = [str(e)]
    print("ok" if not erros else "\n".join(erros))
    return 1 if erros else 0


def cmd_montar(a):
    p, props = ler_props(a.props)
    projeto = Path(a.projeto).resolve() if a.projeto else p.parent / "projeto"
    corte = _corte_de(props, p.parent)
    sfx = Path(props["sfx"]) if props.get("sfx") else None
    if sfx and not sfx.is_absolute():
        sfx = p.parent / sfx
    com_sfx = bool(sfx) and all((sfx / x).exists() for x in neon.SFX_ARQS)
    if props.get("sfx") and not com_sfx:
        print("aviso: pasta de efeitos sem", ", ".join(neon.SFX_ARQS), "— seguindo sem efeitos")
    arquivos = neon.gerar(props, corte, com_sfx=com_sfx)
    cortar_midia((p.parent / props["fonte"]).resolve(), corte, float(props.get("offset_fonte", 0)), projeto / "assets")
    if com_sfx:
        (projeto / "assets" / "sfx").mkdir(parents=True, exist_ok=True)
        for x in neon.SFX_ARQS:
            shutil.copy2(sfx / x, projeto / "assets" / "sfx" / x)
    for rel, conteudo in arquivos.items():
        f = projeto / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(conteudo, encoding="utf-8")
    (projeto / "corte.json").write_text(json.dumps(corte, ensure_ascii=False, indent=1), encoding="utf-8")
    (projeto / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True}, "authoringSkill": "hyperframes"}, indent=2), encoding="utf-8")
    (projeto / "meta.json").write_text(json.dumps({"id": projeto.name, "name": projeto.name}), encoding="utf-8")
    for s in corte["trechos"]:
        print(f'{s["tipo"]:7} fonte {s["ini"]:.2f}-{s["fim"]:.2f}  corte {s["corte_ini"]:.2f}-{s["corte_fim"]:.2f}')
    print("projeto montado em", projeto, "· duração", corte["duracao"], "s")
    return 0


def cmd_checar(a):
    return subprocess.run(["npx", "--yes", HF, "check"], cwd=a.projeto, shell=True).returncode


def cmd_abrir(a):
    return subprocess.run(["npx", "--yes", HF, "preview"], cwd=a.projeto, shell=True).returncode


def cmd_render(a):
    saida = Path(a.saida).resolve()
    saida.parent.mkdir(parents=True, exist_ok=True)
    bruto = saida.with_name(saida.stem + "-bruto.mp4")
    cmd = ["npx", "--yes", HF, "render", "--quality", "delivery", "--fps", "30", "--output", str(bruto)]
    if a.ate:
        cmd += ["--end", str(a.ate)]
    rc = subprocess.run(cmd, cwd=a.projeto, shell=True).returncode
    if rc:
        return rc
    alvo = "I=-14:TP=-1.5:LRA=11"
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(bruto), "-af", f"loudnorm={alvo}:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", med.stderr)[-1])
    af = (f"loudnorm={alvo}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.83:level=false")
    run(["ffmpeg", "-v", "error", "-y", "-i", bruto, "-af", af, "-ar", "48000", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida])
    bruto.unlink()
    print("ok", saida, "· voz medida antes:", m["input_i"], "LUFS")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("transcrever"); s.add_argument("--video", required=True); s.add_argument("--saida", required=True)
    s.add_argument("--inicio", type=float, default=0.0, help="segundo da fonte original em que o vídeo baixado começa")
    s.set_defaults(f=cmd_transcrever)
    s = sub.add_parser("validar"); s.add_argument("--props", required=True); s.set_defaults(f=cmd_validar)
    s = sub.add_parser("montar"); s.add_argument("--props", required=True); s.add_argument("--projeto"); s.set_defaults(f=cmd_montar)
    for nome, f in (("checar", cmd_checar), ("abrir", cmd_abrir)):
        s = sub.add_parser(nome); s.add_argument("--projeto", required=True); s.set_defaults(f=f)
    s = sub.add_parser("render"); s.add_argument("--projeto", required=True); s.add_argument("--saida", required=True)
    s.add_argument("--ate", type=float, help="renderiza só até este segundo (amostra)"); s.set_defaults(f=cmd_render)
    a = ap.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
