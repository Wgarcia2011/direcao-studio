"""Templates de CAPA 9:16 (1080x1920): oito estilos de texto e montagem sobre um quadro do vídeo.

Uso (na raiz do repositório):
  python scripts/capas/capas.py listar
  python scripts/capas/capas.py gerar --props C:/edicao/capa.json

Saem dois arquivos: <saida>.png (capa pronta) e <saida>-texto.png (só o texto, transparente,
para pôr no Concat). Caminhos do props são relativos à pasta do JSON. Tudo roda no PC:
Chrome/Edge sem janela para o texto, OpenCV para achar o rosto, rembg só quando há recorte.

Marcação do texto: | quebra a linha, **forte**, *itálico/destaque*, _fino/segunda cor_.
"""
import argparse, html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
FONTES_EDITOR = RAIZ / "editor/src/crates/concat-text/fonts"
W, H = 1080, 1920
GRADE = (240, 1680)          # parte que aparece na grade 3:4 do perfil do Instagram
MARGEM = 64

# posicao: topo = acima da cabeça; peito = abaixo do queixo; fs = maior letra permitida
TEMPLATES = {
    "titulo-misto":       dict(nome="TÍTULO MISTO", posicao="topo", grade="quente", fs=200, palavras=6),
    "palavra-laranja":    dict(nome="PALAVRA LARANJA", posicao="peito", grade="nenhuma", fs=96, palavras=6),
    "rabisco-na-parede":  dict(nome="RABISCO NA PAREDE", posicao="topo", grade="quente", fs=130, palavras=9),
    "olhando-o-card":     dict(nome="OLHANDO O CARD", posicao="peito", grade="quente", fs=58, palavras=6),
    "bloco-creme":        dict(nome="BLOCO CREME", posicao="peito", grade="teal", fs=230, palavras=11),
    "pincel-torto":       dict(nome="PINCEL TORTO", posicao="topo", grade="nenhuma", fs=190, palavras=9),
    "prova-na-mao":       dict(nome="PROVA NA MÃO", posicao="topo", grade="nenhuma", fs=92, palavras=6),
    "noticia-comentada":  dict(nome="NOTÍCIA COMENTADA", posicao=[860, 1120], grade="nenhuma", fs=70, palavras=12),
    "plaquinhas-3d":      dict(nome="PLAQUINHAS 3D", posicao="topo", grade="nenhuma", fs=120, palavras=9),
    "tarja-secreta":      dict(nome="TARJA SECRETA", posicao="peito", grade="nenhuma", fs=112, palavras=7),
}

FONTES = {
    "Mont": [(800, FONTES_EDITOR / "Montserrat-ExtraBold.ttf"), (900, FONTES_EDITOR / "Montserrat-Black.ttf")],
    "Int": [(400, FONTES_EDITOR / "Inter-Regular.ttf"), (600, FONTES_EDITOR / "Inter-SemiBold.ttf"),
            (700, FONTES_EDITOR / "Inter-Bold.ttf"), (900, FONTES_EDITOR / "Inter-Black.ttf")],
    "Marker": [(400, FONTES_EDITOR / "PermanentMarker-Regular.ttf")],
    "Giz": [(400, FONTES_EDITOR / "ShadowsIntoLightTwo-Regular.ttf")],
    "Play": [(400, AQUI / "fontes/PlayfairDisplay.ttf")],
    "PlayBI": [(900, AQUI / "fontes/PlayfairDisplay-BlackItalic.ttf")],
}

