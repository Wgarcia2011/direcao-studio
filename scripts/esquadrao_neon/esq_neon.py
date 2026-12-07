"""Template Esquadrão Neon (variante do Gogo-Elaine nas cores do Esquadrão de Elite): gera o projeto HyperFrames (HTML) a partir de um props.json.

Visual: fundo azul-marinho com órbitas azuis, destaque verde-água da marca, aula num card com borda neon que entra inclinado,
título-gancho com glitch RGB, palavras grandes no topo (uma delas com eco que pulsa no ritmo),
legenda karaokê palavra a palavra, quadros de comparação com profundidade de campo
(um nítido, outro desfocado) e recapitulação no fim. Tudo em 1080×1920, na faixa que o
Reels deixa livre (269 a 1248 px de altura).

Todos os tempos do props são em segundos do corte (0 = entrada no vídeo de origem).
"""
import json

LARGURA, ALTURA = 1080, 1920

CORES = dict(ground="#030722", ink="#f2f7ff", lilac="#8fe9d6", mag="#00d4b8", violet="#2346e0",
             vermelho="#ff3b5c", verde="#2fe39a")
GLOW = "0 0 18px rgba(0,212,184,.55), 0 0 42px rgba(35,70,224,.45)"
RGB0 = "-3px 0 rgba(0,212,184,.85), 3px 0 rgba(120,150,255,.75)"
RGB_ZERO = "0px 0 rgba(0,212,184,0), 0px 0 rgba(120,150,255,0)"

# Card da aula (faixa recortada do vídeo) e posição dele quando sobe para a comparação.
CARD = dict(left=82, top=485, w=916, h=651)
CARD_TOPO = dict(escala=0.656, y=-325)
# Tela cheia: o vídeo ocupa 1080×1920; a legenda desce para baixo do rosto.
LEGENDA_TELA_CHEIA_Y = 390
# Tela cheia: título, palavras do topo e recapitulação descem para o peito (abaixo do queixo),
# e os quadros de comparação ficam entre o queixo e a legenda: nada cobre o rosto.
DESCE_TELA_CHEIA = 800
COMPARA_TELA_CHEIA = (1050, 1268)


def _dy(props):
    return DESCE_TELA_CHEIA if props.get("tela_cheia") else 0


def _r(t):
    return round(float(t), 3)


def _palavras(texto):
    """"Representa@0.17|o@0.77" -> [("Representa", 0.17), ("o", 0.77)]"""
    out = []
    for parte in texto.split("|"):
        palavra, t = parte.rsplit("@", 1)
        out.append((palavra, float(t)))
    return out


def _fonte_legenda(texto):
    return max(44, min(64, int(880 / (max(len(texto), 1) * 0.70))))


def _esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def validar(props):
    erros = []
    for campo in ("duracao", "titulo", "legenda"):
        if campo not in props:
            erros.append(f"falta o campo '{campo}'")
    dur = float(props.get("duracao", 0))
    for i, g in enumerate(props.get("legenda", {}).get("grupos", [])):
        if len(g) != 3:
            erros.append(f"legenda.grupos[{i}] precisa ser [inicio, fim, 'palavra@t|...']")
            continue
        a, b, txt = g
        if not (0 <= a < b <= dur + 0.01):
            erros.append(f"legenda.grupos[{i}] fora da duração ({a}–{b})")
        for p, t in _palavras(txt):
            if not (a - 0.01 <= t <= b):
                erros.append(f"legenda.grupos[{i}]: '{p}' em {t}s fica fora do grupo ({a}–{b})")
    ab = props.get("abertura_site")
    if ab:
        for campo in ("url", "nome", "manchete", "fim"):
            if campo not in ab:
                erros.append(f"abertura_site precisa do campo '{campo}'")
        if float(ab.get("fim", 0)) < 2.6:
            erros.append("abertura_site.fim precisa ser de pelo menos 2.6 s (digitar, carregar e entrar na matéria)")
    comp = props.get("comparacao")
    if comp and len(comp.get("linhas", [])) != 2:
        erros.append("comparacao.linhas precisa ter exatamente 2 linhas")
    return erros


