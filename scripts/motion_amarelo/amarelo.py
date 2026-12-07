"""Template MOTION AMARELO: corte vertical 9:16 que alterna o professor em tela cheia com cenas de
tipografia cinética (fundo amarelo ou preto), no estilo "anúncio em motion".

Linguagem visual (referência: gravação de tela de 07/12/2026, só a linguagem, nenhuma marca):
- cenas de texto em amarelo #FFD60A (texto preto) ou preto (texto branco), com cortina ou corte seco;
- linha de apoio em serifa itálica (Playfair Display), palavras gigantes em Montserrat 900 com sombra longa;
- palavra de ênfase dentro de uma caixa (preta no amarelo, amarela no preto), escrita como [PALAVRA];
- as linhas entram de baixo com desfoque de movimento e o bloco se recentra a cada linha nova;
- palavra gigante vazada passando no fundo, brilhos e vinheta;
- botão em pílula com cursor que clica e nota pequena em itálico (opcionais);
- nas cenas de câmera o texto fica no peito, abaixo do queixo, nunca sobre o rosto;
- legenda em pílula preta embaixo, palavra falada em amarelo.

Todos os tempos do props são em segundos do corte (0 = entrada na fonte).
"""
import json, re

LARGURA, ALTURA = 1080, 1920
AMARELO, PRETO, TINTA = "#FFD60A", "#0c0c0c", "#111111"
TIPOS = ("camera", "amarelo", "preto")
LEGENDA_TOP = 1560
CAMERA_TEXTO_TOP = 1060   # primeira linha nas cenas de câmera (abaixo do queixo)
# Modo faixa (camera.layout = "faixa"): para fonte horizontal ou de baixa resolução, a aula aparece
# inteira numa faixa de 1080 px de largura no alto, sem ampliar, e o texto fica abaixo dela.
FAIXA_TOP = 300


def _faixa(props):
    """(top, altura) da faixa da aula, ou None no modo tela cheia."""
    cam = props.get("camera", {})
    if cam.get("layout") != "faixa":
        return None
    return FAIXA_TOP, round(LARGURA / float(cam.get("aspecto", 16 / 9)), 1)


def _texto_camera_top(props):
    f = _faixa(props)
    return _r(f[0] + f[1] + 44) if f else CAMERA_TEXTO_TOP
TEXTO_CENTRO = 880        # centro do bloco nas cenas de texto
LARGURA_UTIL = 960


def _r(t):
    return round(float(t), 3)


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _partes(texto):
    """'COM A [FCC]' -> [('COM', False), ('A', False), ('FCC', True)] (palavras; caixa=True dentro de []).
    Pontuação colada depois da caixa ('[BATEU]?') entra na própria caixa."""
    out = []
    for m in re.finditer(r"\[([^\]]+)\]([^\s\[]*)|(\S+)", texto):
        if m.group(1):
            out.append((m.group(1) + m.group(2), True))
        else:
            out.append((m.group(3), False))
    return out


def _tamanho(texto, maximo):
    n = len(texto.replace("[", "").replace("]", "")) + 0.4 * texto.count("[")  # a caixa tem respiro dos lados
    return int(max(64, min(maximo, LARGURA_UTIL / (max(n, 1) * 0.78))))


def _palavras_legenda(txt):
    out = []
    for p in txt.split("|"):
        w, t = p.rsplit("@", 1)
        out.append((w, float(t)))
    return out


