"""Template ANTES × AGORA NEON: gera o projeto HyperFrames (HTML) de um corte 9:16 "N mudanças".

Visual: fundo preto com brilho verde × vermelho e grade fina, cartões de vidro, contador que sobe,
números que caem com piscada vermelha, balança e cartão que se parte em dois. Legenda branca com a
palavra falada em verde e ênfases grandes em linha própria. Câmera do professor só na abertura e no
fecho (onde a fonte tem rosto); no miolo, só motion com a voz.

Entrada: props (ver docs/templates/antes-agora-neon/README.md) + corte = {"trechos", "duracao",
"palavras"} com as palavras já no tempo do corte (gerado por rodar.py montar). Os momentos das
animações são âncoras de palavra ("aumentou", "peso#2" = 2ª ocorrência dentro da cena), resolvidas
na legenda já corrigida, sem acento e sem pontuação.
"""
import re
import unicodedata

VERDE, VERMELHO, TINTA, FUNDO = "#39ff5a", "#ff2d3d", "#f4fff6", "#030503"
GLOW_V = "0 0 22px rgba(57,255,90,.65), 0 0 60px rgba(57,255,90,.35)"
SFX_ARQS = ("whoosh.wav", "pop.wav", "count.wav", "rise.wav", "snap.wav")
TIPOS = ("lista", "numeros", "divide")


def r(x):
    return round(float(x), 3)


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def norm(s):
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w×]+", "", s)


# ------------------------------------------------------------------ palavras e âncoras
def aplicar_trocas(palavras, trocas):
    """Troca sequências de palavras (["isso tudo", "estudo"]) distribuindo o tempo do trecho."""
    ws = [dict(w) for w in palavras]
    for de, para in trocas or []:
        alvo = [norm(x) for x in de.split()]
        novo = para.split()
        i = 0
        while i <= len(ws) - len(alvo):
            if [norm(w["w"]) for w in ws[i:i + len(alvo)]] == alvo:
                s, e = ws[i]["s"], ws[i + len(alvo) - 1]["e"]
                pont = re.findall(r"[,.?!:;]+$", ws[i + len(alvo) - 1]["w"])
                passo = (e - s) / len(novo)
                rep = [dict(w=p, s=r(s + k * passo), e=r(s + (k + 1) * passo)) for k, p in enumerate(novo)]
                if pont:
                    rep[-1]["w"] += pont[0]
                ws[i:i + len(alvo)] = rep
                i += len(novo)
            else:
                i += 1
    return ws


class Ancoras:
    def __init__(self, palavras):
        self.w = palavras
        self.n = [norm(p["w"]) for p in palavras]

    def idx(self, ancora, desde=0.0, ate=None):
        nome, _, k = str(ancora).partition("#")
        k = int(k or 1)
        alvo = [norm(x) for x in nome.split()]
        achou = 0
        for i in range(len(self.w) - len(alvo) + 1):
            if self.w[i]["s"] < desde - 0.01 or (ate is not None and self.w[i]["s"] > ate):
                continue
            if self.n[i:i + len(alvo)] == alvo:
                achou += 1
                if achou == k:
                    return i
        raise ValueError(f"âncora '{ancora}' não encontrada" + (f" depois de {desde:.2f}s" if desde else ""))

    def t(self, ancora, desde=0.0, ate=None):
        return self.w[self.idx(ancora, desde, ate)]["s"]


# ------------------------------------------------------------------ validação
def validar(props, corte=None):
    erros = []
    for campo in ("fonte", "palavras", "trechos", "blocos"):
        if campo not in props:
            erros.append(f"falta o campo '{campo}'")
    tr = props.get("trechos", [])
    for i, t in enumerate(tr):
        if len(t) != 3 or t[2] not in ("camera", "motion") or not t[0] < t[1]:
            erros.append(f"trechos[{i}] precisa ser [inicio, fim, 'camera'|'motion'] com inicio < fim")
    for i in range(1, len(tr)):
        if len(tr[i]) == 3 and len(tr[i - 1]) == 3 and tr[i][0] < tr[i - 1][1]:
            erros.append(f"trechos[{i}] começa antes do fim do trecho anterior")
    if props.get("abertura") and (not tr or tr[0][2] != "camera"):
        erros.append("abertura exige que o primeiro trecho seja 'camera'")
    if props.get("fecho") and (not tr or tr[-1][2] != "camera"):
        erros.append("fecho exige que o último trecho seja 'camera'")
    blocos = props.get("blocos", [])
    if not 1 <= len(blocos) <= 5:
        erros.append("blocos precisa ter de 1 a 5 mudanças")
    for i, b in enumerate(blocos):
        if b.get("tipo") not in TIPOS:
            erros.append(f"blocos[{i}].tipo precisa ser um de {TIPOS}")
        for campo in ("titulo", "inicio"):
            if campo not in b:
                erros.append(f"blocos[{i}] precisa de '{campo}'")
        if b.get("tipo") == "lista" and len(b.get("antes", {}).get("itens", [])) + len(b.get("agora", {}).get("novos", [])) > 8:
            erros.append(f"blocos[{i}]: lista com mais de 8 itens não cabe no cartão")
        if b.get("tipo") == "numeros" and not 1 <= len(b.get("cartoes", [])) <= 2:
            erros.append(f"blocos[{i}]: numeros precisa de 1 ou 2 cartões")
    if corte is not None and not erros:
        try:
            _gerar(props, corte, False)  # resolve todas as âncoras das cenas
        except (ValueError, KeyError, IndexError) as e:
            erros.append(str(e))
    return erros


# ------------------------------------------------------------------ plano de cenas
def plano(props, corte):
    """Resolve as âncoras e devolve as cenas [(id, inicio, fim)] e as palavras corrigidas."""
    ws = aplicar_trocas(corte["palavras"], props.get("legenda", {}).get("trocas"))
    A = Ancoras(ws)
    tr, dur = corte["trechos"], corte["duracao"]
    cenas = []
    cam1_fim = tr[0]["corte_fim"] if props.get("abertura") else 0.0
    fecho_ini = tr[-1]["corte_ini"] if props.get("fecho") else dur
    if props.get("abertura"):
        cenas.append(("abertura", 0.0, cam1_fim))
    inis, desde = [], cam1_fim
    for b in props["blocos"]:
        t0 = A.t(b["inicio"], desde, fecho_ini)
        inis.append(t0 - 0.06)
        desde = t0 + 0.01
    if props.get("contador"):
        cenas.append(("contador", cam1_fim, inis[0]))
    for k, t0 in enumerate(inis):
        fim = inis[k + 1] if k + 1 < len(inis) else fecho_ini
        cenas.append((f"b{k + 1}", max(t0, cam1_fim), fim))
    if props.get("fecho"):
        cenas.append(("fecho", fecho_ini, dur))
    return cenas, ws, A