# ---------------------------------------------------------------- legenda
def cena_legenda(props):
    dur = float(props["duracao"])
    chave = set(props["legenda"].get("palavras_chave", []))
    html, js = [], []
    for gi, (a, b, txt) in enumerate(props["legenda"]["grupos"]):
        palavras = _palavras(txt)
        texto = " ".join(p for p, _ in palavras)
        spans = " ".join(
            f'<span class="w{" k" if p in chave else ""}" id="c{gi}w{wi}">{_esc(p)}</span>'
            for wi, (p, _) in enumerate(palavras))
        html.append(f'<div class="grp" id="c{gi}" style="font-size:{_fonte_legenda(texto)}px"><div class="ln">{spans}</div></div>')
        js.append(f'tl.fromTo("#c{gi}",{{opacity:0,filter:"blur(8px)",y:14}},{{opacity:1,filter:"blur(0px)",y:0,duration:0.16,ease:"power3.out"}},{_r(a)});')
        for wi, (p, t) in enumerate(palavras):
            prox = palavras[wi + 1][1] if wi + 1 < len(palavras) else b - 0.12
            cor = CORES["mag"] if p in chave else "#ffe15a"
            js.append(f'tl.fromTo("#c{gi}w{wi}",{{color:"{CORES["ink"]}",scale:1}},{{color:"{cor}",scale:1.1,duration:0.08,ease:"power2.out"}},{_r(t)});')
            if p not in chave:
                js.append(f'tl.to("#c{gi}w{wi}",{{color:"{CORES["ink"]}",scale:1,duration:0.12}},{_r(max(t + 0.1, prox))});')
        js.append(f'tl.to("#c{gi}",{{opacity:0,duration:0.12,ease:"power2.in"}},{_r(min(b, dur) - 0.12)});')
        js.append(f'tl.set("#c{gi}",{{opacity:0,visibility:"hidden"}},{_r(min(b, dur))});')
    if props.get("tela_cheia"):
        # na tela cheia a legenda fica abaixo do queixo; durante a abertura de site ela segue na barra do player
        t_desce = _r(props.get("abertura_site", {}).get("fim", 0))
        js.append(f'tl.set("#legwrap",{{y:{LEGENDA_TELA_CHEIA_Y}}},{t_desce});')
    return f"""<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    #root .grp {{ position:absolute; left:0; right:0; top:1150px; height:92px; display:flex; align-items:center; justify-content:center;
      text-align:center; font-family:"Archivo Black"; color:{CORES["ink"]}; letter-spacing:-0.01em; line-height:1; opacity:0;
      text-shadow:0 4px 14px rgba(0,0,0,.85); overflow:visible; padding:0 60px; }}
    #root .ln {{ white-space:normal; word-spacing:.06em; }}
    #root .w {{ display:inline-block; transform-origin:50% 80%; margin:0 .09em; }}
  </style>
  <div id="root" data-composition-id="legendas" data-width="{LARGURA}" data-height="{ALTURA}">
    <div id="legwrap" style="position:absolute;inset:0">{"".join(html)}</div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join(js)}
    window.__timelines["legendas"] = tl;
  </script>
</template>
"""


# ---------------------------------------------------------------- topo (título + palavras grandes)
def cena_topo(props):
    tit = props["titulo"]
    blocos = props.get("topo", [])
    dy = _dy(props)
    fim_topo = max([float(tit["fim"])] + [float(b["fim"]) for b in blocos]) + 0.25
    html = [
        f'<div class="line" id="t1-kicker">{_esc(tit.get("kicker", ""))}</div>',
        f'<div class="line" id="t1-rep">{_esc(tit["linha1"])}</div>',
        f'<div class="line" id="t1-sub"><b>{_esc(tit.get("separador", "×"))}</b> {_esc(tit["linha2"])}</div>',
    ]
    t0 = _r(props.get("abertura_site", {}).get("fim", 0))  # com abertura de site, o título entra depois dela
    js = [
        f'tl.fromTo("#t1-kicker",{{opacity:0.6,scaleX:1.15,filter:"blur(2px)"}},{{opacity:1,scaleX:1,filter:"blur(0px)",duration:0.5,ease:"expo.out"}},{t0});',
        f'tl.fromTo("#t1-rep",{{x:-14,textShadow:"-7px 0 rgba(0,212,184,.9), 7px 0 rgba(120,150,255,.8), {GLOW}"}},{{x:0,textShadow:"{RGB_ZERO}, {GLOW}",duration:0.45,ease:"expo.out"}},{t0});',
        f'tl.fromTo("#t1-sub",{{x:14,opacity:1,textShadow:"7px 0 rgba(0,212,184,.9), -7px 0 rgba(120,150,255,.8), {GLOW}"}},{{x:0,opacity:1,textShadow:"{RGB_ZERO}, {GLOW}",duration:0.45,ease:"expo.out"}},{t0});',
    ]
    for t in tit.get("glitch_em", []):
        js.append(f'tl.fromTo("#t1-rep",{{textShadow:"{RGB0}, {GLOW}"}},{{textShadow:"{RGB_ZERO}, {GLOW}",duration:0.3,immediateRender:false}},{_r(t)});')
    js.append(f'tl.to(["#t1-kicker","#t1-rep","#t1-sub"],{{opacity:0,filter:"blur(10px)",duration:0.2,ease:"power2.in",stagger:0.03}},{_r(tit["fim"])});')

    css_blocos = []
    for i, b in enumerate(blocos):
        p, g = f"tp{i}-p", f"tp{i}-g"
        eco = b.get("estilo") == "eco"
        html.append(f'<div class="line peq" id="{p}">{_esc(b.get("pequeno", ""))}</div>')
        if eco:
            html.append(f'<div class="line eco ec{i}" id="tp{i}-e1" data-layout-ignore>{_esc(b["grande"])}</div>')
            html.append(f'<div class="line eco ec{i}" id="tp{i}-e2" data-layout-ignore>{_esc(b["grande"])}</div>')
        html.append(f'<div class="line {"gr-eco" if eco else "gr"}" id="{g}">{_esc(b["grande"])}</div>')
        css_blocos.append(f'#{p} {{ top:{(278 if eco else 288) + dy}px; }}')
        ini, fim, eg = float(b["inicio"]), float(b["fim"]), float(b.get("entra_grande", b["inicio"]))
        js.append(f'tl.fromTo("#{p}",{{opacity:0,scaleX:1.5,filter:"blur(6px)"}},{{opacity:1,scaleX:1,filter:"blur(0px)",duration:0.4,ease:"expo.out"}},{_r(ini)});')
        if eco:
            js.append(f'tl.fromTo("#{g}",{{opacity:0,scale:0.6,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.35,ease:"expo.out"}},{_r(eg)});')
            js.append(f'tl.fromTo("#tp{i}-e1",{{opacity:0,y:0}},{{opacity:0.18,y:-26,duration:0.4,ease:"expo.out"}},{_r(eg + 0.35)});')
            js.append(f'tl.fromTo("#tp{i}-e2",{{opacity:0,y:0}},{{opacity:0.18,y:26,duration:0.4,ease:"expo.out"}},{_r(eg + 0.9)});')
            for t in b.get("pulsos", []):
                if t <= eg + 0.35:
                    continue  # a entrada já cobre esse momento
                js.append(f'tl.fromTo("#{g}",{{scale:1.12,textShadow:"{RGB0}, {GLOW}"}},{{scale:1,textShadow:"{RGB_ZERO}, {GLOW}",duration:0.32,ease:"expo.out",immediateRender:false}},{_r(t)});')
                js.append(f'tl.fromTo(".ec{i}",{{opacity:0.55}},{{opacity:0.18,duration:0.4,ease:"power2.out",stagger:0.04,immediateRender:false}},{_r(t)});')
            sai = [f"#{p}", f"#{g}", f".ec{i}"]
        else:
            js.append(f'tl.fromTo("#{g}",{{opacity:0,scale:1.25,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.4,ease:"expo.out"}},{_r(eg)});')
            sai = [f"#{p}", f"#{g}"]
        js.append(f'tl.to({json.dumps(sai)},{{opacity:0,filter:"blur(12px)",duration:0.22,ease:"power2.in"}},{_r(fim)});')

    html_s = "\n    ".join(html)
    return fim_topo, f"""<template>
  <style>
    #root {{ position:absolute; inset:0; font-family:"Archivo Black"; color:{CORES["ink"]}; }}
    #root .line {{ position:absolute; left:0; right:0; text-align:center; line-height:1; }}
    #t1-kicker {{ top:{276 + dy}px; font-family:Inter; font-weight:900; font-size:34px; letter-spacing:.32em; color:{CORES["lilac"]}; }}
    #t1-rep {{ top:{318 + dy}px; font-size:80px; text-shadow:{GLOW}; }}
    #t1-sub {{ top:{402 + dy}px; font-size:80px; text-shadow:{GLOW}; }}
    #t1-sub b {{ color:{CORES["mag"]}; font-weight:inherit; }}
    #root .peq {{ font-family:Inter; font-weight:900; font-size:42px; letter-spacing:.32em; color:{CORES["lilac"]}; opacity:0; }}
    #root .gr {{ top:{340 + dy}px; font-size:112px; text-shadow:{GLOW}; opacity:0; }}
    #root .gr-eco {{ top:{326 + dy}px; font-size:146px; color:{CORES["mag"]}; text-shadow:{GLOW}; opacity:0; transform-origin:50% 60%; }}
    #root .eco {{ top:{326 + dy}px; font-size:146px; color:transparent; -webkit-text-stroke:2px rgba(0,212,184,.9); opacity:0; }}
    {" ".join(css_blocos)}
  </style>
  <div id="root" data-composition-id="topo1" data-width="{LARGURA}" data-height="{ALTURA}" data-layout-allow-overlap>
    {html_s}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join(js)}
    window.__timelines["topo1"] = tl;
  </script>
</template>
"""