# ---------------------------------------------------------------- validação
def validar(props):
    erros = []
    for campo in ("duracao", "cenas", "legenda"):
        if campo not in props:
            erros.append(f"falta o campo '{campo}'")
    if erros:
        return erros
    dur = float(props["duracao"])
    cenas = props["cenas"]
    if not cenas:
        return ["cenas está vazio"]
    if abs(float(cenas[0]["inicio"])) > 0.001:
        erros.append("a primeira cena precisa começar em 0")
    if abs(float(cenas[-1]["fim"]) - dur) > 0.05:
        erros.append(f"a última cena precisa terminar em duracao ({dur})")
    for i, c in enumerate(cenas):
        a, b = float(c["inicio"]), float(c["fim"])
        if c.get("tipo") not in TIPOS:
            erros.append(f"cenas[{i}].tipo precisa ser um de {TIPOS}")
        if b <= a:
            erros.append(f"cenas[{i}] termina antes de começar")
        if i and abs(float(cenas[i - 1]["fim"]) - a) > 0.001:
            erros.append(f"cenas[{i}] precisa começar onde a anterior termina ({cenas[i - 1]['fim']})")
        itens = list(c.get("linhas", []))
        for k in ("italico", "botao", "nota"):
            if c.get(k):
                itens.append(c[k])
        for it in itens:
            if not (a - 0.001 <= float(it["em"]) < b):
                erros.append(f"cenas[{i}]: '{it.get('texto')}' em {it['em']} fica fora da cena [{a}, {b})")
        if c.get("tipo") == "camera" and len(c.get("linhas", [])) > 3:
            erros.append(f"cenas[{i}]: cena de câmera aceita no máximo 3 linhas (o resto cobriria a legenda)")
    for i, g in enumerate(props["legenda"].get("grupos", [])):
        a, b, txt = g
        if not (0 <= a < b <= dur + 0.01):
            erros.append(f"legenda.grupos[{i}] fora do corte")
        for w, t in _palavras_legenda(txt):
            if not (a - 0.05 <= t <= b):
                erros.append(f"legenda.grupos[{i}]: palavra '{w}' fora do grupo")
    return erros


