# Legenda Cinética Dourada + CTA de chat · 9:16

Anúncio ou depoimento vertical gravado com uma ou duas pessoas em plano fixo:
câmera que alterna "os dois na tela" e "quem fala ao centro", **legenda cinética
empilhada** (palavras pequenas em branco + palavra-chave enorme com brilho na cor
da marca, entrando palavra a palavra), inserts curtos com flash branco, cenas de
título e um **CTA final de conversa estilo WhatsApp** que fecha no **logo em 3D**.
Música de fundo 12 dB abaixo da voz que sobe até o volume cheio no CTA.

Aprovado em 25/11/2026 numa entrega real de 1:44 (anúncio de parceria entre duas
luthierias). A versão do repositório foi validada com o exemplo sintético.
1080×1920, 30 fps. Montagem e exportação no Concat.

Referências de estilo: legenda do pin do Pinterest 953637289872814725 (tipografia
cinética empilhada), ritmo de inserts do pin 1083819466597352839 e CTA de chat do
pin 1056305287624070881.

## Motores

| Peça | Motor | Onde |
| --- | --- | --- |
| Câmera, legendas, inserts, cenas de título | Remotion · `LegendaCinetica` | `motion/remotion/src/LegendaCinetica.tsx` |
| CTA de chat e passagem "A → B" | HyperFrames (campos `{{...}}`) | `motion/hyperframes/templates/legenda-cinetica-cta/` |
| Logo 3D metálico (silhueta extrudada) | Blender | `motion/blender/templates/logo-3d/` |
| Voz, música, montagem e exportação | ffmpeg + Concat | `scripts/legenda_cinetica.py` |

## Identidade

- Fonte: **Plus Jakarta Sans** ExtraBold (palavra-chave) e SemiBold (palavras pequenas), OFL. O
  plano aponta os arquivos locais; eles não vão para o Git.
- Palavra-chave na cor `theme.key` (padrão dourado `#f2c14e`) com brilho; pequenas em branco com sombra.
- Ênfase sempre em linha própria (pequenas acima à esquerda, chave no meio, resto abaixo à direita).
- Tamanho da chave ajusta pelo número de letras (máx. 172 px). Pontuação final some.
- Legenda em y≈1160 (sobre o tronco); `captionYAt` muda por trecho e `hideCaptions` esconde onde
  já existe título próprio (cartão, pílulas, CTA).

## Cenas disponíveis (todas opcionais, por tempo)

| Campo | O que faz |
| --- | --- |
| `shots` | câmera: `{t, on, s}` com `on` = chave de `people` (`a`, `b`, `both`) |
| `hook` | título do gancho no topo (pequenas + chave) com escurecimento superior |
| `tags` | etiqueta de nome (pessoa + empresa, logo opcional) |
| `inserts` | vídeo em tela cheia com zoom 1,12→1 e flash nas bordas |
| `splits` | tela dividida; `top`/`bottom` = insert ou `@pessoa` (recorte do plano) |
| `cards` | cartão branco com uma palavra e sublinhado |
| `stamps` | selo circular girando ("OFICIAL") |
| `strikes` | fundo escuro: nome antigo riscado → logo 3D gira → "agora é na **Marca**" + pílulas |
| `pillStacks` | base desfocada + título + pílulas creme com ✓ entrando na palavra |
| `memories` | três fotos-vídeo P&B caindo (homenagem/encerramento) |
| `gray`, `blur` | P&B ou desfoque da base por trecho |
| `sweeps` | brilho dourado atravessando a tela |
| `badges` | selo verde de contato ("chama no WhatsApp") |
| `cutaways` | vídeos prontos em tela cheia (renders HyperFrames) |
| `picks` | logo 3D (sequência RGBA) sobre o CTA |

## Fluxo

```powershell
python scripts/legenda_cinetica.py exemplo --pasta Renders/legenda-cinetica-exemplo   # só para testar
python scripts/legenda_cinetica.py legendas PLANO.json
python scripts/legenda_cinetica.py logo3d PLANO.json
python scripts/legenda_cinetica.py hf PLANO.json
python scripts/legenda_cinetica.py preparar PLANO.json
python scripts/legenda_cinetica.py renderizar PLANO.json --ate 37     # amostra
python scripts/legenda_cinetica.py audio PLANO.json
python scripts/legenda_cinetica.py montar PLANO.json
python scripts/concat_rpc.py export.run --params PASTA/trabalho/export.json --sample --wait --timeout 1200
```

1. **Transcrição**: `words.json` palavra a palavra (`[{"w","t","e"}]`, faster-whisper com
   `word_timestamps`). Corrija nomes em `correcoes` (índice → texto; `""` remove; dois termos
   dividem o tempo). Confirme a grafia das marcas com o cliente antes de renderizar.
2. **Blocos**: `blocos` = `[primeiro, último, [índices da chave]]`. Sem `blocos`, o script quebra
   em pontuação/pausa/5 palavras e escolhe a palavra mais longa — revise a lista impressa.
3. **Inserts**: trechos de 2,6 s dos vídeos de referência (perfis do cliente, bancada, produto),
   0,7–1,7 s em tela cada; mantenha ≥ 1 s de rosto entre cutaways.
4. **Logo 3D**: PNG com alfa. O contorno externo vira a peça; claro = metal, escuro = relevo fosco.
   Cor em `logo3d.py` (`gold`).
5. **HyperFrames**: preencha todos os `campos` (o script recusa `{{...}}` vazio). O `check` acusa a
   sobreposição do menu e o texto contornado da parede: são intencionais.
6. **Áudio**: voz normalizada para `voz_lufs` (padrão −16,5) com limitador, cópia nova — o original
   não muda. `musica`: `relativo_db` −12 em relação à voz até `cta_em`; sobe em `subida_s` até
   `cta_lufs` (−11). Escolha `inicio` para a parte forte da música cair no CTA. Música comercial
   pode ser silenciada pelo Instagram: avise o cliente.
7. **Revisão**: confira quadros-chave, gere amostra com `--sample`, apresente e só exporte a entrega
   com `--reviewed` após aprovação explícita da versão atual.

## Exemplo

`motion/remotion/templates/legenda-cinetica-cta.json` — plano sintético (base com blocos coloridos,
testsrc, tom de 220 Hz, logo desenhado). Não reutilize textos nem tempos.

## Limites

- Plano fixo de câmera: as posições de rosto em `people` são frações medidas num quadro; se a
  câmera mexer, separe por `shots` com outras posições.
- Fonte original pequena (ex.: 478 px) aceita zoom até ~1,4×.
- Um MP4 importado no Concat é um clipe: textos editam-se nas fontes (plano/HTML), não no Concat.
