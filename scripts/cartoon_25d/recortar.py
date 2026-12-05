# Uso: python recortar.py <pasta do projeto>   kie/*.png -> kie_rec/ (corta bordas transparentes) + tamanhos.json; copia a sombra padrão.
import json, glob, os, shutil, sys
from PIL import Image
D = (sys.argv[1] if len(sys.argv) > 1 else ".").replace("\\", "/"); T = {}
os.makedirs(D + "/kie_rec", exist_ok=True)
for p in glob.glob(D + "/kie/*.png"):
    n = os.path.basename(p)[:-4]; im = Image.open(p).convert("RGBA")
    a = im.getchannel("A")
    if a.getextrema()[0] < 250:
        bb = a.point(lambda v: 255 if v > 20 else 0).getbbox(); im = im.crop(bb)
    im.save(f"{D}/kie_rec/{n}.png"); T[n] = im.size
if not os.path.exists(D + "/kie_rec/sombra.png"):   # sombra de contato: elipse marrom desfocada
    from PIL import ImageDraw, ImageFilter
    sm = Image.new("RGBA", (512, 256), (0, 0, 0, 0)); ImageDraw.Draw(sm).ellipse([60, 50, 452, 206], fill=(40, 22, 14, 170)); sm.filter(ImageFilter.GaussianBlur(28)).save(D + "/kie_rec/sombra.png")
T["sombra"] = Image.open(D + "/kie_rec/sombra.png").size
json.dump(T, open(D + "/kie_rec/tamanhos.json", "w"), indent=1); print(T)
# folha de conferência
S = Image.new("RGB", (2400, 1600), (60, 60, 60)); x = y = 0; h = 0
for n in sorted(T):
    im = Image.open(f"{D}/kie_rec/{n}.png"); im.thumbnail((560, 520))
    if x + im.width > 2400: x = 0; y += h + 10; h = 0
    S.paste(im, (x, y), im); x += im.width + 10; h = max(h, im.height)
S.save(D + "/kie_rec/_folha.jpg", quality=85)