# ---------------------------------------------------------------- comparação
ICONES = {
    "documento": ('<svg width="84" height="84" viewBox="0 0 84 84"><rect x="14" y="8" width="56" height="68" rx="8" fill="none" stroke="#fff" stroke-width="6"/>'
                  '<path id="cp-sign{n}" d="M24 56 q8 -16 14 -2 t14 -4 t10 2" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-dasharray="60" stroke-dashoffset="60"/>'
                  '<path d="M26 26 h32 M26 38 h22" stroke="#fff" stroke-width="5" stroke-linecap="round"/></svg>'),
    "ondas": ('<svg id="cp-bars{n}" width="150" height="120" viewBox="0 0 150 120">'
              + "".join(f'<rect class="bar" x="{8 + i * 22}" y="20" width="12" height="80" rx="6"/>' for i in range(6))
              + '</svg>'),
}


def cena_comparacao(props):
    c = props["comparacao"]
    O = float(c["inicio"])
    L = lambda t: _r(float(t) - O)
    html, js = [], []
    for n, ln in enumerate(c["linhas"], start=1):
        cor = ln.get("cor", "vermelho" if n == 1 else "verde")
        icone = ICONES[ln.get("icone", "documento" if n == 1 else "ondas")].replace("{n}", str(n))
        html.append(f"""<div class="row" id="cp-r{n}">
      <div class="tag">{_esc(ln.get("tag", ""))}</div>
      <div class="ttl">{_esc(ln["titulo"])}</div>
      <div class="pill {cor}" id="cp-p{n}">{_esc(ln["pilula"])}</div>
      <div class="ring {cor}" id="cp-ring{n}">{icone}</div>
    </div>""")
        if n == 1:
            js.append(f'tl.fromTo("#cp-r1",{{opacity:0,y:60,scale:0.94}},{{opacity:1,y:0,scale:1,duration:0.6,ease:"expo.out"}},{L(O + 0.3)});')
        else:
            js.append(f'tl.fromTo("#cp-r2",{{opacity:0,y:60,scale:0.94,filter:"blur(0px)"}},{{opacity:0.45,y:0,scale:0.96,filter:"blur(6px)",duration:0.6,ease:"expo.out"}},{L(O + 0.45)});')
        js.append(f'tl.fromTo("#cp-ring{n}",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(1.7)"}},{L(ln["icone_em"])});')
        js.append(f'tl.fromTo("#cp-p{n}",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(1.6)"}},{L(ln["pilula_em"])});')
        if 'id="cp-sign' in icone:
            js.append(f'tl.fromTo("#cp-sign{n}",{{strokeDashoffset:60}},{{strokeDashoffset:0,duration:0.5,ease:"power2.out"}},{L(ln["pilula_em"])});')
        rgb = "47,227,154" if cor == "verde" else "255,45,85"
        for k, t in enumerate(ln.get("pulsos", [])):
            ir = "" if k == 0 else ",immediateRender:false"
            if 'id="cp-bars' in icone:
                js.append(f'tl.fromTo("#cp-bars{n} .bar",{{scaleY:1.0}},{{scaleY:(i)=>[0.35,0.8,0.5,1,0.45,0.7][i],duration:0.3,ease:"power2.out",stagger:0.02{ir}}},{L(t)});')
            js.append(f'tl.fromTo("#cp-ring{n}",{{boxShadow:"0 0 0px 0px rgba({rgb},0)"}},{{boxShadow:"0 0 46px 10px rgba({rgb},.55)",duration:0.12,yoyo:true,repeat:1{ir}}},{L(t)});')
    tops = COMPARA_TELA_CHEIA if props.get("tela_cheia") else (715, 935)
    troca = c["troca_foco"]
    js.append(f'tl.to("#cp-r1",{{opacity:0.45,scale:0.96,filter:"blur(6px)",duration:0.45,ease:"power2.inOut"}},{L(troca)});')
    js.append(f'tl.to("#cp-r2",{{opacity:1,scale:1,filter:"blur(0px)",duration:0.45,ease:"power2.inOut"}},{L(troca)});')
    if c.get("juntas") is not None:
        js.append(f'tl.to("#cp-r1",{{opacity:1,scale:1,filter:"blur(0px)",duration:0.35,ease:"power2.out"}},{L(c["juntas"])});')
    js.append(f'tl.to(["#cp-r1","#cp-r2"],{{opacity:0,y:40,filter:"blur(10px)",duration:0.25,ease:"power3.in",stagger:0.05}},{L(float(c["fim"]) - 0.3)});')
    return f"""<template>
  <style>
    #root {{ position:absolute; inset:0; color:{CORES["ink"]}; }}
    #root .row {{ position:absolute; left:60px; width:960px; height:200px; border-radius:28px; padding:20px 30px;
      background:rgba(4,12,52,.82); border:2px solid rgba(112,213,187,.40); box-shadow:0 20px 60px rgba(0,0,0,.6); }}
    #cp-r1 {{ top:{tops[0]}px; }} #cp-r2 {{ top:{tops[1]}px; }}
    #root .tag {{ font-family:Inter; font-weight:800; font-size:28px; letter-spacing:.08em; color:{CORES["lilac"]}; }}
    #root .ttl {{ font-family:"Archivo Black"; font-size:58px; line-height:1.05; margin-top:4px; text-shadow:{GLOW}; }}
    #root .pill {{ display:inline-block; margin-top:10px; font-family:Inter; font-weight:900; font-size:28px; letter-spacing:.04em;
      padding:8px 20px; border-radius:999px; color:#fff; }}
    #root .pill.vermelho {{ background:{CORES["vermelho"]}; box-shadow:0 0 26px rgba(255,45,85,.6); }}
    #root .pill.verde {{ background:{CORES["verde"]}; color:#04140b; box-shadow:0 0 26px rgba(47,227,154,.6); }}
    #root .ring {{ position:absolute; right:30px; top:35px; width:130px; height:130px; border-radius:50%;
      display:flex; align-items:center; justify-content:center; }}
    #root .ring.vermelho {{ background:radial-gradient(circle at 35% 30%, #ff6a86, {CORES["vermelho"]} 60%, #a3102e); }}
    #root .ring.verde {{ background:radial-gradient(circle at 35% 30%, #6dffae, {CORES["verde"]} 60%, #0d8a46); }}
    #root .bar {{ fill:#04140b; transform-box:fill-box; transform-origin:50% 50%; }}
    #root .ring.vermelho .bar {{ fill:#fff; }}
  </style>
  <div id="root" data-composition-id="compara" data-width="{LARGURA}" data-height="{ALTURA}">
    {"".join(html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join(js)}
    window.__timelines["compara"] = tl;
  </script>
</template>
"""