CSS = {
    "titulo-misto": """
      #t{font:600 1em Int;color:#fff;line-height:.98;letter-spacing:-.035em;text-shadow:.03em .035em .02em #0007,0 .05em .14em #0005}
      b{font:900 1.22em Int} i{font:900 1.32em/.8 PlayBI;letter-spacing:-.02em} s{font:400 1.08em Play}""",
    "palavra-laranja": """
      #t{font:600 1em Int;color:#fff;line-height:1.02;letter-spacing:-.04em;text-shadow:0 .03em .12em #000a}
      b{font:900 1.5em Int;color:#ff7a12;text-transform:uppercase;letter-spacing:-.045em}""",
    "rabisco-na-parede": """
      #t{font:400 1em Giz;color:#b3261a;line-height:1.12;letter-spacing:.02em;-webkit-text-stroke:.035em currentColor}
      b{font-weight:400;font-size:1.4em} s,i{color:#23364a} .l:nth-child(even){transform:rotate(1.4deg)} .l:nth-child(odd){transform:rotate(-1.2deg)}
      #t .r2,#t .r3{position:absolute;inset:0;opacity:.8} .r1{filter:url(#f1)} .r2{filter:url(#f2)} .r3{filter:url(#f3)}""",
    "olhando-o-card": """
      #t{font:600 1em Int;font-style:italic;color:#fff;letter-spacing:-.03em;text-shadow:0 .04em .12em #000c} b,i{font:inherit;color:#ffe81a}""",
    "bloco-creme": """
      #t{font:900 1em Mont;color:#f8e2bf;text-transform:uppercase;line-height:.98;letter-spacing:-.015em;text-shadow:0 .02em .1em #0004} b,i,s{font:inherit}""",
    "pincel-torto": """
      #t{font:400 1em Marker;color:#fff;line-height:.98;text-transform:uppercase;text-shadow:.03em .04em .05em #000b}
      b{font-weight:400;font-size:1.45em}
      .redondo #t{font:900 1em Mont;text-transform:none;letter-spacing:-.03em;line-height:1} .redondo b{font:inherit;font-size:1.25em}""",
    "prova-na-mao": """
      #t{font:900 1em Mont;color:#fff;text-transform:uppercase;line-height:1.2;-webkit-text-stroke:.14em #111;paint-order:stroke fill}
      b,i{font:inherit;background:#6a1fe0;border-radius:.16em;padding:.02em .14em;-webkit-text-stroke:0} s{font:inherit}""",
    "noticia-comentada": """
      #t{font:900 1em Int;font-style:italic;color:#fff;line-height:1.16;letter-spacing:-.02em;-webkit-text-stroke:.12em #2226;paint-order:stroke fill;text-shadow:0 .04em .14em #000b}
      b,i{font:inherit;color:#ffd21a}""",
    # linha comum = placa clara; **linha** = placa escura; *linha* = placa média com letra dourada, maior
    "plaquinhas-3d": """
      #t{font:800 1em Mont;letter-spacing:-.04em;line-height:1.02}
      .l{margin-top:-.02em} .l>span{display:inline-block;padding:.12em .42em .2em;border-radius:.24em;color:var(--tinta);
        background:linear-gradient(#fff5,#fff0 22%),var(--clara);text-shadow:0 .015em 0 #fff6;
        box-shadow:inset 0 .025em .03em #fff9,inset 0 -.03em .05em #0003,0 .03em 0 var(--clara2),0 .06em 0 var(--clara2),0 .13em .22em #0009}
      .l b,.l i{font:inherit;color:var(--clara);text-shadow:0 .014em 0 var(--clara2),0 .028em 0 var(--clara2),0 .042em 0 var(--sombra),0 .07em .09em #000a}
      .l:has(b)>span{background:linear-gradient(#fff3,#fff0 22%),var(--escura);box-shadow:inset 0 .025em .03em #fff6,0 .03em 0 var(--sombra),0 .06em 0 var(--sombra),0 .13em .22em #0009}
      .l:has(b){font-size:1.2em} .l:has(i){font-size:1.62em}
      .l:has(i)>span{background:linear-gradient(#fff4,#fff0 22%),var(--media);padding:.02em .34em .12em;box-shadow:inset 0 .02em .03em #fff8,0 .025em 0 var(--sombra),0 .05em 0 var(--sombra),0 .1em .18em #0009}
      .l i{color:var(--ouro)} .en{position:absolute;filter:drop-shadow(0 6px 5px #0008)}""",
    "tarja-secreta": """
      #t{font:800 1em Mont;color:#fff;letter-spacing:-.035em;line-height:1.16;-webkit-text-stroke:.11em #000;paint-order:stroke fill}
      .l b,.l i{font:inherit} .l:has(b)>span,.l:has(i)>span{display:inline-block;background:#c4253a;border-radius:.26em;padding:.04em .2em .08em}
      .l:last-child:not(:has(b)){transform:rotate(-2deg)} .emo{font:1.05em/1.15 'Segoe UI Emoji';-webkit-text-stroke:0}""",
}

