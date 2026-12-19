# Busca no arsenal trechos de fala que SOAM como alvos fonéticos (grafia aportuguesada).
# uso: python soa_parecido.py alvos.txt [top]
import json, glob, os, re, sys, unicodedata, difflib
JD = os.path.join(os.environ.get("ARSENAL_BASE", "E:/render/busca-canal"), "json")
def fon(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z ]", "", s)
    for a, b in [("ch", "x"), ("sh", "x"), ("lh", "li"), ("nh", "ni"), ("qu", "k"), ("gu", "g"), ("ss", "s"), ("rr", "r"),
                 ("ç", "s"), ("w", "u"), ("y", "i"), ("z", "s"), ("h", "")]:
        s = s.replace(a, b)
    s = re.sub(r"c([eiy])", r"s\1", s); s = s.replace("c", "k")
    s = re.sub(r"m\b", "n", s); s = re.sub(r"(.)\1+", r"\1", s)
    s = re.sub(r"e\b", "i", s); s = re.sub(r"o\b", "u", s)
    return s.replace(" ", "")
alvos = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip() and not l.startswith("#")]
top = int(sys.argv[2]) if len(sys.argv) > 2 else 8
A = [(a, fon(a)) for a in alvos]
res = {a: [] for a in alvos}
for j in glob.glob(os.path.join(JD, "*.json")):
    vid = os.path.basename(j)[:-5]
    try: ws = json.load(open(j, encoding="utf-8"))
    except Exception: continue
    P = [fon(w) for _, w in ws]
    for a, fa in A:
        L = len(fa); sm = difflib.SequenceMatcher(autojunk=False); sm.set_seq2(fa)
        for i in range(len(ws)):
            if not P[i] or (P[i][0] != fa[0] and P[i][0] not in "aeiou"): continue
            s = ""
            for k in range(i, min(i + 9, len(ws))):
                s += P[k]
                if len(s) < L * .75: continue
                if len(s) > L * 1.3: break
                sm.set_seq1(s); r = sm.quick_ratio()
                if r < .66: continue
                r = sm.ratio()
                if r >= .66: res[a].append((r, vid, ws[i][0], ws[k][0] + .5, " ".join(w for _, w in ws[i:k + 1])))
for a in alvos:
    print("\n##", a)
    vis = set()
    for r, vid, t0, t1, txt in sorted(res[a], reverse=True):
        key = (vid, int(t0))
        if key in vis: continue
        vis.add(key); print(f"  {r:.2f} {vid} {t0:7.2f}-{t1:7.2f} | {txt}")
        if len(vis) >= top: break