# ------------------------------------------------------------------ legenda
def grupos_legenda(ws, enfases, emendas=()):
    """Grupos de até 3 palavras; quebra em pontuação, ênfase e emenda entre trechos."""
    quebra = {i for i in range(1, len(ws)) if any(ws[i - 1]["s"] < t - 0.02 <= ws[i]["s"] for t in emendas)}
    alvo = [[norm(x) for x in e.split()] for e in enfases or []]
    n = [norm(w["w"]) for w in ws]
    gr, i = [], 0
    while i < len(ws):
        hit = next((len(a) for a in alvo if n[i:i + len(a)] == a), 0)
        if hit:
            gr.append((i, i + hit - 1, True))
            i += hit
            continue
        j = i
        while j + 1 < len(ws) and j - i < 2 and not re.search(r"[,.?!:;]$", ws[j]["w"]) \
                and not any(n[j + 1:j + 1 + len(a)] == a for a in alvo) and j + 1 not in quebra:
            j += 1
        gr.append((i, j, False))
        i = j + 1
    # palavra solta no fim de frase vai para o grupo anterior (até 4 palavras)
    out = []
    for g in gr:
        if out and not g[2] and g[0] == g[1] and not out[-1][2] and out[-1][1] - out[-1][0] <= 2 \
                and not re.search(r"[,.?!:;]$", ws[out[-1][1]]["w"]) and g[0] not in quebra:
            out[-1] = (out[-1][0], g[1], False)
        else:
            out.append(g)
    return out


def cena_legenda(ws, dur, enfases, topo_px, emendas=()):
    gr = grupos_legenda(ws, enfases, emendas)
    html, js = [], []
    for gi, (a, b, enf) in enumerate(gr):
        ps = [(w["w"].rstrip(",.?!:;"), w["s"]) for w in ws[a:b + 1]]
        ini = ws[a]["s"] - 0.04
        prox = ws[gr[gi + 1][0]]["s"] - 0.04 if gi + 1 < len(gr) else dur
        fim = min(prox, ws[b]["e"] + 0.45, dur)
        txt = " ".join(p for p, _ in ps)
        fs = "" if enf else (' style="font-size:54px"' if len(txt) > 20 else "")
        spans = " ".join(f'<span class="w" id="c{gi}w{wi}">{_esc(p.upper() if enf else p)}</span>' for wi, (p, _) in enumerate(ps))
        html.append(f'<div class="{"grp enf" if enf else "grp"}" id="c{gi}"{fs}><div class="ln">{spans}</div></div>')
        if enf:
            js.append(f'tl.fromTo("#c{gi}",{{opacity:0,scale:1.35,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.22,ease:"expo.out"}},{r(ini)});')
        else:
            js.append(f'tl.fromTo("#c{gi}",{{opacity:0,y:16,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.16,ease:"power3.out"}},{r(ini)});')
            for wi, (p, ts) in enumerate(ps):
                js.append(f'tl.fromTo("#c{gi}w{wi}",{{color:"{TINTA}",scale:1}},{{color:"{VERDE}",scale:1.06,duration:0.07,ease:"power2.out"}},{r(ts)});')
                if wi + 1 < len(ps):
                    js.append(f'tl.to("#c{gi}w{wi}",{{color:"{TINTA}",scale:1,duration:0.1}},{r(max(ts + 0.08, ps[wi + 1][1]))});')
        js.append(f'tl.to("#c{gi}",{{opacity:0,duration:0.1,ease:"power2.in"}},{r(fim - 0.1)});')
        js.append(f'tl.set("#c{gi}",{{opacity:0}},{r(fim)});')
    return f"""<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    #root .grp {{ position:absolute; left:0; right:0; top:{topo_px}px; height:120px; display:flex; align-items:center; justify-content:center;
      text-align:center; font-family:"Archivo Black"; font-size:62px; color:{TINTA}; line-height:1; opacity:0; padding:0 70px;
      text-shadow:0 4px 16px rgba(0,0,0,.9), 0 0 2px rgba(0,0,0,.9); }}
    #root .grp.enf {{ font-size:104px; color:{VERDE}; letter-spacing:-.01em; text-shadow:{GLOW_V}, 0 6px 18px rgba(0,0,0,.9); }}
    #root .ln {{ word-spacing:.05em; }}
    #root .w {{ display:inline-block; transform-origin:50% 80%; margin:0 .08em; }}
  </style>
  <div id="root" data-composition-id="legendas" data-width="1080" data-height="1920">
    {"".join(html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join(js)}
    window.__timelines["legendas"] = tl;
  </script>
</template>
"""


# ------------------------------------------------------------------ peças comuns
CSS_COMUM = f"""
    #root {{ position:absolute; inset:0; color:{TINTA}; }}
    #root .top {{ position:absolute; left:0; right:0; top:290px; display:flex; justify-content:center; align-items:center; gap:22px; }}
    #root .chip {{ font-family:"Archivo Black"; font-size:40px; background:{VERDE}; color:#031a07; padding:8px 22px; border-radius:16px; box-shadow:0 0 30px rgba(57,255,90,.6); }}
    #root .tt {{ font-family:"Archivo Black"; font-size:52px; }}
    #root .glass {{ position:absolute; border-radius:32px; overflow:hidden;
      background:linear-gradient(180deg, rgba(255,255,255,.10) 0%, rgba(255,255,255,.02) 100%);
      border:2px solid rgba(255,255,255,.22); box-shadow:inset 0 1px 0 rgba(255,255,255,.3), 0 20px 60px rgba(0,0,0,.5); }}
    #root .glass.v {{ background:linear-gradient(180deg, rgba(57,255,90,.18) 0%, rgba(57,255,90,.03) 100%); border-color:rgba(57,255,90,.5); box-shadow:0 0 50px rgba(57,255,90,.22), inset 0 1px 0 rgba(255,255,255,.3); }}
    #root .glass.r {{ background:linear-gradient(180deg, rgba(255,45,61,.16), rgba(255,45,61,.03)); border-color:rgba(255,45,61,.35); box-shadow:none; }}
    #root .grid {{ position:absolute; inset:0; opacity:.18;
      background-image:linear-gradient(rgba(255,255,255,.6) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.6) 1px, transparent 1px); background-size:56px 56px; }}
    #root .lab {{ font-family:Inter; font-weight:700; font-size:30px; letter-spacing:.14em; color:rgba(244,255,246,.75); }}
    #root .big {{ font-family:"Archivo Black"; line-height:1; }}
    #root .pillv {{ display:inline-block; font-family:Inter; font-weight:900; font-size:30px; padding:8px 20px; border-radius:999px; background:{VERDE}; color:#031a07; box-shadow:0 0 22px rgba(57,255,90,.55); }}
    #root .pillw {{ display:inline-block; font-family:Inter; font-weight:900; font-size:30px; padding:8px 20px; border-radius:999px; background:rgba(255,255,255,.12); border:1.5px solid rgba(255,255,255,.3); }}
"""


