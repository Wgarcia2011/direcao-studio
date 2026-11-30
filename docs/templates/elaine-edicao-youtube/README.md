# ELAINE EDIÇÃO YOUTUBE · vídeo longo 16:9

Edição dinâmica de vídeo longo para YouTube: aula, análise ou comentário com o
apresentador na câmera alternando com slides em que ele desenha e aponta com o mouse.
Aprovado em 29/11/2026 numa entrega real de 26:47 → 25:25 (análise de concurso público),
com dois ciclos de revisão: o primeiro aprovado sem ajustes e o segundo com mais
ênfases e zoom nos slides.

1920×1080 no fps exato da fonte (testado a 29,97). A saída é um MP4 H.264 pronto para postar.
A composição é feita direto no ffmpeg, sem passar pelo Concat; se for preciso, o MP4 entra no Concat
para ajustes manuais.

## O que o template faz

| Peça | Como fica | Motor |
| --- | --- | --- |
| Cortes de pausa | jump cuts em pausas > 0,4 s, com ~0,2 s de respiro na emenda | ffmpeg (silencedetect) |
| Zoom na câmera | punch-in de 115% durante cada legenda; fora delas alterna 100/115 a cada 3–5 s nas emendas | ffmpeg |
| Zoom nos slides | ~1,65× seguindo o cursor e os riscos do apresentador; volta ao aberto quando ele para (~2 s) ou o slide muda; miniatura de câmera (PiP) fica sem zoom | Python + OpenCV |
| Legendas | máquina de escrever sincronizada com a fala, cursor verde `_`, Bebas Neue em caixa alta, branco com contorno, palavra-chave verde em linha própria, saída em corte seco, coluna de 540 px ao lado do rosto | Remotion · `LegendaElaineYoutube` |
| Lower third | nome, @ e marca no canto inferior esquerdo, na entrada (~3 s) e uma vez no meio do vídeo | Remotion · `LowerThirdBasico` |
| Transições | hard cut como padrão; zoomin/hblur alternados só nas trocas de tópico, ajustados ao frame exato da troca de slide | ffmpeg |
| SFX | pop na entrada de cada legenda, hit nas ênfases numéricas, whoosh nas transições e no lower third; sem música | Python |
| Áudio e cor | afftdn + loudnorm −14 LUFS (2 passadas); eq contrast=1.08 saturation=1.15 + unsharp leve | ffmpeg |
| Capítulos | `capitulos.txt` pronto para a descrição do YouTube | — |

Referência de estilo das legendas: vídeo do YouTube `fdthzmI0NaQ` (máquina de escrever verde).
O style-spec completo está nesta pasta em [STYLE-SPEC.md](STYLE-SPEC.md).

## Densidade aprovada

- Legendas só nos trechos de câmera, nunca sobre slide: cerca de 1 a cada 30 s de vídeo
  (46 em 25 min, cerca de 5 por minuto de câmera).
- Texto de 2 a 6 palavras, que sintetiza a fala em vez de transcrever. Números e datas exatamente como ditos.
- Ênfase sempre em linha própria (ver regra de ênfase empilhada).
- Legenda nunca ao mesmo tempo que o lower third; legendas consecutivas são aparadas com folga de 0,15 s.

## Como usar

1. Crie a pasta da edição (fora do Git) e copie [exemplo-projeto.json](exemplo-projeto.json) para `projeto.json`.
   Preencha `video`, `saida`, `sons` (pasta com `pop.wav`, `impacto.wav` e `whoosh.wav`),
   `vocabulario` (nomes e siglas para a transcrição), `lower_third` e `lower_third_base`
   (JSON local do `LowerThirdBasico` com logo e cores da marca).
2. Coloque a fonte em `motion/remotion/public/local/BebasNeue-Regular.ttf` (OFL; não vai para o Git).
3. Analise:
   ```powershell
   $env:ELAINE_PROJETO = 'C:\caminho\da\edicao\projeto.json'
   python scripts\elaine_youtube\rodar.py analisar
   ```
   Isso gera a transcrição palavra a palavra (faster-whisper local, GPU se houver), o mapa
   câmera/slide (`planos.py`) e a atividade de mouse/riscos nos slides (`detectar_mouse.py`).
4. Leia `work/transcricao.txt` e escreva no `projeto.json` as `legendas`, os `lower_thirds` e os `capitulos`.
   Cada legenda tem: `id`, `lado` (`esq`/`dir`), `linhas` = `[texto, "n" | "k", palavra-gatilho, segundo aproximado]`,
   `fim` = `[palavra final, segundo]`, `hit` e `motivo`. A palavra-gatilho é procurada na transcrição a ±3 s,
   e a linha entra quando ela é falada. Capítulos: `[segundo, nome, null | "boundary" | "scene"]`. Com
   `boundary` ou `scene`, entra uma transição ajustada ao frame da troca de slide; um nome vazio gera só a transição.
5. Gere a EDL e os frames de checkpoint:
   ```powershell
   python scripts\elaine_youtube\rodar.py plano
   python scripts\elaine_youtube\rodar.py preview LT1 L01 L05
   ```
   `edl.md`, `edl.csv`, `capitulos.txt` e `preview/` ficam na pasta da edição.
   Avisos "fora da câmera" indicam legendas que cairiam em slide: mova ou remova.
   **Pare aqui e obtenha aprovação humana da EDL e dos frames.**
6. Depois do ok, renderize (sufixo opcional, por exemplo ` v2`, para não sobrescrever a versão anterior):
   ```powershell
   python scripts\elaine_youtube\rodar.py render " v2"
   ```
   Etapas: overlays ProRes 4444 (só os que mudaram), peças de vídeo com cortes/zoom/transições,
   câmera dos slides em 4 blocos paralelos, áudio, final em h264_nvenc e verificação
   (duração, um frame por overlay, frames nas transições em `verificacao/`).

## Ajustes (`ajustes` no projeto.json)

`pausa_min` 0.40 · `margem_in` 0.12 · `margem_out` 0.10 · `ruido_db` −33 · `zoom_camera` 1.15 ·
`zoom_slide` 1.65 · `segura_legenda` 0.6 · `cq_final` 18. Outros campos: `whisper_modelo` (medium),
`idioma` (pt), `fonte_legenda`, `nome_final`.

## Limites conhecidos

- A detecção câmera × slide (`planos.py`) procura o **céu azul** do estúdio do apresentador
  original. Em outro cenário, ajuste o critério `cam` e confira o aviso "fora da câmera".
- Os enquadramentos assumem fonte 1920×1080.
- Nas tabelas largas, o zoom de 1,65× corta as colunas das pontas quando ele aponta para um lado.
  Se incomodar, reduza `zoom_slide`.
- O tempo da legenda depende da transcrição: revise nomes próprios e siglas antes do plano.

## Arquivos

- Scripts: `scripts/elaine_youtube/` (`rodar.py` orquestra; `projeto.py` lê o projeto.json).
- Componente: `motion/remotion/src/LegendaElaineYoutube.tsx` (composição `LegendaElaineYoutube`).
- Lower third: `motion/remotion/src/LowerThirdBasic.tsx` + JSON local da marca.
- Central: pedido **ELAINE EDIÇÃO YOUTUBE**, categoria Editar.
