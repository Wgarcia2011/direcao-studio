# Esquadrão Neon · corte vertical 9:16 nas cores do Esquadrão

Variante do [Gogo-Elaine](../gogo-elaine/README.md), feita para cortes do Thállius ou do Esquadrão de Elite
com o professor em **tela cheia**. A estrutura e o props são os mesmos: gancho com glitch, palavras grandes,
legenda karaokê, dois quadros de comparação com foco/desfoque e recapitulação. Mudam duas coisas.

Pedido no chat: **"Use o template Esquadrão Neon no vídeo \<link\> \<trecho\>"**.

## O que muda em relação ao Gogo-Elaine

| | Gogo-Elaine | Esquadrão Neon |
| --- | --- | --- |
| Paleta | preto/roxo, destaque magenta `#ff2bd6` | azul-marinho `#030722`/`#0b1f78`, destaque verde-água `#00d4b8` (logo do Esquadrão), apoio `#8fe9d6`, azul `#2346e0`, branco |
| Tela cheia (`tela_cheia: true`) | título, topo e quadros no alto, sobre a testa e o rosto | título, palavras do topo e recapitulação descem 800 px (`DESCE_TELA_CHEIA`), quadros de comparação em y = 1050 e 1268 (`COMPARA_TELA_CHEIA`), legenda em y ≈ 1540; o escurecimento fica no peito, nada cobre o rosto |

A palavra ativa da legenda continua amarela (`#ffe15a`), as palavras-chave ficam em verde-água, e as pílulas
vermelho/verde mantêm o sentido de errado/certo.

## Como usar

Igual ao Gogo-Elaine, trocando o script:

```powershell
python scripts\esquadrao_neon\rodar.py validar --props C:\edicao\props.json
python scripts\esquadrao_neon\rodar.py montar  --props C:\edicao\props.json --projeto E:\render\...\projeto
python scripts\esquadrao_neon\rodar.py checar  --projeto E:\render\...\projeto
python scripts\esquadrao_neon\rodar.py render  --projeto E:\render\...\projeto --saida E:\render\...\corte.mp4
```

Use `tela_cheia: true` e deixe `recorte` de fora. Exemplo em [exemplo-props.json](exemplo-props.json).
Entrega aprovada: Corte 55 "FCC × Fumarc" (vídeo F3-DA6bkqiA, 1:00:57–1:01:41), props gerado por
`Editor Cortes Clipadores\c55-fcc-x-fumarc\build55.py`.

## Cuidados

Os mesmos do Gogo-Elaine: textos fiéis à fala, sem marca-d'água nem @ do editor, sem música por cima.
O `check` avisa que a legenda e os quadros passam da borda inferior segura do TikTok/Shorts; no Reels o
formato foi aceito.