def topo(n, total, titulo, p):
    fs = 52 if len(titulo) <= 16 else 44
    return f'<div class="top" id="{p}-top"><span class="chip">{n}/{total}</span><span class="tt" style="font-size:{fs}px">{_esc(titulo)}</span></div>'


def cena(cid, html, js, css=""):
    return f"""<template>
  <style>{CSS_COMUM}{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">
    {html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join(js)}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""


def _destaca(texto, destaques):
    out = _esc(texto)
    for d in destaques or []:
        out = out.replace(_esc(d), f'<span class="v">{_esc(d)}</span>', 1)
    return out


# ------------------------------------------------------------------ abertura (sobre a câmera)
def cena_abertura(ab, A, dur):
    t1 = A.t(ab["linha1_em"]) if ab.get("linha1_em") else 0.15
    t2 = A.t(ab["linha2_em"]) if ab.get("linha2_em") else min(dur * 0.4, t1 + 0.8)
    css = f"""
    #root {{ text-align:center; }}
    #ab-scrim {{ position:absolute; left:0; right:0; top:760px; height:1160px;
      background:linear-gradient(0deg, rgba(3,5,3,.95) 0%, rgba(3,5,3,.8) 55%, rgba(3,5,3,0) 100%); }}
    #ab-kick {{ position:absolute; left:0; right:0; top:900px; font-family:Inter; font-weight:900; font-size:30px; letter-spacing:.22em; color:{VERDE}; }}
    #ab-l1 {{ position:absolute; left:0; right:0; top:950px; font-family:"Archivo Black"; font-size:{120 if len(ab.get('linha1', '')) <= 10 else 92}px; line-height:1; }}
    #ab-l2 {{ position:absolute; left:0; right:0; top:1090px; font-family:"Archivo Black"; font-size:{66 if len(ab.get('linha2', '')) <= 22 else 54}px; line-height:1; }}
    #root .v {{ color:{VERDE}; text-shadow:{GLOW_V}; display:inline-block; }}
"""
    html = (f'<div id="ab-scrim"></div><div id="ab-kick">{_esc(ab.get("kicker", ""))}</div>'
            f'<div id="ab-l1">{_destaca(ab.get("linha1", ""), ab.get("destaques"))}</div>'
            f'<div id="ab-l2">{_destaca(ab.get("linha2", ""), ab.get("destaques"))}</div>')
    js = ['tl.fromTo("#ab-scrim",{opacity:0},{opacity:1,duration:0.3},0);',
          'tl.fromTo("#ab-kick",{opacity:0,y:-20,scale:1.3},{opacity:1,y:0,scale:1,duration:0.5,ease:"expo.out"},0.05);',
          f'tl.fromTo("#ab-l1",{{opacity:0,scale:1.4,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.35,ease:"expo.out"}},{r(t1)});',
          f'tl.fromTo("#ab-l2",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.35,ease:"power3.out"}},{r(t2)});']
    return cena("abertura", html, js, css)


# ------------------------------------------------------------------ contador "N MUDANÇAS"
def cena_contador(ct, total, A, ini, fim):
    d = fim - ini
    t_txt = (A.t(ct["em"], ini, fim) - ini) if ct.get("em") else 0.35
    dots = "".join(f'<div class="dot" id="ct-d{k + 1}"></div>' for k in range(total))
    css = f"""
    #root {{ text-align:center; }}
    #ct-num {{ position:absolute; left:0; right:0; top:430px; font-family:"Archivo Black"; font-size:560px; line-height:1;
      background:linear-gradient(180deg, #ffffff 0%, #b8ffc4 40%, #1fae3a 100%); -webkit-background-clip:text; background-clip:text; color:transparent;
      filter:drop-shadow(0 0 40px rgba(57,255,90,.55)); }}
    #ct-txt {{ position:absolute; left:0; right:0; top:1010px; font-family:"Archivo Black"; font-size:96px; letter-spacing:.02em; }}
    #ct-dots {{ position:absolute; left:0; right:0; top:1150px; display:flex; justify-content:center; gap:26px; }}
    #root .dot {{ width:96px; height:16px; border-radius:99px; background:rgba(57,255,90,.25); }}