# clara, sombra da clara, escura, média, ouro, sombra, tinta
PALETAS = {
    "cafe": ("#fbe6c8", "#c9a57c", "#7a4224", "#bd763a", "#ffdc8f", "#4d2612", "#4a2413"),
    "esquadrao": ("#eef8f7", "#a9c9c8", "#0d2340", "#12907f", "#ffffff", "#071528", "#0d2340"),
}
# enfeites das plaquinhas: forma, esquerda %, topo %, tamanho px, giro
ENFEITES = [("estrela", -9, -4, 96, -10), ("estrela", -11, 46, 62, 12), ("brilho", 93, -12, 70, 0), ("brilho", 102, 4, 54, 0),
            ("coracao", 104, 24, 42, 10), ("estrela", 102, 62, 46, 14), ("brilho", 101, 84, 44, 0), ("coracao", -5, 88, 44, -14)]
FORMAS = {
    "estrela": "M50 4 L63 36 L97 39 L71 61 L79 95 L50 77 L21 95 L29 61 L3 39 L37 36Z",
    "brilho": "M50 2 Q56 44 98 50 Q56 56 50 98 Q44 56 2 50 Q44 44 50 2Z",
    "coracao": "M50 92 C14 64 4 46 8 28 C14 6 42 6 50 28 C58 6 86 6 92 28 C96 46 86 64 50 92Z",
}

RABISCOS = {
    "estrelas": '<svg viewBox="0 0 300 220" width="300"><g fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round">'
                '<path d="M60 20 Q66 60 96 70 Q66 80 60 125 Q52 80 24 70 Q54 60 60 20Z"/>'
                '<path d="M205 40 Q214 98 262 112 Q214 126 205 190 Q194 126 150 112 Q196 98 205 40Z"/>'
                '<path d="M110 150 Q114 172 132 178 Q114 184 110 208 Q105 184 88 178 Q106 172 110 150Z"/></g></svg>',
    "lampada": '<svg viewBox="0 0 220 260" width="220"><g fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">'
               '<path d="M84 178 Q80 150 62 130 Q36 96 62 62 Q98 28 144 58 Q176 92 150 130 Q134 152 132 178 Z"/><path d="M88 198h42M94 216h30"/>'
               '<path d="M92 176 L84 112 L98 124 L108 108 L120 124 L132 110 L124 176"/><path d="M108 8V-2M26 40l-12-10M190 40l12-10M16 100H2M200 100h14"/></g></svg>',
    "seta": '<svg viewBox="0 0 240 260" width="220"><g fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M30 20 Q200 40 150 220"/><path d="M100 176 L148 228 L200 176"/></g></svg>',
}


def palavras(texto):
    return len(re.findall(r"\w+(?:[-'’]\w+)*", re.sub(r"[*_|]", " ", texto)))


def validar(p, base=None):
    erros = []
    t = TEMPLATES.get(p.get("template"))
    if not t:
        return [f"template desconhecido: {p.get('template')} (use: {', '.join(TEMPLATES)})"]
    obrigatorios = ["fundo", "texto", "saida"]
    obrigatorios += {"olhando-o-card": ["cartao"], "noticia-comentada": ["comentarista"]}.get(p["template"], [])
    erros += [f"falta '{c}'" for c in obrigatorios if not p.get(c)]
    if base is not None:
        erros += [f"arquivo não existe: {p[c]}" for c in ("fundo", "cartao", "comentarista", "objeto")
                  if p.get(c) and not (Path(base) / p[c]).is_file()]
    if p.get("paleta") and p["paleta"] not in PALETAS:
        erros.append(f"paleta deve ser uma de: {', '.join(PALETAS)}")
    if p.get("rabisco") and p["rabisco"] not in RABISCOS:
        erros.append(f"rabisco deve ser um de: {', '.join(RABISCOS)}")
    return erros


