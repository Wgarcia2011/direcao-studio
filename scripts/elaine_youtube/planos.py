"""Classifica câmera x slide x app a 4 fps -> work/planos.json e planos_runs.json.
Câmera = céu azul na faixa de cima (estúdio do apresentador original); slide = fundo escuro; app = tela clara.
Para outro cenário, ajuste o critério de 'cam' abaixo."""
import subprocess, json, sys
import numpy as np
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent))
from projeto import *  # noqa
src, out = SRC, str(W / "planos.json")
Wd,Hd=64,36
p=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-vf",f"fps=4,scale={Wd}:{Hd}","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
res=[];i=0
while True:
    b=p.stdout.read(Wd*Hd*3)
    if len(b)<Wd*Hd*3: break
    a=np.frombuffer(b,np.uint8).reshape(Hd,Wd,3).astype(float)
    sky=a[3:12,2:62]           # faixa do céu nas janelas
    blue=(sky[...,2]-sky[...,0]).mean()
    whole=a.mean()
    kind="app" if whole>=170 else ("cam" if (blue>18 and sky.mean()>90) else "slide")
    res.append({"t":i/4,"k":kind,"b":round(blue,1),"m":round(whole)}); i+=1
json.dump(res,open(out,"w"))
runs=[]
for r in res:
    if runs and runs[-1]["k"]==r["k"]: runs[-1]["e"]=r["t"]+0.25
    else: runs.append({"k":r["k"],"s":r["t"],"e":r["t"]+0.25})
# absorve rodadas < 0,75 s
ch=True
while ch:
    ch=False
    for i,u in enumerate(runs):
        if u["e"]-u["s"]<0.75 and len(runs)>1:
            j=i-1 if i>0 else i+1; v=runs[j]; v["s"]=min(v["s"],u["s"]); v["e"]=max(v["e"],u["e"]); runs.pop(i); ch=True; break
    m=[]
    for u in runs:
        if m and m[-1]["k"]==u["k"]: m[-1]["e"]=u["e"]
        else: m.append(u)
    runs=m
json.dump(runs,open(out.replace(".json","_runs.json"),"w"),indent=0)
print(" ".join(f'{u["k"][0]}{u["s"]:.2f}-{u["e"]:.2f}' for u in runs))