"""
    html = f'<div id="ct-num">{total}</div><div id="ct-txt">{_esc(ct.get("texto", "MUDANÇAS"))}</div><div id="ct-dots">{dots}</div>'
    js = ['tl.fromTo("#ct-num",{opacity:0,scale:0.55,filter:"blur(18px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:0.45,ease:"expo.out"},0.02);',
          f'tl.fromTo("#ct-txt",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.3,ease:"power3.out"}},{r(max(0.1, t_txt - 0.1))});',
          f'tl.fromTo("#ct-dots .dot",{{scaleX:0}},{{scaleX:1,duration:0.25,stagger:0.06,ease:"power3.out"}},{r(max(0.15, t_txt))});',
          f'tl.to("#ct-d1",{{background:"{VERDE}",boxShadow:"0 0 24px rgba(57,255,90,.8)",duration:0.15}},{r(max(0.3, d - 0.45))});',
          f'tl.to(["#ct-num","#ct-txt","#ct-dots"],{{opacity:0,y:-120,scale:0.8,duration:0.32,ease:"power3.in"}},{r(max(0.4, d - 0.34))});']
    return cena("contador", html, js, css)


def _saida(ids, dur):
    return f'tl.to([{",".join(chr(34) + i + chr(34) for i in ids)}],{{opacity:0,y:-60,duration:0.25,ease:"power3.in"}},{r(dur - 0.25)});'


# ------------------------------------------------------------------ bloco "lista": antes × agora com contador
def cena_lista(cid, n, total, b, A, ini, fim):
    T = lambda a: r(A.t(a, ini, fim) - ini)  # noqa: E731
    p, dur = cid, fim - ini
    antes = b.get("antes", {}).get("itens", [])
    novos = b.get("agora", {}).get("novos", [])
    n0, n1 = len(antes), len(antes) + len(novos)
    nums = "".join(f'<div class="num" id="{p}-num{v}">{v}</div>' for v in range(n0, n1 + 1))
    pa = "".join(f'<div class="pill pa" id="{p}-a{k}">{_esc(x[0])}</div>' for k, x in enumerate(antes))
    pb = "".join(f'<div class="pill pa pb">{_esc(x[0])}</div>' for x in antes)
    pn = "".join(f'<div class="pill pn" id="{p}-n{k}">{_esc(x[0])}</div>' for k, x in enumerate(novos))
    css = f"""
    #{p}-panel {{ left:100px; top:390px; width:880px; height:310px; }}
    #{p}-lab {{ position:absolute; left:40px; top:26px; }}
    #{p}-nums {{ position:absolute; left:36px; top:64px; width:220px; height:170px; }}
    #root .num {{ position:absolute; left:0; top:0; font-family:"Archivo Black"; font-size:150px; line-height:1; opacity:0; text-shadow:{GLOW_V}; }}
    #{p}-up {{ position:absolute; left:160px; top:100px; font-family:"Archivo Black"; font-size:64px; color:{VERDE}; }}
    #{p}-chart {{ position:absolute; left:0; top:0; }}
    #{p}-mais {{ position:absolute; right:130px; top:420px; font-family:"Archivo Black"; font-size:44px; color:#031a07; background:{VERDE};
      padding:6px 20px; border-radius:14px; box-shadow:0 0 30px rgba(57,255,90,.7); }}
    #root .card {{ top:730px; width:420px; height:480px; padding:22px 22px; }}
    #{p}-ca {{ left:100px; transform-origin:50% 0%; }} #{p}-cb {{ left:560px; }}
    #root .hd {{ font-family:"Archivo Black"; font-size:40px; margin-bottom:12px; }}
    #{p}-ca .hd {{ color:#ff8a93; }} #{p}-cb .hd {{ color:{VERDE}; }}
    #root .pill {{ font-family:Inter; font-weight:900; font-size:28px; padding:7px 14px; border-radius:999px; margin-bottom:9px; display:block; text-align:center; }}
    #root .pa {{ background:rgba(255,255,255,.1); border:1.5px solid rgba(255,255,255,.25); }}
    #root .pn {{ background:{VERDE}; color:#031a07; box-shadow:0 0 22px rgba(57,255,90,.55); }}