# ---------------------------------------------------------------- recapitulação
def cena_recap(props):
    r = props["recap"]
    R = float(r["inicio"])
    LR = lambda t: _r(float(t) - R)
    dy = _dy(props)
    tops = [(282 + dy, 336 + dy), (388 + dy, 440 + dy)]
    html, css, js = [], [], []
    for n, (ln, (tt, tp)) in enumerate(zip(r["linhas"][:2], tops)):
        cor = ln.get("cor", "vermelho" if n == 0 else "verde")
        html.append(f'<div class="rc" id="rc-t{n}">{_esc(ln["titulo"])}</div>')
        html.append(f'<div class="rc" id="rc-p{n}"><span class="pl {cor}">{_esc(ln["pilula"])}</span></div>')
        css.append(f'#rc-t{n} {{ top:{tt}px; }} #rc-p{n} {{ top:{tp}px; }}')
        base = R + 0.15 + n * 0.45
        js.append(f'tl.fromTo("#rc-t{n}",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:0.2,ease:"power3.out"}},{LR(base)});')
        js.append(f'tl.fromTo("#rc-p{n}",{{opacity:0,scale:0.7}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(1.6)"}},{LR(base + 0.2)});')
    for k, t in enumerate(r.get("pulsos", [])):
        ir = "" if k == 0 else ",immediateRender:false"
        js.append(f'tl.fromTo(["#rc-p0 .pl","#rc-p1 .pl"],{{scale:1.12}},{{scale:1,duration:0.25,ease:"power3.out",stagger:0.06{ir}}},{LR(t)});')
    return f"""<template>
  <style>
    #root {{ position:absolute; inset:0; color:{CORES["ink"]}; }}
    #root .rc {{ position:absolute; left:0; right:0; text-align:center; line-height:1; }}
    #rc-t0, #rc-t1 {{ font-family:"Archivo Black"; font-size:52px; text-shadow:{GLOW}; }}
    {" ".join(css)}
    #root .pl {{ display:inline-block; font-family:Inter; font-weight:900; font-size:28px; padding:5px 18px; border-radius:999px; }}
    #root .pl.vermelho {{ background:{CORES["vermelho"]}; color:#fff; }}
    #root .pl.verde {{ background:{CORES["verde"]}; color:#04140b; }}
  </style>
  <div id="root" data-composition-id="recap" data-width="{LARGURA}" data-height="{ALTURA}">
    {"".join(html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join(js)}
    window.__timelines["recap"] = tl;
  </script>
</template>
"""


