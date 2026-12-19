# Arsenal de falas do Thállius: legendas automáticas do canal (E:/render/busca-canal/*.vtt) viram palavras com tempo,
# e dá pra buscar por regex com contexto e link do YouTube no segundo exato.
#   python arsenal.py indexar                 -> converte os .vtt novos em json/
#   python arsenal.py buscar "regex" [ctx]    -> lista ocorrências (id, título, mm:ss, link, contexto)
import re, json, sys, os, glob
BASE = os.environ.get("ARSENAL_BASE", "E:/render/busca-canal"); JD = os.path.join(BASE, "json"); os.makedirs(JD, exist_ok=True)
CANAL = os.environ.get("ARSENAL_CANAL") or next((p for p in (os.path.join(BASE, "canal.txt"), "E:/render/pov-conselho/fontes/subs/canal.txt") if os.path.exists(p)), os.path.join(BASE, "canal.txt"))
def ts(h): h, m, s = h.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
def vtt2words(p):
    out, last = [], -1
    for line in open(p, encoding="utf-8"):
        if "<c>" not in line: continue
        m0 = re.match(r"^([^<]+)<(\d\d:\d\d:\d\d\.\d+)>", line)
        if not m0: continue
        t1 = ts(m0.group(2)); out.append([round(max(t1 - 0.3, last), 2), m0.group(1).strip()])
        for t, w in re.findall(r"<(\d\d:\d\d:\d\d\.\d+)><c>\s*([^<]+)</c>", line): out.append([round(ts(t), 2), w.strip()])
        last = out[-1][0]
    return out
def titulos():
    d = {}
    for l in open(CANAL, encoding="utf-8", errors="replace"):
        p = [x.strip() for x in l.split("|")]
        if len(p) >= 3: d[p[1]] = (p[0], p[2])
    return d
def indexar():
    n = 0
    for p in glob.glob(os.path.join(BASE, "*.vtt")):
        vid = os.path.basename(p).split(".")[0]; j = os.path.join(JD, vid + ".json")
        if os.path.exists(j) and ".pt-orig." not in p: continue
        if os.path.exists(j) and os.path.getmtime(j) > os.path.getmtime(p): continue
        w = vtt2words(p)
        if w: json.dump(w, open(j, "w", encoding="utf-8"), ensure_ascii=False); n += 1
    print("indexados", n, "total", len(glob.glob(os.path.join(JD, "*.json"))))
def buscar(rx, ctx=14):
    R = re.compile(rx, re.I); T = titulos(); tot = 0
    for j in sorted(glob.glob(os.path.join(JD, "*.json"))):
        vid = os.path.basename(j)[:-5]; ws = json.load(open(j, encoding="utf-8")); last = -999
        texto = [w for _, w in ws]
        for i in range(len(ws)):
            janela = " ".join(texto[i:i + 4])
            if R.search(texto[i]):
                if i - last < ctx * 2: continue
                last = i; t = ws[i][0]; tipo, tit = T.get(vid, ("?", "?"))
                if tot == 0 or True:
                    print(f"[{tipo}] {vid} {int(t // 60):02d}:{int(t % 60):02d} https://youtu.be/{vid}?t={int(t)} | {tit[:60]}")
                    print("    " + " ".join(texto[max(0, i - ctx):i + ctx + 8]))
                tot += 1
    print("ocorrências:", tot)
if __name__ == "__main__":
    if sys.argv[1] == "indexar": indexar()
    else: buscar(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 14)