"""
    html = f"""{topo(n, total, b["titulo"], p)}
    <div class="glass v" id="{p}-panel">
      <div class="grid"></div>
      <svg id="{p}-chart" width="880" height="310" viewBox="0 0 900 420" preserveAspectRatio="none">
        <defs><linearGradient id="{p}-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VERDE}" stop-opacity=".45"/><stop offset="1" stop-color="{VERDE}" stop-opacity="0"/></linearGradient></defs>
        <path id="{p}-fill" d="M40 360 C 300 360, 420 330, 560 220 S 760 80, 860 70 L 860 420 L 40 420 Z" fill="url(#{p}-g)"/>
        <path id="{p}-line" d="M40 360 C 300 360, 420 330, 560 220 S 760 80, 860 70" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round" stroke-dasharray="1000" stroke-dashoffset="1000"/>
        <circle id="{p}-dot" cx="860" cy="70" r="14" fill="#ffffff"/>
      </svg>
      <div class="lab" id="{p}-lab">{_esc(b.get("rotulo", "ITENS"))}</div>
      <div id="{p}-nums">{nums}</div>
      <div id="{p}-up">▲</div>
    </div>
    <div id="{p}-mais">+{len(novos)}</div>
    <div class="glass r card" id="{p}-ca"><div class="hd">{_esc(b.get("antes", {}).get("titulo", "ANTES"))}</div>{pa}</div>
    <div class="glass v card" id="{p}-cb"><div class="hd">{_esc(b.get("agora", {}).get("titulo", "AGORA"))}</div>{pb}{pn}</div>"""
    t_curva = T(b["curva_em"]) if b.get("curva_em") else 0.6
    t_ca = T(antes[0][1]) - 0.3 if antes else 0.4
    t_cb = T(b["agora"]["em"]) if b.get("agora", {}).get("em") else (T(novos[0][1]) - 0.4 if novos else 0.8)
    js = [f'tl.fromTo("#{p}-top",{{opacity:0,y:-30}},{{opacity:1,y:0,duration:0.4,ease:"expo.out"}},0);',
          f'tl.fromTo("#{p}-panel",{{opacity:0,y:60,scale:0.94}},{{opacity:1,y:0,scale:1,duration:0.55,ease:"expo.out"}},0.08);',
          f'tl.set("#{p}-num{n0}",{{opacity:1}},0);',
          f'tl.fromTo("#{p}-line",{{strokeDashoffset:1000}},{{strokeDashoffset:0,duration:0.9,ease:"power2.inOut"}},{r(t_curva - 0.1)});',
          f'tl.fromTo("#{p}-dot",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:0.25,ease:"back.out(2)"}},{r(t_curva + 0.75)});',
          f'tl.fromTo("#{p}-fill",{{opacity:0}},{{opacity:1,duration:0.6}},{r(t_curva + 0.3)});',
          f'tl.fromTo("#{p}-up",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.3,ease:"back.out(2)"}},{r(t_curva)});',
          f'tl.fromTo("#{p}-ca",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.45,ease:"expo.out"}},{r(max(0.2, t_ca))});']
    for k, (_, a) in enumerate(antes):
        js.append(f'tl.fromTo("#{p}-a{k}",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(1.8)"}},{T(a)});')
    js += [f'tl.fromTo("#{p}-cb",{{opacity:0,x:60}},{{opacity:1,x:0,duration:0.45,ease:"expo.out"}},{r(t_cb - 0.1)});',
           f'tl.to("#{p}-ca",{{opacity:0.45,scale:0.96,duration:0.4}},{r(t_cb)});',
           f'tl.fromTo("#{p}-cb .pb",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.25,stagger:0.08,ease:"power3.out"}},{r(t_cb + 0.15)});']
    for k, (_, a) in enumerate(novos):
        ts = T(a)
        js += [f'tl.fromTo("#{p}-n{k}",{{opacity:0,scale:0.5,x:40}},{{opacity:1,scale:1,x:0,duration:0.32,ease:"back.out(2)"}},{ts});',
               f'tl.set("#{p}-num{n0 + k}",{{opacity:0}},{ts});',
               f'tl.fromTo("#{p}-num{n0 + k + 1}",{{opacity:0,y:40,scale:1.2}},{{opacity:1,y:0,scale:1,duration:0.22,ease:"back.out(2.4)"}},{ts});']
    if novos:
        js.append(f'tl.fromTo("#{p}-mais",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2.2)"}},{r(T(novos[-1][1]) + 0.2)});')
    js.append(_saida([f"#{p}-top", f"#{p}-panel", f"#{p}-ca", f"#{p}-cb", f"#{p}-mais"], dur))
    sons = [("rise.wav", t_curva - 0.1, 1.2, 0.3)] + [("pop.wav", T(a), 0.25, 0.4) for _, a in antes + novos]
    return cena(cid, html, js, css), sons


# ------------------------------------------------------------------ bloco "numeros": valores antes → agora
def cena_numeros(cid, n, total, b, A, ini, fim):
    T = lambda a: r(A.t(a, ini, fim) - ini)  # noqa: E731
    p, dur = cid, fim - ini
    cards = b["cartoes"]
    xs = [100, 560] if len(cards) == 2 else [330]
    css = f"""
    #{p}-era {{ position:absolute; left:0; right:0; top:385px; text-align:center; }}
    #{p}-era span {{ position:absolute; left:0; right:0; font-family:"Archivo Black"; font-size:44px; letter-spacing:.06em; }}
    #{p}-e1 {{ color:#ff8a93; }} #{p}-e2 {{ color:{VERDE}; opacity:0; text-shadow:{GLOW_V}; }}
    #root .nc {{ top:460px; width:420px; height:300px; }}
    #root .cin {{ position:absolute; left:30px; top:26px; right:30px; }}
    #root .vals {{ position:absolute; left:30px; top:96px; width:360px; height:170px; }}
    #root .vals .big {{ position:absolute; left:0; top:0; font-size:150px; }}
    #root .vnovo {{ color:{VERDE}; opacity:0; text-shadow:{GLOW_V}; }}
    #root .rf {{ position:absolute; inset:0; background:radial-gradient(circle, rgba(255,45,61,.75), rgba(255,45,61,0) 70%); opacity:0; }}
    #{p}-selo {{ position:absolute; left:0; right:0; top:800px; text-align:center; }}
    #{p}-selo .pillv {{ font-family:"Archivo Black"; font-size:48px; padding:12px 34px; }}
    #{p}-bal {{ position:absolute; left:140px; top:925px; width:800px; height:260px; }}
    #{p}-post {{ position:absolute; left:392px; top:40px; width:16px; height:205px; border-radius:8px; background:linear-gradient(180deg,#ffffff,#8a9a8c); }}
    #{p}-base {{ position:absolute; left:300px; top:236px; width:200px; height:20px; border-radius:10px; background:#cfd8d0; }}
    #{p}-beam {{ position:absolute; left:40px; top:40px; width:720px; height:14px; border-radius:7px; background:#ffffff; box-shadow:0 0 18px rgba(255,255,255,.45); transform-origin:50% 50%; }}
    #root .pan {{ position:absolute; top:7px; width:290px; transform-origin:50% 0%; text-align:center; }}
    #{p}-pl {{ left:-145px; }} #{p}-pr {{ left:575px; }}
    #root .pan .fio {{ width:3px; height:56px; margin:0 auto; background:rgba(255,255,255,.7); }}
    #root .pan .prato {{ font-family:"Archivo Black"; font-size:30px; padding:16px 0; border-radius:0 0 120px 120px; }}
    #{p}-pl .prato {{ background:{VERDE}; color:#031a07; box-shadow:0 0 34px rgba(57,255,90,.7); }}
    #{p}-pr .prato {{ background:rgba(255,255,255,.16); border:2px solid rgba(255,255,255,.35); }}
