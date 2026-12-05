# CIDADE DE BLOQUINHOS · Shorts 3D "explicação mais simples do mundo" 9:16

Explicadores verticais num mundo de brinquedo low-poly: bonecos de cabeça cúbica, cenários em cores
chapadas e saturadas, placas-rótulo com o nome de cada coisa ("BANCO", "CNPJ", "FISCAL") e um
roteiro em cadeia que vai do jeito ingênuo ao esquema completo. Linguagem estudada a partir de uma
referência do canal Madrazzo 3D (ver [REFERENCIA.md](REFERENCIA.md)); nada da referência é copiado
(roteiro, personagens, marca, bordões ou cenas) — o kit gera tudo por código.

Pedido no chat: **"Use o template CIDADE DE BLOQUINHOS no tema \<tema ou roteiro\>"**.
Estado: kit e amostra sintética de 5 s validados em 05/12/2026; falta a primeira amostra com
roteiro e narração reais aprovada pelo usuário.

## Visual

| Camada | Como fica | Motor |
| --- | --- | --- |
| Mundo | primitivas com chanfro mínimo, cores chapadas da paleta `PAL`, árvores/nuvens em icosfera facetada, prédios pastel com janelas e varandas, piso de tijolo/tábua/ladrilho procedural | Blender EEVEE |
| Luz | um sol forte com sombra nítida e curta + céu claro; interiores com luminária retangular; transformação de cor **Standard** (AgX lava as cores) | Blender |
| Bonecos | `Bloquinho`: cabeça cúbica com cabelo em blocos, olhos retangulares pretos, boca e sobrancelha trocáveis; tronco/braços/pernas em caixas com pivô em ombro, cotovelo, quadril e joelho. Tipos prontos: protagonista (camisa vinho + jeans), fiscal (terno + óculos), executivo, loiro, frentista, operário | Blender |
| Atuação | poses secas e legíveis: andar em tesoura com quique, comemorar (braços em V + pulinho), apontar, susto, falar, estrelinhas de tontura | Blender |
| Placas | `placa()`: caixa colorida com texto 3D em caixa alta (Impact); é o recurso que "explica" cada elemento | Blender |
| Câmera | plano médio frontal, um pouco acima da cabeça, lente 30–35 mm; nunca parada (push-in lento); troca de ideia com **chicote** (whip-pan + motion blur) | Blender |
| Legenda | 2–3 palavras em caixa alta, branca com contorno preto grosso e sombra; palavra falada em amarelo `#FFD21F`; no centro-baixo (~62 % da altura) | Remotion |
| Rebobinar | no "Mas…" que derruba a tentativa: ◀◀ branco no canto, linhas de VHS e a cena tocando de trás para frente rápido | Remotion (sequência PNG) |
| Som | narração Kokoro, whoosh no chicote, "rewind" no rebobinar, trilha leve; saída `h264_nvenc` | Python + ffmpeg |

## Roteiro em cadeia (estrutura, não texto)

1. **Gancho ingênuo** (0–10 s): "Se tu quer \<objetivo\>, tu \<jeito óbvio\>." → mostra.
2. **Barreira**: "Só que \<quem fiscaliza\> \<o que pega\>." → **rebobinar** volta a cena.
3. **Solução**: "Então tu \<passo novo\>." → mostra o passo com placa.
4. **Nome**: "Esse é o \<TERMO\>." → placa/termo em destaque.
5. Repete 2–4 de 5 a 8 vezes; cada solução cria a próxima barreira.
6. **Fecho**: o esquema inteiro visto de cima (maquete) + CTA de comentário com duas palavras do vídeo.

Duração típica 1:30–2:10, frases curtas, 2ª pessoa. Conferir fatos em fontes oficiais; tema
criminal é explicado, nunca ensinado como instrução operacional.

## Fluxo

1. **Roteiro aprovado** em blocos (gancho, barreira, solução, termo). Narração Kokoro → `narracao.wav`;
   tempos por palavra com faster-whisper (`word_timestamps=True`) → `palavras.json`.
2. **Plano de planos**: um cenário por ideia (`banco`, `posto`, `escritório`…), início/fim em quadros,
   onde entram chicotes e rebobinares.
3. **Cena no Blender** (pasta do episódio, quadros em `C:\Users\wagne\Videos\<tema>_trabalho`):
   ```python
   K = r"D:/Wagner/Video/Video Editor/exportacao-github/direcao-studio/scripts/cidade_bloquinhos"
   for f in ("mundo.py", "bloquinho.py"): exec(open(f"{K}/{f}", encoding="utf-8").read())
   preparar_render(fim=...); luz_sol()
   heroi = Bloquinho("Heroi", (0, 0, 0), tipo="protagonista")
   placa("pBanco", "BANCO", (0, 6, 5), 3.2, 0.8, "azul", "branco")
   cam, alvo = camera("Cam", (0.4, -5, 1.9), (0.4, 0.3, 1.25), 30)
   ```
   Exemplo completo: [amostra.py](../../../scripts/cidade_bloquinhos/amostra.py)
   (`blender -b --factory-startup -P amostra.py -- <saida> "1,40,75"` para quadros soltos; `todos` para a sequência).
4. **Conferência**: folha com 4–6 quadros (ffmpeg `hstack`) antes do render cheio.
5. **Camada 2D**: copie a sequência para `motion/remotion/public/bloquinhos/<tema>/q/` e renderize
   `npx remotion render src/bloquinhos/index.tsx CidadeBloquinhos out.mp4 --props=props.json`
   (`quadros`, `totalQuadros`, `duracao`, `palavras`, `rebobinar[{em, dur, volta}]`).
6. **Mix e entrega**: narração + sons → `mix_final.wav`; mux com `h264_nvenc`. Amostra → aprovação
   humana → Concat.

## Regras aprendidas na amostra

- Sinais dos ombros: D (lado −X) abre com Y positivo; E (lado +X) abre com Y negativo; X negativo leva
  o braço à frente. Trocar o sinal faz os braços cruzarem no peito.
- Com a câmera a ~5 m e lente 30 mm o boneco ocupa ~40 % da altura, como na referência; mais longe ele some.
- Placas legíveis: no máximo 2 palavras, letra ocupando ~60 % da altura da placa.
- `pose()` só grava as juntas passadas; use `segura()` antes de uma mudança brusca para a
  interpolação não começar cedo demais.
- Render EEVEE da amostra: ~0,5 s por quadro 1080×1920 na RTX 5060.