# ---------------------------------------------------------------- cena
def cena(props, n, c):
    a, b = float(c["inicio"]), float(c["fim"])
    L = lambda t: _r(float(t) - a)
    tipo = c["tipo"]
    cam = tipo == "camera"
    cor_txt = TINTA if tipo == "amarelo" else "#ffffff"
    caixa_bg, caixa_txt = (TINTA, AMARELO) if tipo == "amarelo" else (AMARELO, TINTA)
    sombra = ("0 10px 0 rgba(0,0,0,.10), 0 22px 34px rgba(0,0,0,.28)" if tipo == "amarelo"
              else "0 10px 0 rgba(0,0,0,.35), 0 24px 40px rgba(0,0,0,.6)")
    maximo = 120 if cam else 190
    html, css, js = [], [], []

    # ---- fundo
    if tipo == "amarelo":
        html.append('<div id="fundo" class="cheio"></div>')
        css.append(f"#fundo {{ background: radial-gradient(circle at 18% 12%, rgba(255,250,200,.85) 0, rgba(255,250,200,0) 26%),"
                   f" radial-gradient(circle at 88% 34%, rgba(255,240,150,.7) 0, rgba(255,240,150,0) 22%),"
                   f" radial-gradient(ellipse 85% 70% at 50% 45%, {AMARELO} 55%, #e9b800 100%); }}")
    elif tipo == "preto":
        html.append('<div id="fundo" class="cheio"></div>')
        css.append(f"#fundo {{ background: radial-gradient(circle at 15% 10%, rgba(255,214,10,.16) 0, rgba(255,214,10,0) 30%),"
                   f" radial-gradient(circle at 90% 60%, rgba(255,214,10,.07) 0, rgba(255,214,10,0) 30%),"
                   f" radial-gradient(ellipse 80% 70% at 50% 45%, #1a1a1a 0%, {PRETO} 70%, #000 100%); }}")
    elif _faixa(props):
        html.append('<div id="fundo" class="cheio"></div>')
        css.append("#fundo { background: transparent; }")
    else:
        html.append('<div id="fundo" class="cheio"></div>')
        css.append("#fundo { background: linear-gradient(180deg, rgba(0,0,0,0) 50%, rgba(0,0,0,.55) 58%,"
                   " rgba(0,0,0,.78) 72%, rgba(0,0,0,.88) 100%); }")
    if c.get("fundo_palavra") and not cam:
        w = _esc(c["fundo_palavra"].upper())
        cor = "rgba(0,0,0,.13)" if tipo == "amarelo" else "rgba(255,214,10,.16)"
        html.append(f'<div id="vazada" data-layout-ignore>{w} · {w} · {w} · {w}</div>')
        css.append(f'#vazada {{ position:absolute; left:0; top:-60px; white-space:nowrap; font-family:Montserrat; font-weight:900;'
                   f' font-size:250px; color:transparent; -webkit-text-stroke:3px {cor}; letter-spacing:.02em; }}')
        js.append(f'tl.fromTo("#vazada",{{x:0}},{{x:-420,duration:{_r(b - a)},ease:"none"}},0);')

    # ---- bloco de texto
    itens = []  # (id, altura, em, tipo)
    if c.get("italico"):
        it = c["italico"]
        fs = 50 if cam else 64
        palavras = it["texto"].split()
        spans = "".join(f'<span class="iw" id="s{n}i{k}">{_esc(p)}</span> ' for k, p in enumerate(palavras))
        html.append(f'<div class="ln it" id="s{n}it" style="font-size:{fs}px">{spans}</div>')
        itens.append((f"s{n}it", fs * 1.25, float(it["em"]), "it", len(palavras)))
    for j, ln in enumerate(c.get("linhas", [])):
        fs = int(ln.get("tamanho") or _tamanho(ln["texto"], maximo))
        partes = []
        for k, (p, caixa) in enumerate(_partes(ln["texto"])):
            if caixa:
                partes.append(f'<span class="cx" id="s{n}l{j}w{k}"><span class="cxbg" id="s{n}l{j}b{k}"></span><span class="cxt">{_esc(p)}</span></span>')
            else:
                partes.append(f'<span class="w" id="s{n}l{j}w{k}">{_esc(p)}</span>')
        html.append(f'<div class="ln gg" id="s{n}l{j}" style="font-size:{fs}px">{" ".join(partes)}</div>')
        itens.append((f"s{n}l{j}", fs * 1.02 + 6, float(ln["em"]), "ln", len(_partes(ln["texto"]))))
    total = sum(h for _, h, *_ in itens)
    topo = _texto_camera_top(props) if cam else TEXTO_CENTRO - total / 2
    y = topo
    for iid, h, *_ in itens:
        css.append(f"#{iid} {{ top:{_r(y)}px; }}")
        y += h
    # recentra o bloco a cada linha nova (só nas cenas de texto)
    if itens and not cam:
        acum = 0
        for k, (iid, h, em, *_r2) in enumerate(itens):
            acum += h
            dy = _r((total - acum) / 2)
            if k == 0:
                js.append(f'tl.set("#bloco",{{y:{dy}}},0);')
            else:
                js.append(f'tl.to("#bloco",{{y:{dy},duration:0.35,ease:"expo.out"}},{L(em)});')
    for iid, h, em, kind, nw in itens:
        if kind == "it":
            for k in range(nw):
                js.append(f'tl.fromTo("#{iid[:-2]}i{k}",{{opacity:0,y:18,filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.3,ease:"power3.out"}},{_r(L(em) + k * 0.12)});')
        else:
            j = int(iid.split("l")[-1])
            for k, (p, caixa) in enumerate(_partes(c["linhas"][j]["texto"])):
                t = _r(L(em) + k * 0.09)
                js.append(f'tl.fromTo("#{iid}w{k}",{{opacity:0,y:90,scaleY:1.25,filter:"blur(14px)"}},{{opacity:1,y:0,scaleY:1,filter:"blur(0px)",duration:0.42,ease:"expo.out"}},{t});')
                if caixa:
                    js.append(f'tl.fromTo("#{iid}b{k}",{{scaleX:0}},{{scaleX:1,duration:0.32,ease:"expo.out"}},{_r(t + 0.08)});')
                    js.append(f'tl.fromTo("#{iid}w{k}",{{scale:1.12}},{{scale:1,duration:0.4,ease:"back.out(2)",immediateRender:false}},{_r(t + 0.2)});')

    # ---- nota e botão
    extras = []
    if c.get("nota"):
        nt = c["nota"]
        extras.append(f'<div class="nota" id="s{n}nota">{_esc(nt["texto"])}</div>')
        css.append(f"#s{n}nota {{ top:{_r(y + 24)}px; color:{'#2a2200' if tipo == 'amarelo' else '#f1f1f1'}; }}")
        js.append(f'tl.fromTo("#s{n}nota",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.35,ease:"power2.out"}},{L(nt["em"])});')
    if c.get("botao"):
        bt = c["botao"]
        by = _r(y + (110 if c.get("nota") else 30))
        extras.append(f'<div class="btn" id="s{n}btn"><span>{_esc(bt["texto"])}</span></div>')
        extras.append(f'<svg class="cur" id="s{n}cur" width="64" height="64" viewBox="0 0 24 24"><path d="M4 2 L4 19 L8.5 14.8 L11.6 21.5 L14.2 20.3 L11.1 13.7 L17 13.5 Z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>')
        css.append(f"#s{n}btn {{ top:{by}px; }} #s{n}cur {{ top:{_r(by + 56)}px; left:760px; }}")
        e = L(bt["em"])
        js += [f'tl.fromTo("#s{n}btn",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(1.8)"}},{e});',
               f'tl.fromTo("#s{n}cur",{{opacity:0,x:140,y:160}},{{opacity:1,x:0,y:0,duration:0.5,ease:"power3.out"}},{_r(e + 0.3)});',
               f'tl.to("#s{n}btn",{{scale:0.93,duration:0.08,yoyo:true,repeat:1}},{_r(e + 0.85)});',
               f'tl.to("#s{n}cur",{{scale:0.85,duration:0.08,yoyo:true,repeat:1}},{_r(e + 0.85)});']

    # ---- entrada da cena
    if not cam and c.get("entrada", "cortina") == "cortina":
        js.insert(0, 'tl.fromTo("#palco",{clipPath:"inset(100% 0% 0% 0%)"},{clipPath:"inset(0% 0% 0% 0%)",duration:0.32,ease:"power3.inOut"},0);')

    return f"""<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    #palco {{ position:absolute; inset:0; overflow:hidden; }}
    #root .cheio {{ position:absolute; inset:0; }}
    {" ".join(css)}
    #bloco {{ position:absolute; inset:0; }}
    #root .ln {{ position:absolute; left:40px; right:40px; text-align:center; line-height:1; white-space:nowrap; }}
    #root .it {{ font-family:"Playfair Display"; font-style:italic; font-weight:400; color:{cor_txt}; }}
    #root .gg {{ font-family:Montserrat; font-weight:900; letter-spacing:-0.02em; color:{cor_txt}; text-shadow:{sombra}; }}
    #root .w, #root .iw {{ display:inline-block; transform-origin:50% 100%; }}
    #root .cx {{ display:inline-block; position:relative; padding:0 .12em; color:{caixa_txt}; text-shadow:none; transform-origin:50% 50%; }}
    #root .cxbg {{ position:absolute; left:0; right:0; top:.04em; bottom:-.02em; background:{caixa_bg}; border-radius:.06em;
      transform-origin:0 50%; box-shadow:0 14px 30px rgba(0,0,0,.35); }}
    #root .cxt {{ position:relative; }}
    #root .nota {{ position:absolute; left:90px; right:90px; text-align:center; font-family:"Playfair Display"; font-style:italic;
      font-size:48px; line-height:1.22; opacity:0; }}
    #root .btn {{ position:absolute; left:110px; right:110px; height:104px; border-radius:60px; background:{TINTA};
      display:flex; align-items:center; justify-content:center; font-family:Montserrat; font-weight:800; font-size:50px; color:{AMARELO};
      box-shadow:0 18px 40px rgba(0,0,0,.35); opacity:0; }}
    #root .cur {{ position:absolute; opacity:0; transform-origin:20% 10%; }}
  </style>
  <div id="root" data-composition-id="cena{n}" data-width="{LARGURA}" data-height="{ALTURA}" data-layout-allow-overlap>
    <div id="palco">
      {chr(10).join("      " + h for h in html[:1]).strip()}
      {chr(10).join("      " + h for h in html[1:2] if 'vazada' in h).strip()}
      <div id="bloco">
        {chr(10).join("        " + h for h in html if 'class="ln' in h).strip()}
      </div>
      {chr(10).join("      " + h for h in extras).strip()}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join(js)}
    window.__timelines["cena{n}"] = tl;
  </script>
</template>
"""