"""
    partes = [topo(n, total, b["titulo"], p),
              f'<div id="{p}-era"><span id="{p}-e1">{_esc(b.get("era_antes", "ANTES"))}</span><span id="{p}-e2">{_esc(b.get("era_agora", "AGORA"))}</span></div>']
    def fs(v):  # valores longos ("3.030") encolhem; com espaço ("QUASE TODAS") quebram em 2 linhas
        v = str(v)
        duas = " " in v and len(v) > 6
        n = max(len(x) for x in v.split()) if duas else len(v)
        px = min(80 if duas else 150, int(330 / (0.72 * max(1, n))))
        return f' style="font-size:{px}px{"; line-height:1.02" if duas else ""}"'
    for k, c in enumerate(cards):
        novo = f'<div class="big vnovo" id="{p}-v{k}n"{fs(c["agora"])}>{_esc(c["agora"])}</div>' if c.get("agora") and c["agora"] != c["antes"] else ""
        partes.append(f'<div class="glass nc" id="{p}-c{k}" style="left:{xs[k]}px"><div class="grid"></div><div class="rf" id="{p}-rf{k}"></div>'
                      f'<div class="cin lab">{_esc(c["rotulo"])}</div><div class="vals"><div class="big" id="{p}-v{k}"{fs(c["antes"])}>{_esc(c["antes"])}</div>{novo}</div></div>')
    selo, bal = b.get("selo"), b.get("balanca")
    if selo:
        partes.append(f'<div id="{p}-selo"><span class="pillv">{_esc(selo["texto"])}</span></div>')
    if bal:
        partes.append(f'<div id="{p}-bal"><div id="{p}-post"></div><div id="{p}-base"></div><div id="{p}-beam" data-layout-allow-overflow>'
                      f'<div class="pan" id="{p}-pl"><div class="fio"></div><div class="prato">{_esc(bal["mais"])}</div></div>'
                      f'<div class="pan" id="{p}-pr"><div class="fio"></div><div class="prato">{_esc(bal["menos"])}</div></div></div></div>')
    t_era = T(b["era_em"]) if b.get("era_em") else 0.2
    t_troca = T(b["troca_em"]) if b.get("troca_em") else dur * 0.5
    js = [f'tl.fromTo("#{p}-top",{{opacity:0,y:-30}},{{opacity:1,y:0,duration:0.4,ease:"expo.out"}},0);',
          f'tl.fromTo("#{p}-e1",{{opacity:0}},{{opacity:1,duration:0.3}},{t_era});']
    sons = []
    for k, c in enumerate(cards):
        tc = T(c["em"]) - 0.05 if c.get("em") else 0.3 + 0.4 * k
        tv = T(c["valor_em"]) if c.get("valor_em") else tc + 0.4
        js += [f'tl.fromTo("#{p}-c{k}",{{opacity:0,y:60,scale:0.9}},{{opacity:1,y:0,scale:1,duration:0.45,ease:"expo.out"}},{r(max(0.1, tc))});',
               f'tl.fromTo("#{p}-v{k}",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.25,ease:"back.out(2)"}},{tv});']
        sons.append(("count.wav", tv, 0.5, 0.4))
    js += [f'tl.to("#{p}-e1",{{opacity:0,y:-20,duration:0.2}},{t_troca});',
           f'tl.fromTo("#{p}-e2",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.25,ease:"power3.out"}},{t_troca});']
    for k, c in enumerate(cards):
        if c.get("agora") and c["agora"] != c["antes"]:
            tm = T(c["muda_em"]) if c.get("muda_em") else t_troca + 0.2
            js += [f'tl.fromTo("#{p}-rf{k}",{{opacity:0}},{{opacity:1,duration:0.08,yoyo:true,repeat:1}},{r(tm - 0.05)});',
                   f'tl.to("#{p}-v{k}",{{opacity:0,y:80,rotation:-12,color:"{VERMELHO}",duration:0.3,ease:"power2.in"}},{tm});',
                   f'tl.fromTo("#{p}-v{k}n",{{opacity:0,y:-60}},{{opacity:1,y:0,duration:0.3,ease:"back.out(2)"}},{r(tm + 0.25)});']
            sons.append(("snap.wav", tm, 0.4, 0.5))
        else:
            js.append(f'tl.to("#{p}-v{k}",{{color:"{VERDE}",duration:0.2}},{r(t_troca + 0.3)});')
        js.append(f'tl.to("#{p}-c{k}",{{borderColor:"rgba(57,255,90,.55)",boxShadow:"0 0 50px rgba(57,255,90,.3)",duration:0.3}},{r(t_troca + 0.3)});')
    ids = [f"#{p}-top", f"#{p}-era"] + [f"#{p}-c{k}" for k in range(len(cards))]
    if selo:
        ts = T(selo["em"]) if selo.get("em") else t_troca + 0.8
        js.append(f'tl.fromTo("#{p}-selo",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2.2)"}},{ts});')
        sons.append(("pop.wav", ts, 0.25, 0.45))
        ids.append(f"#{p}-selo")
    if bal:
        tb = T(bal["em"]) - 0.1 if bal.get("em") else t_troca + 1.4
        tp = T(bal["pende_em"]) if bal.get("pende_em") else tb + 0.8
        js += [f'tl.fromTo("#{p}-bal",{{opacity:0,y:60}},{{opacity:1,y:0,duration:0.45,ease:"expo.out"}},{r(tb)});',
               f'tl.fromTo("#{p}-beam",{{rotation:0}},{{rotation:-8,duration:0.9,ease:"elastic.out(1,0.5)"}},{tp});',
               f'tl.fromTo(["#{p}-pl","#{p}-pr"],{{rotation:0}},{{rotation:8,duration:0.9,ease:"elastic.out(1,0.5)"}},{tp});']
        sons.append(("rise.wav", tp - 0.2, 1.0, 0.3))
        ids.append(f"#{p}-bal")
    js.append(_saida(ids, dur))
    return cena(cid, "\n    ".join(partes), js, css), sons


# ------------------------------------------------------------------ bloco "divide": um cartão que se parte em dois
DOC = ('<svg width="96" height="120" viewBox="0 0 96 120"><rect x="6" y="6" width="84" height="108" rx="12" fill="none" stroke="#fff" stroke-width="6"/>'
       '<path d="M22 34h52M22 52h52M22 70h40M22 88h30" stroke="#fff" stroke-width="6" stroke-linecap="round"/></svg>')


def cena_divide(cid, n, total, b, A, ini, fim):
    T = lambda a: r(A.t(a, ini, fim) - ini)  # noqa: E731
    p, dur = cid, fim - ini
    an, esq, dir_ = b["antes"], b["esquerda"], b["direita"]
    card = (f'<div class="grid"></div><div class="in"><div class="lab">{_esc(an.get("rotulo", "ANTES"))}</div>{DOC}'
            f'<div class="big tt3">{_esc(an["titulo"])}</div>' + (f'<span class="pillw pa">{_esc(an["pilula"])}</span>' if an.get("pilula") else "") + "</div>")

    def coluna(c, k, verde):
        itens = "".join(f'<span class="{"pillv" if verde else "pillw"}" id="{p}-i{k}{j}">{_esc(x[0])}</span>' for j, x in enumerate(c.get("itens", [])))
        return (f'<div class="glass{" v" if verde else ""} colc" id="{p}-col{k}" style="left:{100 if k == 0 else 560}px"><div class="grid"></div><div class="col">'
                f'<div class="tag">{_esc(c.get("tag", ""))}</div><div class="big" id="{p}-t{k}">{_esc(c["titulo"])}</div>{itens}</div></div>')
    css = f"""
    #root .half {{ left:190px; top:420px; width:700px; height:380px; }}
    #{p}-hl {{ clip-path:inset(0 50% 0 0); }} #{p}-hr {{ clip-path:inset(0 0 0 50%); }}
    #root .in {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:14px; }}
    #root .tt3 {{ font-size:84px; }}
    #{p}-frase {{ position:absolute; left:0; right:0; top:440px; text-align:center; font-family:"Archivo Black"; font-size:56px; color:{VERDE}; text-shadow:{GLOW_V}; }}
    #{p}-lines {{ position:absolute; left:0; top:520px; }}
    #root .colc {{ top:660px; width:420px; height:400px; }}
    #root .col {{ position:absolute; inset:0; padding:30px 24px; display:flex; flex-direction:column; align-items:center; gap:18px; text-align:center; }}
    #root .col .big {{ font-size:52px; line-height:1.02; }}
    #{p}-col1 .big {{ color:{VERDE}; text-shadow:{GLOW_V}; }}
    #root .col .tag {{ font-family:Inter; font-weight:700; font-size:28px; letter-spacing:.12em; color:rgba(244,255,246,.7); }}