# ---------------------------------------------------------------- abertura: site de fofoca
def cena_site(props):
    """Abertura opcional: navegador de celular digita a URL, carrega um site de fofoca e a
    'foto' da matéria é o próprio card da aula (buraco na página na posição do card).
    No fim, a página cresce e some, deixando o card no lugar e o template segue."""
    a = props["abertura_site"]
    F = float(a["fim"])
    url = a["url"]
    cx, cy = CARD["left"] + CARD["w"] / 2, CARD["top"] + CARD["h"] / 2
    chars = "".join(f'<span class="ch" id="u{i}">{_esc(c)}</span>' for i, c in enumerate(url))
    manchete = _esc(a["manchete"])
    for d in a.get("destaques", []):
        manchete = manchete.replace(_esc(d), f'<mark>{_esc(d)}</mark>')
    ticker = _esc(a.get("ticker", a["manchete"]))
    reacoes = "".join(f'<span class="rx" id="rx{i}">{_esc(r)}</span>' for i, r in enumerate(a.get("reacoes", [])))
    t_dig0, t_dig1 = 0.15, min(1.05, F - 1.6)
    dt = (t_dig1 - t_dig0) / max(len(url), 1)
    carga = t_dig1 + 0.08
    pronto = carga + 0.45
    js = [f'tl.set("#u{i}",{{opacity:1}},{_r(t_dig0 + i * dt)});' for i in range(len(url))]
    js += [
        f'tl.fromTo("#browser",{{scale:0.92,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"expo.out"}},0);',
        f'tl.fromTo("#cursor",{{x:300,y:420,opacity:0}},{{x:0,y:0,opacity:1,duration:0.25,ease:"power3.out"}},0);',
        f'tl.fromTo("#tap1",{{scale:0.2,opacity:0.8}},{{scale:1.6,opacity:0,duration:0.35,ease:"power2.out"}},0.1);',
        f'tl.fromTo("#caret",{{opacity:1}},{{opacity:0,duration:0.12,repeat:{int(F / 0.3)},yoyo:true,ease:"none"}},0);',
        f'tl.to("#urlpill",{{backgroundColor:"#ffe1f7",duration:0.08,yoyo:true,repeat:1}},{_r(carga)});',
        f'tl.fromTo("#loadbar",{{scaleX:0}},{{scaleX:1,duration:0.45,ease:"power2.in"}},{_r(carga)});',
        f'tl.to("#loadbar",{{opacity:0,duration:0.15}},{_r(pronto)});',
        f'tl.fromTo("#hdr",{{y:-100,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:"expo.out"}},{_r(pronto)});',
        f'tl.fromTo("#tick",{{opacity:0}},{{opacity:1,duration:0.2}},{_r(pronto + 0.1)});',
        f'tl.fromTo("#tickmove",{{x:0}},{{x:-1400,duration:{_r(F)},ease:"none"}},0);',
        f'tl.fromTo("#urg",{{opacity:1}},{{opacity:0.35,duration:0.25,yoyo:true,repeat:{int(F / 0.5)},ease:"none"}},{_r(pronto)});',
        f'tl.fromTo("#head",{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"expo.out"}},{_r(pronto + 0.18)});',
        f'tl.fromTo("#head mark",{{backgroundSize:"0% 100%"}},{{backgroundSize:"100% 100%",duration:0.35,ease:"power2.out"}},{_r(pronto + 0.5)});',
        f'tl.to("#skel",{{opacity:0,duration:0.3,ease:"power2.out"}},{_r(pronto + 0.25)});',
        f'tl.fromTo("#prog",{{scaleX:0}},{{scaleX:0.35,duration:{_r(F - pronto)},ease:"none"}},{_r(pronto)});',
        f'tl.fromTo("#fina",{{y:20,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:"expo.out"}},{_r(pronto + 0.4)});',
        f'tl.fromTo("#byline",{{opacity:0}},{{opacity:1,duration:0.3}},{_r(pronto + 0.5)});',
        f'tl.fromTo(".rx",{{scale:0.5,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"back.out(2)",stagger:0.08}},{_r(pronto + 0.6)});',
        f'tl.fromTo(".rel",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.35,stagger:0.08,ease:"expo.out"}},{_r(pronto + 0.7)});',
        f'tl.to("#cursor",{{x:{_r(cx - 760)},y:{_r(cy - 150)},duration:0.45,ease:"power2.inOut"}},{_r(F - 1.05)});',
        f'tl.fromTo("#tap2",{{scale:0.2,opacity:0.9}},{{scale:2.2,opacity:0,duration:0.4,ease:"power2.out"}},{_r(F - 0.6)});',
        f'tl.to("#cursor",{{opacity:0,duration:0.15}},{_r(F - 0.5)});',
        f'tl.to("#page",{{scale:1.9,opacity:0,duration:0.5,ease:"power3.in"}},{_r(F - 0.5)});',
    ]
    return f"""<template>
  <style>
    #root {{ position:absolute; inset:0; font-family:Inter; }}
    #page {{ position:absolute; inset:0; transform-origin:{cx}px {cy}px; }}
    #hole {{ position:absolute; left:{CARD["left"]}px; top:{CARD["top"]}px; width:{CARD["w"]}px; height:{CARD["h"]}px;
      border-radius:30px; box-shadow:0 0 0 2400px #fff6fb; }}
    #browser {{ position:absolute; left:0; top:0; width:1080px; height:214px; background:#f1e7f6; border-bottom:2px solid #e3d2ec; }}
    #urlpill {{ position:absolute; left:40px; right:40px; top:96px; height:88px; border-radius:44px; background:#fff;
      box-shadow:0 2px 10px rgba(20,40,140,.12); display:flex; align-items:center; padding:0 34px; gap:18px; }}
    #urltxt {{ font-weight:600; font-size:38px; color:#2a1838; letter-spacing:-.01em; white-space:nowrap; }}
    #urltxt .ch {{ opacity:0; }}
    #caret {{ display:inline-block; width:3px; height:42px; background:#00d4b8; vertical-align:middle; margin-left:2px; }}
    #loadbar {{ position:absolute; left:0; top:208px; width:1080px; height:7px; background:#00d4b8; transform-origin:0 50%; transform:scaleX(0); }}
    #hdr {{ position:absolute; left:0; top:216px; width:1080px; height:92px; background:#00d4b8; display:flex; align-items:center;
      justify-content:space-between; padding:0 44px; color:#fff; opacity:0; }}
    #logo {{ font-family:"Archivo Black"; font-size:44px; letter-spacing:-.01em; }}
    #logo b {{ color:#ffe15a; font-weight:inherit; }}
    #menu {{ width:46px; height:34px; border-top:6px solid #fff; border-bottom:6px solid #fff; position:relative; }}
    #menu:after {{ content:""; position:absolute; left:0; right:0; top:8px; height:6px; background:#fff; }}
    #tick {{ position:absolute; left:0; top:308px; width:1080px; height:54px; background:#120418; overflow:hidden; opacity:0; }}
    #urg {{ position:absolute; left:0; top:0; height:54px; padding:0 22px; background:#ff2d55; color:#fff; font-weight:900; font-size:28px;
      display:flex; align-items:center; letter-spacing:.06em; z-index:2; }}
    #tickmove {{ position:absolute; left:220px; top:0; height:54px; display:flex; align-items:center; white-space:nowrap;
      color:#fff; font-weight:800; font-size:28px; letter-spacing:.04em; }}
    #head {{ position:absolute; left:60px; right:60px; top:374px; font-family:"Archivo Black"; font-size:44px; line-height:1.08;
      color:#0a1230; opacity:0; }}
    #head mark {{ color:#0a1230; background:linear-gradient(#ffe15a,#ffe15a) no-repeat 0 85%; background-size:0% 100%; padding:0 4px; }}
    #skel {{ position:absolute; left:{CARD["left"]}px; top:{CARD["top"]}px; width:{CARD["w"]}px; height:{CARD["h"]}px; border-radius:30px;
      background:linear-gradient(110deg,#efe3f4 30%,#f9f1fb 50%,#efe3f4 70%); }}
    #player {{ position:absolute; left:{CARD["left"]}px; top:{CARD["top"] + CARD["h"] + 8}px; width:{CARD["w"]}px; height:104px; border-radius:22px;
      background:#06103a; overflow:hidden; }}
    #prog {{ position:absolute; left:0; bottom:0; width:100%; height:7px; background:#00d4b8; transform-origin:0 50%; }}
    #fina {{ position:absolute; left:60px; right:60px; top:1268px; font-weight:700; font-size:34px; line-height:1.25; color:#3b2c45; opacity:0; }}
    #byline {{ position:absolute; left:60px; top:1360px; font-weight:500; font-size:28px; color:#8a7a94; opacity:0; }}
    #rxs {{ position:absolute; left:60px; top:1414px; display:flex; gap:16px; }}
    #root .rx {{ display:inline-block; padding:12px 24px; border-radius:999px; background:#fff; border:2px solid #f0d4ea;
      font-weight:800; font-size:28px; color:#3b2c45; opacity:0; }}
    #root .rel {{ position:absolute; left:60px; right:60px; height:150px; border-radius:22px; background:#f3e8f6; opacity:0; }}
    #root .rel i {{ position:absolute; left:20px; top:20px; width:150px; height:110px; border-radius:14px; background:#e6d3ee; }}
    #root .rel b {{ position:absolute; left:196px; right:40px; height:22px; border-radius:11px; background:#e6d3ee; }}
    #cursor {{ position:absolute; left:760px; top:150px; width:64px; height:64px; opacity:0; z-index:9; }}
    #root .tap {{ position:absolute; width:90px; height:90px; border-radius:50%; background:rgba(0,212,184,.45); opacity:0; }}
    #tap1 {{ left:715px; top:105px; }}
    #tap2 {{ left:{_r(cx - 45)}px; top:{_r(cy - 45)}px; }}
  </style>
  <div id="root" data-composition-id="site" data-width="{LARGURA}" data-height="{ALTURA}" data-layout-allow-overlap>
    <div id="page">
      <div id="hole" data-layout-ignore></div>
      <div id="skel" data-layout-ignore></div>
      <div id="browser">
        <div id="urlpill">
          <svg width="30" height="36" viewBox="0 0 30 36"><rect x="3" y="15" width="24" height="19" rx="4" fill="#7a6a86"/><path d="M8 15 v-5 a7 7 0 0 1 14 0 v5" fill="none" stroke="#7a6a86" stroke-width="4"/></svg>
          <div id="urltxt">{chars}<span id="caret"></span></div>
        </div>
      </div>
      <div id="loadbar"></div>
      <div id="hdr"><div id="logo">{_esc(a["nome"])} <b>✦</b></div><div id="menu"></div></div>
      <div id="tick"><div id="urg">{_esc(a.get("selo", "URGENTE"))}</div><div id="tickmove">{ticker} • {ticker} • {ticker}</div></div>
      <div id="head">{manchete}</div>
      <div id="player" data-layout-ignore><div id="prog"></div></div>
      <div id="fina">{_esc(a.get("linha_fina", ""))}</div>
      <div id="byline">{_esc(a.get("byline", "por Redação · há 2 min"))}</div>
      <div id="rxs">{reacoes}</div>
      <div class="rel" style="top:1520px"><i></i><b style="top:34px"></b><b style="top:74px;right:180px"></b></div>
      <div class="rel" style="top:1690px"><i></i><b style="top:34px"></b><b style="top:74px;right:240px"></b></div>
      <div class="tap" id="tap1"></div>
      <div class="tap" id="tap2"></div>
    </div>
    <svg id="cursor" viewBox="0 0 64 64"><path d="M14 6 L14 50 L25 39 L33 58 L41 54 L33 36 L49 36 Z" fill="#fff" stroke="#0a1230" stroke-width="4" stroke-linejoin="round"/></svg>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join(js)}
    window.__timelines["site"] = tl;
  </script>
</template>
"""