# ---------------------------------------------------------------- legenda
def cena_legenda(props):
    dur = float(props["duracao"])
    chave = set(props["legenda"].get("palavras_chave", []))
    html, js = [], []
    for gi, (a, b, txt) in enumerate(props["legenda"]["grupos"]):
        ws = _palavras_legenda(txt)
        spans = " ".join(f'<span class="w" id="g{gi}w{wi}">{_esc(w)}</span>' for wi, (w, _) in enumerate(ws))
        html.append(f'<div class="grp" id="g{gi}"><div class="pill">{spans}</div></div>')
        js.append(f'tl.fromTo("#g{gi}",{{opacity:0,scale:0.85}},{{opacity:1,scale:1,duration:0.14,ease:"back.out(2)"}},{_r(a)});')
        for wi, (w, t) in enumerate(ws):
            prox = ws[wi + 1][1] if wi + 1 < len(ws) else b
            js.append(f'tl.to("#g{gi}w{wi}",{{color:"{AMARELO}",duration:0.06}},{_r(t)});')
            if w not in chave:
                js.append(f'tl.to("#g{gi}w{wi}",{{color:"#ffffff",duration:0.1}},{_r(max(t + 0.12, prox))});')
        js.append(f'tl.set("#g{gi}",{{opacity:0}},{_r(min(b, dur))});')
    return f"""<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    #root .grp {{ position:absolute; left:0; right:0; top:{LEGENDA_TOP}px; display:flex; justify-content:center; opacity:0; }}
    #root .pill {{ background:{TINTA}; border-radius:16px; padding:12px 26px; font-family:Montserrat; font-weight:800; font-size:44px;
      color:#fff; box-shadow:0 10px 28px rgba(0,0,0,.45); white-space:nowrap; }}
    #root .w {{ display:inline-block; }}
  </style>
  <div id="root" data-composition-id="legendas" data-width="{LARGURA}" data-height="{ALTURA}">
    {chr(10).join("    " + h for h in html).strip()}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join(js)}
    window.__timelines["legendas"] = tl;
  </script>
</template>
"""