"""
    html = f"""{topo(n, total, b["titulo"], p)}
    <div class="glass half" id="{p}-hl">{card}</div>
    <div class="glass half" id="{p}-hr">{card}</div>
    <div id="{p}-frase">{_esc(b.get("frase", ""))}</div>
    <svg id="{p}-lines" width="1080" height="140" viewBox="0 0 1080 140">
      <path id="{p}-l1" d="M540 20 C 540 80, 310 60, 310 120" fill="none" stroke="#ffffff" stroke-width="5" stroke-dasharray="400" stroke-dashoffset="400"/>
      <path id="{p}-l2" d="M540 20 C 540 80, 770 60, 770 120" fill="none" stroke="{VERDE}" stroke-width="5" stroke-dasharray="400" stroke-dashoffset="400"/>
    </svg>
    {coluna(esq, 0, False)}
    {coluna(dir_, 1, True)}"""
    t_div = T(b["divide_em"]) if b.get("divide_em") else dur * 0.35
    js = [f'tl.fromTo("#{p}-top",{{opacity:0,y:-30}},{{opacity:1,y:0,duration:0.4,ease:"expo.out"}},0);',
          f'tl.fromTo(["#{p}-hl","#{p}-hr"],{{opacity:0,scale:0.9,y:50}},{{opacity:1,scale:1,y:0,duration:0.5,ease:"expo.out"}},0.05);']
    sons = [("snap.wav", t_div, 0.4, 0.55), ("whoosh.wav", t_div + 0.05, 0.8, 0.35)]
    if an.get("pilula"):
        tp = T(an["pilula_em"]) if an.get("pilula_em") else 0.8
        js.append(f'tl.fromTo("#{p}-hl .pa, #{p}-hr .pa",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{tp});')
    js += [f'tl.to("#{p}-hl",{{x:-320,y:80,rotation:-16,opacity:0,duration:0.45,ease:"power3.in"}},{t_div});',
           f'tl.to("#{p}-hr",{{x:320,y:80,rotation:16,opacity:0,duration:0.45,ease:"power3.in"}},{t_div});',
           f'tl.fromTo("#{p}-frase",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:0.3,ease:"expo.out"}},{r(t_div + 0.5)});',
           f'tl.to(["#{p}-l1","#{p}-l2"],{{strokeDashoffset:0,duration:0.5,ease:"power2.out"}},{r(t_div + 0.8)});']
    for k, c in enumerate((esq, dir_)):
        tc = T(c["em"]) if c.get("em") else t_div + 1.2 + 2 * k
        js += [f'tl.fromTo("#{p}-col{k}",{{opacity:0,y:60}},{{opacity:1,y:0,duration:0.45,ease:"expo.out"}},{r(tc - 0.15)});',
               f'tl.fromTo("#{p}-t{k}",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{tc});']
        sons.append(("pop.wav", tc, 0.25, 0.4))
        for j, x in enumerate(c.get("itens", [])):
            ti = T(x[1]) if len(x) > 1 and x[1] else tc + 0.4 * (j + 1)
            js.append(f'tl.fromTo("#{p}-i{k}{j}",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{ti});')
            sons.append(("pop.wav", ti, 0.25, 0.4))
    js.append(f'tl.to(["#{p}-top","#{p}-frase","#{p}-lines","#{p}-col0","#{p}-col1"],{{opacity:0,scale:1.08,duration:0.22,ease:"power3.in"}},{r(dur - 0.22)});')
    return cena(cid, html, js, css), sons


# ------------------------------------------------------------------ fecho (câmera)
def cena_fecho(fe, A, ini, fim):
    t = r(A.t(fe["chip_em"], ini) - ini) if fe.get("chip_em") else 0.3
    css = f"""
    #fe-chip {{ position:absolute; left:0; right:0; top:1080px; text-align:center; }}
    #fe-chip span {{ font-family:"Archivo Black"; font-size:58px; background:{VERDE}; color:#031a07; padding:10px 30px; border-radius:18px; box-shadow:0 0 36px rgba(57,255,90,.7); }}