def marcar(texto, rabisco=False):
    """Marcação -> uma <div class=l> por linha."""
    linhas = []
    for linha in texto.split("|"):
        s = linha.strip()
        if rabisco:
            s = s.upper().replace("I", "i")
        s = html.escape(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
        s = re.sub(r"_(.+?)_", r"<s>\1</s>", s)
        linhas.append(f'<div class="l"><span>{s}</span></div>')
    return "".join(linhas)


# ---------- imagem ----------
def enquadrar(img, foco=(.5, .5), zoom=1.0, descer=0):
    """Recorta para 9:16 em volta do foco. `descer` empurra a foto e prolonga o topo, desfocado."""
    img = img.convert("RGB")
    e = max(W / img.width, H / img.height) * max(1.0, zoom)
    img = img.resize((round(img.width * e), round(img.height * e)), Image.LANCZOS)
    x = min(max(0, round(img.width * foco[0] - W / 2)), img.width - W)
    y = min(max(0, round(img.height * foco[1] - H / 2)), img.height - H)
    img = img.crop((x, y, x + W, y + H))
    if descer:
        # reflete o cenário; com a cabeça perto da borda, estica só a beirada para não duplicar a cabeça
        topo = min((cabeca(r)[1] for r in achar_rostos(img)), default=H)
        faixa = (ImageOps.flip(img.crop((0, 0, W, descer))) if topo > descer
                 else img.crop((0, 0, W, 8)).resize((W, descer), Image.BILINEAR))
        novo = Image.new("RGB", (W, H))
        novo.paste(faixa, (0, 0)); novo.paste(img, (0, descer))
        masc = Image.new("L", (W, H), 0)
        ImageDraw.Draw(masc).rectangle((0, 0, W, descer - 10), fill=255)
        img = Image.composite(novo.filter(ImageFilter.GaussianBlur(16)), novo, masc.filter(ImageFilter.GaussianBlur(24)))
    return img


def colorir(img, grade):
    if grade == "nenhuma":
        return img
    tom, forca, sat, luz = {"quente": ((255, 140, 60), .30, 1.05, .86), "teal": ((20, 120, 130), .40, .8, .74)}[grade]
    img = ImageEnhance.Brightness(ImageEnhance.Color(img).enhance(sat)).enhance(luz)
    img = Image.blend(img, ImageChops.soft_light(img, Image.new("RGB", img.size, tom)), min(1, forca * 2.2))
    vinheta = Image.new("L", (W, H), 150)
    ImageDraw.Draw(vinheta).ellipse((-260, -120, W + 260, H + 120), fill=255)
    return Image.composite(img, ImageEnhance.Brightness(img).enhance(.45), vinheta.filter(ImageFilter.GaussianBlur(190)))


def achar_rostos(img):
    import cv2, numpy as np
    cinza = cv2.equalizeHist(cv2.cvtColor(np.array(img), cv2.COLOR_RGB2GRAY))
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    caixas, _, pesos = det.detectMultiScale3(cinza, 1.06, 6, minSize=(150, 150), outputRejectLevels=True)
    if not len(caixas):
        return []
    # o detector vê "rostos" em roupa e parede: ficam só os de confiança próxima do melhor
    pesos = [float(v) for v in np.ravel(pesos)]
    return [tuple(int(v) for v in c) for c, v in zip(caixas, pesos) if v >= .72 * max(pesos)]


def recortar(img):
    from rembg import new_session, remove
    return remove(img.convert("RGB"), session=new_session("birefnet-portrait"), post_process_mask=True).convert("RGBA")


def cabeca(r):
    """Do topo do cabelo ao fim da barba, a partir da caixa do detector."""
    x, y, w, h = r
    return (x, round(y - .28 * h), x + w, round(y + 1.14 * h))


def area_do_texto(posicao, rostos):
    if isinstance(posicao, list):
        return tuple(posicao)
    if posicao == "topo":
        fim = min((cabeca(r)[1] for r in rostos), default=820) - 24
        return GRADE[0] + 20, fim
    return max((cabeca(r)[3] for r in rostos), default=980) + 40, GRADE[1] - 60


# ---------- texto (HTML transparente no Chrome) ----------
def pagina(p, area, camada="texto", rec=None):
    t = p["template"]
    faces = "".join(f"@font-face{{font-family:{f};font-weight:{w};src:url('{c.as_uri()}')}}"
                    for f, lst in FONTES.items() for w, c in lst)
    corpo, js = "", ""
    if camada == "cartao":
        y0, y1 = rec
        icones = ('<div class="ic">' + '<svg viewBox="0 0 24 24"><path d="M12 21C5 15 2 12 2 8a5 5 0 0 1 10-2 5 5 0 0 1 10 2c0 4-3 7-10 13z"/></svg>'
                  + f'<em>{html.escape(p.get("curtidas", ""))}</em><svg viewBox="0 0 24 24"><path d="M12 3C6 3 2 6.600 2 11c0 2.500 1.300 4.600 3.300 6L5 21l4-2.300c1 .2 2 .3 3 .3 6 0 10-3.600 10-8s-4-8-10-8z"/></svg>'
                  + '<svg viewBox="0 0 24 24"><path d="M5 2h14v20l-7-5-7 5z"/></svg></div>') if p.get("icones", True) else ""
        corpo = (f'<div style="position:absolute;left:150px;width:780px;top:{y0}px;height:{y1 - y0}px;border-radius:38px;overflow:hidden;'
                 f'box-shadow:0 18px 60px #0009"><img src="{Path(p["_cartao"]).as_uri()}" style="width:100%;height:100%;object-fit:cover;'
                 f'object-position:{p.get("foco_cartao", "50% 40%")};transform-origin:{p.get("foco_cartao", "50% 40%")};transform:scale({p.get("zoom_cartao", 1)})">{icones}</div>')
    else:
        blocos = marcar(p["texto"], t == "rabisco-na-parede")
        if t == "rabisco-na-parede":
            blocos = "".join(f'<div class="r{i}">{blocos}</div>' for i in (1, 2, 3))
        if t == "tarja-secreta" and p.get("emoji"):
            blocos = f'<div class="emo">{html.escape(p["emoji"])}</div>' + blocos
        if t == "plaquinhas-3d" and p.get("enfeites", True):
            blocos += "".join(
                f'<svg class="en" viewBox="0 0 100 100" style="left:{x}%;top:{y}%;width:{w}px;transform:rotate({g}deg)"><path d="{FORMAS[f]}" '
                f'fill="url(#ouro)" stroke="#b8741f" stroke-width="3" stroke-linejoin="round"/></svg>' for f, x, y, w, g in ENFEITES)
        giro = p.get("giro", {"pincel-torto": -13, "plaquinhas-3d": -4}.get(t, 0))
        cores = ";".join(f"--{n}:{c}" for n, c in zip(("clara", "clara2", "escura", "media", "ouro", "sombra", "tinta"),
                                                      PALETAS[p.get("paleta", "cafe")]))
        corpo = f'<div id="t" style="{cores};transform:rotate({giro}deg)">{blocos}</div>'
        if t == "pincel-torto" and p.get("rabisco"):
            rx, ry = p.get("rabisco_em", [760, area[1] - 230])
            corpo += f'<div style="position:absolute;left:{rx}px;top:{ry}px;filter:drop-shadow(3px 5px 4px #0009)">{RABISCOS[p["rabisco"]]}</div>'
        if t == "prova-na-mao" and p.get("papel"):
            folhas = "".join(f'<div style="transform:rotate({a}deg)"><b class="pp">{html.escape(p["papel"])}</b>'
                             + '<u></u>' * 7 + '</div>' for a in (-26, -13, 0))
            px, py = p.get("papel_em", [200, 1150])
            corpo += f'<div class="leque" style="left:{px}px;top:{py}px">{folhas}</div>'
        if p.get("dado") and t == "noticia-comentada":
            d = p["dado"]
            dx, dy = p.get("dado_em", [110, 1170])
            corpo += (f'<div class="dado" style="left:{dx}px;top:{dy}px"><header>{html.escape(d.get("topo", ""))}</header>'
                      + "".join(f'<strong>{html.escape(n)}</strong><small>{html.escape(r)}</small>' for n, r in d["numeros"]) + '</div>')
        margem = 130 if t == "plaquinhas-3d" else MARGEM      # folga para os enfeites
        js = """
        const T=document.getElementById('t'),A=%s,bloco=%s,max=%d,LW=%d;
        const cabe=()=>{const r=T.getBoundingClientRect();return r.width<=LW&&r.height<=A[1]-A[0]};
        document.fonts.ready.then(()=>{
          if(bloco){ // cada linha enche a largura; linha curta não passa de 1,7x a menor
            T.style.fontSize='100px';const s=[...T.querySelectorAll('.l')],w=s.map(l=>l.firstChild.getBoundingClientRect().width);
            const k=w.map(v=>1/v),m=Math.min(...k);s.forEach((l,i)=>l.style.fontSize=Math.min(k[i]/m,1.7)+'em');}
          let a=10,b=max;while(b-a>.5){const m=(a+b)/2;T.style.fontSize=m+'px';cabe()?a=m:b=m}
          T.style.fontSize=a+'px';const r=T.getBoundingClientRect(),al=%s;
          const x=%s+(LW-r.width)/2-r.left, y=(al=='topo'?A[0]:al=='base'?A[1]-r.height:(A[0]+A[1]-r.height)/2)-r.top;
          T.style.left=T.offsetLeft+x+'px';T.style.top=T.offsetTop+y+'px';});
        """ % (json.dumps(area), str(t == "bloco-creme").lower(), p.get("letra_max", TEMPLATES[t]["fs"]),
               p.get("largura", W - 2 * margem), json.dumps(p.get("alinhar", "topo" if p.get("_peito") else "meio")),
               p.get("x", margem))
    filtros = "".join(f'<filter id="f{i}" x="-5%" y="-20%" width="110%" height="140%"><feTurbulence type="fractalNoise" baseFrequency="{b}" numOctaves="3" seed="{i * 7}"/>'
                      f'<feDisplacementMap in="SourceGraphic" scale="{s}" xChannelSelector="R" yChannelSelector="G"/></filter>'
                      for i, b, s in ((1, .035, 14), (2, .06, 17), (3, .09, 13)))
    classe = "redondo" if p.get("variante") == "redondo" else ""
    return f"""<!doctype html><meta charset="utf-8"><style>{faces}
    *{{margin:0;box-sizing:border-box}} html,body{{background:transparent}} s,u{{text-decoration:none}}
    body{{width:{W}px;height:{H}px;position:relative;overflow:hidden}}
    #t{{position:absolute;left:0;top:0;width:max-content;text-align:center;white-space:nowrap}}
    .ic{{position:absolute;right:20px;bottom:26px;width:62px;text-align:center}} .ic svg{{width:58px;fill:#fff;margin-top:20px;filter:drop-shadow(0 2px 4px #0008)}}
    .ic em{{font:600 20px Int;color:#fff;display:block}}
    .leque{{position:absolute;width:300px;height:420px}} .leque div{{position:absolute;inset:0;background:#fdfcf7;border-radius:10px;transform-origin:50% 130%;box-shadow:0 8px 26px #0007;padding:30px 24px}}
    .leque .pp{{display:block;font:900 44px Mont;color:#c2201a;background:none;padding:0 0 22px;text-align:center;letter-spacing:-.03em}} .leque u{{display:block;height:10px;background:#c9ccd2;border-radius:5px;margin-bottom:24px}}
    .dado{{position:absolute;width:400px;background:#fff;border-radius:18px;overflow:hidden;text-align:center;color:#14161a;box-shadow:0 12px 40px #0007;padding-bottom:24px}}
    .dado header{{background:#ffc91f;font:700 30px Int;padding:16px}} .dado strong{{display:block;font:900 92px Int;letter-spacing:-.05em;margin-top:18px;line-height:1}} .dado small{{font:600 26px Int;color:#666}}
    {CSS[t]}</style><body class="{classe}"><svg width="0" height="0" style="position:absolute">{filtros}<linearGradient id="ouro" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#fff0bd"/><stop offset=".5" stop-color="#f3b64e"/><stop offset="1" stop-color="#c47f22"/></linearGradient></svg>{corpo}<script>{js}</script>"""


def navegador():
    for c in (os.environ.get("CAPAS_CHROME"), r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", shutil.which("chrome"), shutil.which("chromium")):
        if c and Path(c).is_file():
            return c
    raise SystemExit("Chrome ou Edge não encontrado; informe o caminho em CAPAS_CHROME.")


def fotografar(conteudo):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        (tmp / "p.html").write_text(conteudo, encoding="utf-8")
        subprocess.run([navegador(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        "--force-device-scale-factor=1", f"--user-data-dir={tmp / 'perfil'}", "--default-background-color=00000000",
                        "--virtual-time-budget=4000", f"--window-size={W + 100},{H + 300}", f"--screenshot={tmp / 'p.png'}",
                        (tmp / "p.html").as_uri()], check=True, capture_output=True, timeout=120)
        with Image.open(tmp / "p.png") as im:
            return im.convert("RGBA").crop((0, 0, W, H))


def conferir(camada, rostos, p):
    avisos = []
    alfa = camada.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    for r in rostos:
        if alfa.crop(cabeca(r)).getbbox():
            avisos.append("TEXTO SOBRE O ROSTO: mude 'area', 'posicao', 'foco' ou 'descer'")
    cx = alfa.getbbox()
    if not cx:
        avisos.append("o texto não apareceu")
    elif cx[1] < GRADE[0] or cx[3] > GRADE[1]:
        avisos.append(f"texto sai da grade 3:4 do perfil (y {cx[1]}–{cx[3]}; área {GRADE[0]}–{GRADE[1]})")
    lim = TEMPLATES[p["template"]]["palavras"]
    if palavras(p["texto"]) > lim:
        avisos.append(f"{palavras(p['texto'])} palavras; este estilo pede até {lim}")
    return avisos


def gerar(p, base):
    base = Path(base)
    erros = validar(p, base)
    if erros:
        raise SystemExit("\n".join(erros))
    t = TEMPLATES[p["template"]]
    fundo = enquadrar(Image.open(base / p["fundo"]), p.get("foco", (.5, .5)), p.get("zoom", 1), p.get("descer", 0))
    rostos = [tuple(r) for r in p["rostos"]] if "rostos" in p else achar_rostos(fundo)
    if not rostos:
        print("  aviso: nenhum rosto detectado; confira no olho ou informe 'rostos': [[x,y,l,a]]")
    quadro = colorir(fundo, p.get("grade", t["grade"])).convert("RGBA")
    if p["template"] == "olhando-o-card":
        p = {**p, "_cartao": (base / p["cartao"]).resolve()}
        fim = min((cabeca(r)[1] for r in rostos), default=900) + 70   # o cabelo passa na frente do card
        quadro.alpha_composite(fotografar(pagina(p, None, "cartao", p.get("cartao_y", [GRADE[0] + 20, fim]))))
        pessoa = recortar(fundo)
        cor = colorir(fundo, p.get("grade", t["grade"])).convert("RGBA")
        cor.putalpha(pessoa.getchannel("A")); quadro.alpha_composite(cor)
    if p["template"] == "noticia-comentada":
        com = Image.open(base / p["comentarista"])
        if p.get("comentarista_corte"):      # [x0, y0, x1, y1] de 0 a 1, para isolar uma pessoa
            c = p["comentarista_corte"]; com = com.crop([round(v * com.size[i % 2]) for i, v in enumerate(c)])
        com = recortar(com); com = com.crop(com.getbbox())
        larg = p.get("comentarista_largura", 560); com = com.resize((larg, round(com.height * larg / com.width)), Image.LANCZOS)
        cx, cy = W - larg + p.get("comentarista_dx", 40), max(1180, H - com.height)
        quadro.alpha_composite(com.crop((0, 0, min(larg, W - cx), H - cy)), (cx, cy))
    if p.get("objeto"):
        o = p.get("objeto_em", [40, 1000, 420]); obj = Image.open(base / p["objeto"]).convert("RGBA")
        obj = obj.resize((o[2], round(obj.height * o[2] / obj.width)), Image.LANCZOS); quadro.alpha_composite(obj, (o[0], o[1]))
    posicao = p.get("area") or p.get("posicao", t["posicao"])
    area = area_do_texto(posicao, rostos)
    if area[1] - area[0] < 90:
        raise SystemExit(f"pouco espaço para o texto (y {area[0]}–{area[1]}); use 'descer', 'zoom', 'foco' ou 'posicao'")
    texto = fotografar(pagina({**p, "_peito": posicao == "peito"}, list(area)))
    quadro.alpha_composite(texto)
    saida = base / p["saida"]; saida.parent.mkdir(parents=True, exist_ok=True)
    quadro.convert("RGB").save(saida.with_suffix(".png")); texto.save(saida.with_name(saida.stem + "-texto.png"))
    print(saida.with_suffix(".png"))
    avisos = conferir(texto, rostos, p)
    for a in avisos:
        print("  aviso:", a)
    return avisos


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="acao", required=True)
    sub.add_parser("listar")
    g = sub.add_parser("gerar"); g.add_argument("--props", required=True, help="JSON com uma capa ou uma lista de capas")
    a = ap.parse_args()
    if a.acao == "listar":
        for k, v in TEMPLATES.items():
            print(f"{v['nome']:<20} {k}")
        return
    arq = Path(a.props).resolve(); dados = json.loads(arq.read_text(encoding="utf-8"))
    falhas = 0
    for p in dados if isinstance(dados, list) else [dados]:
        try:
            gerar(p, arq.parent)
        except SystemExit as e:
            falhas += 1
            print(f"ERRO em {p.get('saida', '?')}: {e}")
    if falhas:
        raise SystemExit(f"{falhas} capa(s) não geradas")


if __name__ == "__main__":
    main()