# ---------------------------------------------------------------- raiz
def raiz(props):
    dur = _r(props["duracao"])
    cam = props.get("camera", {})
    foco = cam.get("foco_zoom", "50% 34%")
    js = []
    # cortes de câmera: alterna enquadramento aberto/fechado a cada volta para a câmera (jump cut)
    fech = False
    for c in props["cenas"]:
        if c["tipo"] == "camera":
            esc = cam.get("escala_fechada", 1.14) if fech else 1.0
            js.append(f'tl.set("#camzoom",{{scale:{esc}}},{_r(c["inicio"])});')
            js.append(f'tl.fromTo("#camzoom",{{scale:{esc}}},{{scale:{_r(esc + 0.04)},duration:{_r(float(c["fim"]) - float(c["inicio"]))},ease:"none"}},{_r(c["inicio"])});')
            fech = not fech
    for z in cam.get("zoom", []):
        t, escala, d = z[:3]
        js.append(f'tl.fromTo("#campunch",{{scale:1}},{{scale:{_r(1 + float(escala))},duration:{d},yoyo:true,repeat:1,ease:"power3.out",immediateRender:false}},{_r(t)});')
    f = _faixa(props)
    if f:
        faixa_css = (f"#camwrap {{ top:{f[0]}px; height:{f[1]}px; bottom:auto; border-top:6px solid {AMARELO};"
                     f" border-bottom:6px solid {AMARELO}; box-shadow:0 30px 80px rgba(0,0,0,.7); }}")
        fundocam_html = '<div id="fundocam" data-layout-ignore style="z-index:0"></div>'
    else:
        faixa_css, fundocam_html = "", ""
    hosts = []
    for n, c in enumerate(props["cenas"]):
        a, b = float(c["inicio"]), float(c["fim"])
        hosts.append(f'<div id="h{n}" data-composition-id="cena{n}" data-composition-src="compositions/cena{n}.html" data-start="{_r(a)}" '
                     f'data-duration="{_r(b - a)}" data-track-index="{2 + n % 2}" data-track-kind="graphics" data-width="{LARGURA}" '
                     f'data-height="{ALTURA}" style="z-index:3"></div>')
    hosts.append(f'<div id="legendas" data-composition-id="legendas" data-composition-src="compositions/legendas.html" data-start="0" '
                 f'data-duration="{dur}" data-track-index="5" data-track-kind="captions" data-width="{LARGURA}" data-height="{ALTURA}" style="z-index:5"></div>')
    return f"""<!doctype html>
<html lang="pt-BR" data-composition-variables='[
  {{"id":"color-accent","type":"color","label":"Amarelo","default":"{AMARELO}"}}
]'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={LARGURA}, height={ALTURA}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:{LARGURA}px; height:{ALTURA}px; overflow:hidden; background:#000; }}
      #root {{ position:relative; width:{LARGURA}px; height:{ALTURA}px; overflow:hidden; }}
      #camwrap {{ position:absolute; inset:0; overflow:hidden; }}
      #fundocam {{ position:absolute; inset:0; background: radial-gradient(circle at 15% 8%, rgba(255,214,10,.16) 0, rgba(255,214,10,0) 30%),
        radial-gradient(circle at 88% 75%, rgba(255,214,10,.08) 0, rgba(255,214,10,0) 28%), radial-gradient(ellipse 80% 70% at 50% 45%, #1a1a1a 0%, {PRETO} 70%, #000 100%); }}
      {faixa_css}
      #camzoom, #campunch {{ position:absolute; inset:0; transform-origin:{foco}; }}
      #aula {{ position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; object-position:50% 50%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{LARGURA}" data-height="{ALTURA}">
      {fundocam_html}
      <div id="camwrap" style="z-index:1">
        <div id="camzoom"><div id="campunch">
          <video id="aula" class="clip" src="assets/aula.mp4" data-start="0" data-duration="{dur}" data-track-index="0" muted playsinline></video>
        </div></div>
      </div>
      <audio id="voz" class="clip" src="assets/voz.m4a" data-start="0" data-duration="{dur}" data-track-index="1" data-volume="1"></audio>
      {chr(10).join("      " + h for h in hosts).strip()}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + j for j in js).strip()}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


def gerar(props):
    """Devolve {caminho relativo: conteúdo} do projeto HyperFrames."""
    erros = validar(props)
    if erros:
        raise ValueError("props inválido:\n- " + "\n- ".join(erros))
    arq = {"index.html": raiz(props), "compositions/legendas.html": cena_legenda(props)}
    for n, c in enumerate(props["cenas"]):
        arq[f"compositions/cena{n}.html"] = cena(props, n, c)
    return arq