"""
    html = f'<div id="fe-chip"><span>{_esc(fe.get("chip", ""))}</span></div>' if fe.get("chip") else ""
    js = [f'tl.fromTo("#fe-chip",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2.2)"}},{t});'] if fe.get("chip") else []
    return cena("fecho", html, js, css), ([("pop.wav", ini + t, 0.25, 0.4)] if fe.get("chip") else [])


# ------------------------------------------------------------------ raiz
def raiz(cenas, sons, dur, cam1_fim, fecho_ini, t_brilho, t_punch, com_camera):
    hosts = "\n".join(
        f'      <div id="h-{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{r(a)}" data-duration="{r(b - a)}" data-track-index="{k + 2}" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:4"></div>'
        for k, (cid, a, b) in enumerate(cenas))
    audios = "\n".join(
        f'      <audio id="sfx{k}" class="clip" src="assets/sfx/{arq}" data-start="{r(ts)}" data-duration="{r(dd)}" data-track-index="{20 + k}" data-volume="{vol}"></audio>'
        for k, (arq, ts, dd, vol) in enumerate(sons))
    js = []
    if com_camera:
        js.append('tl.set("#camwrap",{opacity:1},0);')
        if cam1_fim > 0:
            js += [f'tl.fromTo("#camzoom",{{scale:1.0}},{{scale:1.07,duration:{r(cam1_fim)},ease:"none"}},0);',
                   f'tl.set("#camwrap",{{opacity:0}},{r(cam1_fim)});',
                   f'tl.fromTo("#flash",{{opacity:0}},{{opacity:0.85,duration:0.07}},{r(cam1_fim - 0.05)});',
                   f'tl.to("#flash",{{opacity:0,duration:0.35,ease:"power2.out"}},{r(cam1_fim + 0.02)});']
        else:
            js.append('tl.set("#camwrap",{opacity:0},0);')
        if fecho_ini < dur:
            js += [f'tl.set("#camwrap",{{opacity:1}},{r(fecho_ini)});',
                   f'tl.set("#camzoom",{{scale:1.12}},{r(fecho_ini)});',
                   f'tl.to("#camzoom",{{scale:1.0,duration:0.35,ease:"expo.out"}},{r(fecho_ini)});',
                   f'tl.to("#flash",{{opacity:0.7,duration:0.06}},{r(fecho_ini - 0.05)});',
                   f'tl.to("#flash",{{opacity:0,duration:0.3,ease:"power2.out"}},{r(fecho_ini + 0.02)});']
            if t_punch:
                js.append(f'tl.to("#camzoom",{{scale:1.1,duration:0.14,ease:"power3.out"}},{r(t_punch - 0.03)});')
    if t_brilho:
        js.append(f'tl.to("#glowV",{{opacity:1,scale:1.25,duration:0.8,ease:"power2.out"}},{r(t_brilho)});')
    js += [f'tl.fromTo("#glowV",{{x:0,y:0}},{{x:-80,y:60,duration:{r(dur)},ease:"none"}},0);',
           f'tl.fromTo("#glowR",{{x:0,y:0}},{{x:90,y:-50,duration:{r(dur)},ease:"none"}},0);']
    video = (f'''      <div id="camwrap" style="z-index:2"><div id="camzoom" data-layout-allow-overflow>
        <video id="cam" class="clip" src="assets/base.mp4" data-start="0" data-duration="{r(dur)}" data-track-index="0" muted playsinline></video>
        <div id="camscrim"></div>
      </div></div>''' if com_camera else "")
    return f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:{FUNDO}; }}
      #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:{FUNDO}; }}
      #glowV {{ position:absolute; left:420px; top:-420px; width:1100px; height:1100px; border-radius:50%; opacity:.75;
        background:radial-gradient(circle, rgba(57,255,90,.55) 0%, rgba(57,255,90,.12) 40%, rgba(57,255,90,0) 68%); }}
      #glowR {{ position:absolute; left:-520px; top:1150px; width:1200px; height:1200px; border-radius:50%; opacity:.8;
        background:radial-gradient(circle, rgba(255,45,61,.5) 0%, rgba(255,45,61,.1) 42%, rgba(255,45,61,0) 68%); }}
      #grade {{ position:absolute; inset:0; opacity:.06;
        background-image:linear-gradient(rgba(255,255,255,.9) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.9) 1px, transparent 1px);
        background-size:72px 72px; }}
      #camwrap {{ position:absolute; inset:0; overflow:hidden; opacity:0; }}
      #camzoom {{ position:absolute; inset:0; transform-origin:50% 22%; }}
      #cam {{ position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; object-position:50% 50%; }}
      #camscrim {{ position:absolute; left:0; right:0; bottom:0; height:700px; background:linear-gradient(0deg, rgba(3,5,3,.85), rgba(3,5,3,0)); }}
      #flash {{ position:absolute; inset:0; background:radial-gradient(circle at 50% 45%, #eaffee 0%, {VERDE} 45%, #0b3d14 100%); opacity:0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{r(dur)}" data-width="1080" data-height="1920">
      <div id="glowV" data-layout-ignore></div>
      <div id="glowR" data-layout-ignore></div>
      <div id="grade" data-layout-ignore></div>
{video}
      <audio id="voz" class="clip" src="assets/voz.m4a" data-start="0" data-duration="{r(dur)}" data-track-index="1" data-volume="1"></audio>
{hosts}
      <div id="h-legendas" data-composition-id="legendas" data-composition-src="compositions/legendas.html" data-start="0" data-duration="{r(dur)}" data-track-index="12" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:6"></div>
      <div id="flash" data-layout-ignore style="z-index:7"></div>
{audios}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join(js)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


def gerar(props, corte, com_sfx=True):
    """Devolve {caminho relativo: conteúdo} do projeto HyperFrames."""
    erros = validar(props, corte)
    if erros:
        raise ValueError("; ".join(erros))
    return _gerar(props, corte, com_sfx)


def _gerar(props, corte, com_sfx):
    cenas, ws, A = plano(props, corte)
    dur = corte["duracao"]
    tr = corte["trechos"]
    total = len(props["blocos"])
    cam1_fim = tr[0]["corte_fim"] if props.get("abertura") else 0.0
    fecho_ini = tr[-1]["corte_ini"] if props.get("fecho") else dur
    arquivos, sons = {}, []
    faixa = dict((c, (a, b)) for c, a, b in cenas)
    if props.get("abertura"):
        arquivos["compositions/abertura.html"] = cena_abertura(props["abertura"], A, cam1_fim)
        sons.append(("whoosh.wav", cam1_fim - 0.18, 0.8, 0.55))
    if props.get("contador"):
        a, b = faixa["contador"]
        arquivos["compositions/contador.html"] = cena_contador(props["contador"], total, A, a, b)
        sons.append(("count.wav", a + 0.02, 0.6, 0.45))
    feitores = {"lista": cena_lista, "numeros": cena_numeros, "divide": cena_divide}
    t_brilho = None
    for k, bl in enumerate(props["blocos"]):
        cid = f"b{k + 1}"
        a, b = faixa[cid]
        html, s = feitores[bl["tipo"]](cid, k + 1, total, bl, A, a, b)
        arquivos[f"compositions/{cid}.html"] = html
        sons += [(arq, a + t, d, v) for arq, t, d, v in s]
        if k + 1 < total or props.get("fecho"):
            sons.append(("whoosh.wav", b - 0.3, 0.8, 0.4))
        if bl["tipo"] == "lista" and bl.get("curva_em") and t_brilho is None:
            t_brilho = A.t(bl["curva_em"], a, b)
    t_punch = None
    if props.get("fecho"):
        html, s = cena_fecho(props["fecho"], A, fecho_ini, dur)
        arquivos["compositions/fecho.html"] = html
        sons += s
        if props["fecho"].get("punch_em"):
            t_punch = A.t(props["fecho"]["punch_em"], fecho_ini)
    arquivos["compositions/legendas.html"] = cena_legenda(ws, dur, props.get("legenda", {}).get("enfase"), 1240,
                                                         [t["corte_ini"] for t in tr[1:]])
    com_camera = any(t[2] == "camera" for t in props["trechos"])
    arquivos["index.html"] = raiz(cenas, sons if com_sfx else [], dur, cam1_fim, fecho_ini, t_brilho, t_punch, com_camera)
    return arquivos
