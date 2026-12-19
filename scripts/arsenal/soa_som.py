# Busca no arsenal falas que SOAM como uma frase cantada (PANICARAOKE "pelo som").
# Cada alvo é uma grafia aportuguesada de como a frase SOA (não o texto original), ex.: "deuíner teiquisól".
# Nota = 45% fonemas + 35% vogais (o que mais se ouve no canto) + 20% consoantes, com penalidade se o nº de sílabas foge.
# uso: python soa_som.py alvos.txt [top] [--sem id1,id2]   (linhas "# rótulo" agrupam alvos de uma mesma frase)
import json, glob, os, re, sys, unicodedata, difflib
JD = os.path.join(os.environ.get("ARSENAL_BASE", "E:/render/busca-canal"), "json")
SO = set(sys.argv[sys.argv.index("--so") + 1].split(",")) if "--so" in sys.argv else None
SEM = set(sys.argv[sys.argv.index("--sem") + 1].split(",")) if "--sem" in sys.argv else set()
def fon(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z ]", "", s)
    for a, b in [("ch", "x"), ("sh", "x"), ("lh", "li"), ("nh", "ni"), ("qu", "k"), ("gu", "g"), ("ss", "s"), ("rr", "r"),
                 ("w", "u"), ("y", "i"), ("z", "s"), ("h", ""), ("th", "d"), ("ph", "f")]:
        s = s.replace(a, b)
    s = re.sub(r"c([ei])", r"s\1", s); s = s.replace("c", "k")
    s = re.sub(r"m\b", "n", s); s = re.sub(r"l\b", "u", s)                # "sol" ~ "sou", "tal" ~ "tau"
    s = re.sub(r"e\b", "i", s); s = re.sub(r"o\b", "u", s)
    s = re.sub(r"(.)\1+", r"\1", s)
    return s.replace(" ", "")
V = set("aeiou")
def vog(s): return "".join(c for c in s if c in V)
def con(s): return "".join(c for c in s if c not in V)
def silabas(s): return len(re.findall(r"[aeiou]+", s))
def nota(a, b):
    r = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    rv = difflib.SequenceMatcher(None, vog(a), vog(b), autojunk=False).ratio()
    rc = difflib.SequenceMatcher(None, con(a), con(b), autojunk=False).ratio()
    pen = abs(silabas(a) - silabas(b)) * 0.04
    return 0.45 * r + 0.35 * rv + 0.20 * rc - pen
grupos, cur = [], None
for l in open(sys.argv[1], encoding="utf-8"):
    l = l.strip()
    if not l: continue
    if l.startswith("#"): cur = (l[1:].strip(), []); grupos.append(cur); continue
    if cur is None: cur = ("alvo", []); grupos.append(cur)
    cur[1].append(fon(l))
top = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 10
res = {g: [] for g, _ in grupos}
for j in glob.glob(os.path.join(JD, "*.json")):
    vid = os.path.basename(j)[:-5]
    if vid in SEM or (SO and vid not in SO): continue
    try: ws = json.load(open(j, encoding="utf-8"))
    except Exception: continue
    P = [fon(w) for _, w in ws]
    for g, alvos in grupos:
        for fa in alvos:
            L = len(fa)
            for i in range(len(ws)):
                if not P[i]: continue
                s = ""
                for k in range(i, min(i + 10, len(ws))):
                    s += P[k]
                    if len(s) < L * .7: continue
                    if len(s) > L * 1.35: break
                    if difflib.SequenceMatcher(None, s, fa, autojunk=False).quick_ratio() < .6: continue
                    n = nota(s, fa)
                    if n >= (.5 if SO else .6): res[g].append((n, vid, ws[i][0], ws[k][0] + .5, " ".join(w for _, w in ws[i:k + 1])))
for g, _ in grupos:
    print("\n##", g); vis = set()
    for n, vid, t0, t1, txt in sorted(res[g], reverse=True):
        key = (vid, int(t0) // 3)
        if key in vis: continue
        vis.add(key); print(f"  {n:.2f} {vid} {t0:8.2f}-{t1:8.2f} | {txt}")
        if len(vis) >= top: break
