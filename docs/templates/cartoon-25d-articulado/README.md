# CARTOON 2,5D ARTICULADO · Shorts animados 9:16

Desenho animado vertical com cenários pintados no Kie e bonecos 2D em peças articuladas
(ombro, cotovelo, punho, quadril, joelho, tornozelo). Os bonecos andam, sentam, ajoelham, trocam de
vista e de rosto dentro de um palco 2,5D no Blender, com câmera de verdade e profundidade de campo.
Aprovado em 03/12/2026 em duas amostras reais:

- **Ela vendia as lembranças do pai** (61 s, fábula noturna, 3 personagens, 18 planos);
- **Sete demônios e um silêncio** (16 s, canal Ore por ele, Lc 8,2; paleta da série bíblica, 7 planos).

Pedido no chat: **"Use o template CARTOON 2,5D ARTICULADO no roteiro \<arquivo ou tema\>"**.

## Visual

| Camada | Como fica | Motor |
| --- | --- | --- |
| Cenário | fundos e objetos ilustrados (Kie GPT Image 2.6 economy), em placas no espaço 3D; fundos panorâmicos 21:9 para caminhadas, interiores 2:3, objetos com fundo transparente e sombra de contato | Blender EEVEE |
| Bonecos | peças desenhadas por código (contorno grosso, sombra de célula, brilho de borda, ruído leve); vistas frente, perfil e costas; rostos trocáveis; mãos abertas ou fechadas | PIL → Blender |
| Movimento | caminhada procedural (coxa, joelho e pé com rolamento, quadril calculado para o pé não deslizar, braço com cotovelo, contrapeso da cabeça), respiração, piscadas automáticas, poses por ângulo de junta, IK de 2 ossos para levar a mão a um ponto | Blender |
| Luz por plano | cada placa multiplica a imagem pela cor do objeto: noite, interior, amanhecer e virada são só uma cor por plano | Blender |
| Overlays | elementos que seguem a cabeça ou objetos (`alvos.json` projetado da câmera), cartões, pílulas, brilho, legenda de uma palavra com ênfase colorida | Remotion |
| Som | narração Kokoro, trilha (Kie Suno ou som próprio), mix, saída `h264_nvenc` | Python + ffmpeg |

Quando usar: histórias curtas narradas (fábulas, passagens bíblicas, curiosidades) em que
personagens precisam atuar. Não serve para vídeo com pessoa real ou fala sincronizada em close.

## Fluxo

1. **Roteiro aprovado** (blocos com tempo). Narração Kokoro → `narracao.wav`; tempos por palavra com
   faster-whisper (`large-v3`, `word_timestamps=True`). Corrija palavras quebradas (ex.: "libertá" + "-la").
2. **Plano de planos**: lista `nome, início, fim, lente, foco, câmera(t, posição, alvo)` encaixada nos cortes da narração.
3. **Cenários no Kie**: copie [kie_gerar_exemplo.py](../../../scripts/cartoon_25d/kie_gerar_exemplo.py) para a pasta do
   episódio, troque `ESTILO` (paleta e clima) e `ITENS`, e rode com `KIE_CLI` e `KIE_API_KEY` no ambiente
   (nunca em arquivo). Depois `python scripts/cartoon_25d/recortar.py <pasta>` → `kie_rec/` + `tamanhos.json` + folha.
4. **Bonecos**: importe [pecas_base.py](../../../scripts/cartoon_25d/pecas_base.py) (`membros`, `rostos`, `tronco`,
   cabeças) e desenhe cabeça, roupa e rostos de cada personagem; confira `pecas/_folha.jpg` antes de animar.
   Rostos precisam ler bem: sobrancelha visível fora do cabelo/véu; dor = sobrancelhas subindo no meio + boca com dentes,
   não olhos fechados com boca aberta (lê como riso).
5. **Cena**: `os.environ["CARTOON_PROJETO"] = <pasta>`, `exec` de [rig.py](../../../scripts/cartoon_25d/rig.py) e monte
   cenários (`img`, `placa`, `sombra`), bonecos (`boneco`), câmeras com marcadores, atuação (`vista`, `rosto`, `mao`,
   `pose`, `andar`, `respira`, `aplicar`) e exporte `alvos.json`. Salve o `.blend` e renderize em `q/f_####.png`.
6. **Conferência**: `blender -b cena.blend -P scripts/cartoon_25d/folha.py -- 20,110,300` antes do render cheio.
7. **Montagem**: `q/` → `base.mp4` (`h264_nvenc -cq 16`); Remotion em sequência JPEG por cima; mux com a mix
   (`-cq 19`, AAC 192k). Amostra → aprovação humana → só então Concat/entrega.

## Regras aprendidas

- Mantenha as peças de um plano dentro do quadro: confira as posições de entrada e saída de cada caminhada.
- Esconder um boneco por faixas com chaves de visibilidade conflita com as trocas de rosto; tire-o de cena
  movendo a raiz (ex.: `z = -40`) e traga de volta com chave constante.
- `ps()` grava a pose inteira; durante `andar()` use `pose()` só nos braços, senão as pernas param.
- Chaves de profundidade dos ombros (mãos à frente do rosto) entram **depois** de `aplicar()`.
- No 2D por cima, um elemento que gira em volta de uma cabeça não é escondido por quem passa à frente:
  encurte a órbita nesse plano ou afaste os bonecos.
- Imagens Kie: chão e fundos sem transparência; objetos com `background: transparent`; meça onde fica a
  superfície (tampo do balcão etc.) antes de apoiar objetos.
- Render: ~2 quadros/s numa RTX 5060 a 1080×1920, 48 amostras; 60 s ≈ 15 min.

## Arquivos

| Arquivo | Para quê |
| --- | --- |
| `scripts/cartoon_25d/personagens.py` | tela de desenho das peças (`Tela`, `E`, `P`, `R`, `L`), saída em `$CARTOON_PECAS` |
| `scripts/cartoon_25d/pecas_base.py` | membros, cabeças, troncos e rostos genéricos; 3 bonecos de exemplo (`python pecas_base.py`) |
| `scripts/cartoon_25d/rig.py` | palco 2,5D e rig articulado para o Blender |
| `scripts/cartoon_25d/recortar.py` | recorte das imagens Kie, `tamanhos.json`, sombra de contato |
| `scripts/cartoon_25d/folha.py` | quadros de conferência a 50% |
| `scripts/cartoon_25d/kie_gerar_exemplo.py` | gerador Kie do episódio Madalena, como modelo |

Mídias, imagens Kie, peças, `.blend` e renders ficam fora do Git, na pasta de cada episódio.
Testado com fixture sintética: peças de exemplo, recorte de PNG sintético e rig no Blender 5.3 (`boneco` + `andar` + `aplicar`).
