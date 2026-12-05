# EXEMPLO (episódio Madalena): troque ESTILO e ITENS a cada episódio. Cenários pintados no Kie (GPT Image 2.6 economy) para "Sete demônios e um silêncio" — template CARTOON 2,5D ARTICULADO.
# Paleta da série bíblica Ore por ele. Uso: python kie_gerar.py [nomes...]
import json, os, subprocess, sys, concurrent.futures as cf
CLI = os.environ["KIE_CLI"]; OUT = os.environ.get("CARTOON_PROJETO", ".") + "/kie"; os.makedirs(OUT, exist_ok=True)   # chave só em KIE_API_KEY
ESTILO = ("modern 2D cartoon animation background art, ancient Galilee in the first century, warm parchment paper texture, "
          "limited palette: cream paper #EFE3C8, dark brown ink #1E130D outlines, sand #C9A26B, earth brown #6B3E26, deep teal lake #2F6F73, "
          "olive green #6E7A3F, small accents of golden light #F4C543, clean confident brown ink outlines, flat colors with soft painted gradients and light grain, "
          "cel shading, gentle and reverent, simple readable shapes, no people, no text, no letters, no watermark")
OBJ = "Single {d}, three-quarter front view, isolated on a fully transparent background, cartoon game prop. " + ESTILO
OBJF = "Single {d}, perfectly straight-on front view (orthographic), isolated on a fully transparent background, cartoon game prop. " + ESTILO
CENA = "Empty background for a 2D animated film, eye-level straight-on view: {d}. " + ESTILO
PANO = "Wide panoramic background for a 2D animated film, eye-level, flat horizon, the lower fifth is plain ground with no objects: {d}. " + ESTILO
ITENS = {
 "casa_noite": (CENA.format(d="inside a simple first-century stone house in Magdala at night, rough plastered stone walls, a small high window with deep blue night and stars, "
                "a wooden shelf with clay jars, a woven mat on the packed earth floor, dim and cold with deep teal shadows"), "2:3", False),
 "lago_noite": (PANO.format(d="the shore of the Sea of Galilee at dusk turning to night, calm deep teal water, dark rounded hills on the far side, "
                "a deep blue sky with the first stars and a thin moon, sandy shore in the foreground"), "21:9", False),
 "estrada_aurora": (PANO.format(d="a dirt road through gentle olive-green hills at sunrise, the Sea of Galilee shining far away, "
                "big warm golden sun just above the horizon, soft cream sky with pale clouds, sandy road in the foreground"), "21:9", False),
 "varal": (OBJF.format(d="wooden fish drying rack made of poles and ropes with rows of small dried fish hanging"), "3:2", True),
 "barco": (OBJ.format(d="small old wooden fishing boat pulled up on the sand, with a furled sail and a net"), "3:2", True),
 "oliveira": (OBJF.format(d="old twisted olive tree with silvery green leaves"), "1:1", True),
 "pedras": (OBJ.format(d="group of rounded sand-colored rocks and a few tufts of dry grass"), "3:2", True),
 "lamparina": (OBJ.format(d="small clay oil lamp with a warm glowing flame"), "1:1", True),
 "jarro": (OBJF.format(d="tall clay water jar and a small basket"), "1:1", True),
 "chao_areia": ("Seamless tileable top-down texture of packed sand and dirt with small pebbles, even soft lighting. " + ESTILO, "1:1", False),
}
def gera(n):
    p, ar, tr = ITENS[n]
    inp = {"prompt": p, "aspect_ratio": ar, "output_format": "png"}
    if tr: inp["background"] = "transparent"
    r = subprocess.run(["node", CLI, "run", "gpt-image-2-6/economy-text-to-image", "--input", json.dumps(inp), "--out", f"{OUT}/{n}.png"], capture_output=True, text=True)
    return n, ("savedFile" in r.stdout), r.stdout[-200:] + r.stderr[-200:]
nomes = sys.argv[1:] or list(ITENS)
with cf.ThreadPoolExecutor(4) as ex:
    for n, ok, msg in ex.map(gera, nomes): print(n, "OK" if ok else "FALHA " + msg, flush=True)