# ---------------------------------------------------------------- raiz
def raiz(props, fim_topo):
    dur = _r(props["duracao"])
    cam = props.get("camera", {})
    foco = cam.get("foco_zoom", "74% 30%")
    js = [
        f'tl.fromTo("#orb1",{{rotation:0,x:0}},{{rotation:24,x:60,duration:{dur},ease:"none"}},0);',
        f'tl.fromTo("#orb2",{{x:0,y:0,scale:1}},{{x:-120,y:60,scale:1.25,duration:{dur},ease:"none"}},0);',
        'tl.fromTo("#cardwrap",{scale:0.94,rotationX:14,y:30,transformPerspective:1400},{scale:1,rotationX:0,y:0,duration:1.1,ease:"expo.out"},0);',
    ]
    cheia = bool(props.get("tela_cheia"))
    ab = props.get("abertura_site")
    if cheia:
        js.pop()  # sem a entrada inclinada do card
        if ab:
            F = float(ab["fim"])
            # durante a abertura o vídeo inteiro fica reduzido e recortado na "foto" da matéria (CARD);
            # no toque ele cresce até a tela toda (só transform e clip-path)
            k = CARD["w"] / LARGURA
            dy = (CARD["top"] + CARD["h"] / 2) - ALTURA / 2
            iv = (ALTURA - CARD["h"] / k) / 2
            js += [
                f'tl.fromTo("#cardwrap",{{scale:{k:.4f},y:{dy:.1f},clipPath:"inset({iv:.1f}px 0px {iv:.1f}px 0px round {30 / k:.1f}px)"}},'
                f'{{scale:1,y:0,clipPath:"inset(0px 0px 0px 0px round 0px)",duration:0.5,ease:"power3.inOut",immediateRender:true}},{_r(F - 0.5)});',
                f'tl.fromTo("#scrim",{{opacity:0}},{{opacity:1,duration:0.4}},{_r(F - 0.2)});',
            ]
    eventos = []
    for z in cam.get("zoom", []):
        t, escala, d = z[:3]
        ease = z[3] if len(z) > 3 else ("power3.out" if escala > 1 else "power2.inOut")
        eventos.append((float(t), f'tl.to("#cardzoom",{{scale:{escala},duration:{d},ease:"{ease}"}},{_r(t)});'))
    if props.get("comparacao") and not cheia:
        sobe, desce = cam.get("card_topo", [props["comparacao"]["inicio"], float(props["comparacao"]["fim"]) - 0.2])
        eventos.append((float(sobe), f'tl.to("#cardwrap",{{scale:{CARD_TOPO["escala"]},y:{CARD_TOPO["y"]},duration:0.7,ease:"power2.inOut"}},{_r(sobe)});'))
        eventos.append((float(desce), f'tl.to("#cardwrap",{{scale:1,y:0,duration:0.7,ease:"power2.inOut"}},{_r(desce)});'))
    js += [e for _, e in sorted(eventos, key=lambda x: x[0])]

    hosts = [f'<div id="topo1" data-composition-id="topo1" data-composition-src="compositions/topo1.html" data-start="0" data-duration="{_r(fim_topo)}" data-track-index="2" data-track-kind="graphics" data-width="{LARGURA}" data-height="{ALTURA}" style="z-index:3"></div>']
    if props.get("comparacao"):
        c = props["comparacao"]
        hosts.append(f'<div id="compara" data-composition-id="compara" data-composition-src="compositions/compara.html" data-start="{_r(c["inicio"])}" data-duration="{_r(float(c["fim"]) - float(c["inicio"]))}" data-track-index="3" data-track-kind="graphics" data-width="{LARGURA}" data-height="{ALTURA}" style="z-index:3"></div>')
    if props.get("recap"):
        r = float(props["recap"]["inicio"])
        hosts.append(f'<div id="recap" data-composition-id="recap" data-composition-src="compositions/recap.html" data-start="{_r(r)}" data-duration="{_r(float(dur) - r)}" data-track-index="4" data-track-kind="graphics" data-width="{LARGURA}" data-height="{ALTURA}" style="z-index:3"></div>')
    if props.get("abertura_site"):
        hosts.append(f'<div id="site" data-composition-id="site" data-composition-src="compositions/site.html" data-start="0" data-duration="{_r(props["abertura_site"]["fim"])}" data-track-index="6" data-track-kind="graphics" data-width="{LARGURA}" data-height="{ALTURA}" style="z-index:4"></div>')
    hosts.append(f'<div id="legendas" data-composition-id="legendas" data-composition-src="compositions/legendas.html" data-start="0" data-duration="{dur}" data-track-index="5" data-track-kind="captions" data-width="{LARGURA}" data-height="{ALTURA}" style="z-index:5"></div>')

    if cheia:
        tela_cheia_css = (f'#cardwrap {{ left:0px; top:0px; width:{LARGURA}px; height:{ALTURA}px; }}'
                          ' #cardframe { border-radius:0; border:0; box-shadow:none; }')
        scrim_html = f'<div id="scrim" data-layout-ignore style="z-index:2;{"opacity:0" if ab else ""}"></div>'
    else:
        tela_cheia_css, scrim_html = "", ""
    return f"""<!doctype html>
<html lang="pt-BR" data-composition-variables='[
  {{"id":"color-ground","type":"color","label":"Fundo","default":"{CORES["ground"]}"}},
  {{"id":"color-accent","type":"color","label":"Destaque","default":"{CORES["mag"]}"}}
]'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={LARGURA}, height={ALTURA}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:{LARGURA}px; height:{ALTURA}px; overflow:hidden; background:{CORES["ground"]}; }}
      #root {{ position:relative; width:{LARGURA}px; height:{ALTURA}px; overflow:hidden; }}
      #bg {{ position:absolute; inset:0; background:radial-gradient(ellipse 70% 45% at 50% 42%, #0b1f78 0%, #05103f 55%, {CORES["ground"]} 100%); }}
      #orb1 {{ position:absolute; left:-380px; top:1180px; width:980px; height:980px; border-radius:50%;
        background:radial-gradient(circle at 62% 28%, #2346e0 0%, #0e2690 32%, #040b33 70%); opacity:.85; }}
      #orb2 {{ position:absolute; left:820px; top:120px; width:300px; height:300px; border-radius:50%;
        background:radial-gradient(circle at 40% 35%, rgba(0,212,184,.55), rgba(35,70,224,.15) 60%, rgba(0,0,0,0) 72%); }}
      #grain {{ position:absolute; inset:0; opacity:.08; mix-blend-mode:overlay;
        background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>"); }}
      #cardwrap {{ position:absolute; left:{CARD["left"]}px; top:{CARD["top"]}px; width:{CARD["w"]}px; height:{CARD["h"]}px; transform-origin:50% 50%; }}
      #cardframe {{ position:absolute; inset:0; border-radius:30px; overflow:hidden; border:3px solid rgba(0,212,184,.55);
        box-shadow:0 0 40px rgba(0,212,184,.35), 0 0 120px rgba(35,70,224,.35), 0 30px 80px rgba(0,0,0,.7); background:#000; }}
      #cardzoom {{ position:absolute; inset:0; transform-origin:{foco}; }}
      #aula {{ position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; object-position:50% 50%; }}
      #scrim {{ position:absolute; inset:0; pointer-events:none;
        background:linear-gradient(180deg, rgba(3,7,34,.45) 0%, rgba(3,7,34,0) 16%, rgba(3,7,34,0) 50%, rgba(3,7,34,.55) 58%, rgba(3,7,34,.78) 72%, rgba(3,7,34,.88) 100%); }}
      {tela_cheia_css}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{LARGURA}" data-height="{ALTURA}">
      <div id="bg"></div>
      <div id="orb1" data-layout-ignore></div>
      <div id="orb2" data-layout-ignore></div>
      <div id="cardwrap" style="z-index:2">
        <div id="cardframe" data-layout-allow-overflow>
          <div id="cardzoom">
            <video id="aula" class="clip" src="assets/aula.mp4" data-start="0" data-duration="{dur}" data-track-index="0" muted playsinline></video>
          </div>
        </div>
      </div>
      {scrim_html}
      <audio id="voz" class="clip" src="assets/voz.m4a" data-start="0" data-duration="{dur}" data-track-index="1" data-volume="1"></audio>
      {chr(10).join("      " + h for h in hosts).strip()}
      <div id="grain" data-layout-ignore style="z-index:6"></div>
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
    fim_topo, topo = cena_topo(props)
    arquivos = {
        "index.html": raiz(props, fim_topo),
        "compositions/topo1.html": topo,
        "compositions/legendas.html": cena_legenda(props),
    }
    if props.get("comparacao"):
        arquivos["compositions/compara.html"] = cena_comparacao(props)
    if props.get("recap"):
        arquivos["compositions/recap.html"] = cena_recap(props)
    if props.get("abertura_site"):
        arquivos["compositions/site.html"] = cena_site(props)
    return arquivos
