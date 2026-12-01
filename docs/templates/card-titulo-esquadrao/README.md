# CARD TÍTULO ESQUADRÃO · abertura de Shorts 9:16

Card de abertura para cortes verticais já legendados (aulas e lives do Esquadrão de Elite):
o vídeo começa com o título no topo e o professor numa faixa 16:9 no meio, e depois de 6 s
volta para o vertical em tela cheia. Aprovado em 01/12/2026 numa entrega real de 30 Shorts
do concurso de clipadores (Thallius Moraes), a partir de uma referência do próprio Esquadrão.

Pedido no chat: **"Use o template CARD TÍTULO ESQUADRÃO nos vídeos de \<pasta\>"**.

## O que o template faz

| Tempo | Como fica | Motor |
| --- | --- | --- |
| 0 → 6 s | logo EE branco no topo; título em 1–2 linhas, Bebas Neue verde `#03A67E` com contorno preto, visível desde o 1º quadro (vira a capa); vídeo horizontal 16:9 numa faixa 1080×608 em y = 655; o mesmo vídeo ampliado, desfocado e escurecido ao fundo; legenda "palavra ativa em azul" embaixo (y = 1568) | Remotion · `CardTituloTopo` |
| 6 → 6,45 s | a faixa cresce até ocupar a tela, com desfoque, e funde com o vertical legendado; logo, título e legenda do card sobem e somem | Remotion |
| 6,45 s → fim | o vertical legendado, sem alteração | ffmpeg (emenda no quadro exato) |

O áudio é sempre o do vertical legendado, copiado inteiro (`-c:a copy`). A saída tem o mesmo
número de quadros, duração, resolução e fps do vertical; o comando `verificar` confere isso e o MD5 do áudio.

## O que precisa existir para cada corte

- **horizontal**: o corte 16:9 limpo, com o mesmo início e a mesma duração do vertical (tolerância de 0,1 s).
- **vertical**: o Short 1080×1920 já legendado. Ele não é alterado; a saída vai para outra pasta.
- **legenda** (opcional): o `props.json` usado no `LegendaPalavraAzul` (`{"blocks": [...]}`) ou uma
  transcrição palavra a palavra (`{"words": [{"w", "s", "e"}]}`). Assim a legenda do card é igual
  à do vertical. Sem legenda, o card sai sem texto embaixo.
- **titulo**: 1 ou 2 linhas (`\n`), até 26 caracteres por linha, em caixa alta. Resume o corte sem
  mudar o sentido da fala nem atribuir ao professor algo que ele não disse.

## Como usar

1. Logo branco: coloque o logo do Esquadrão em `motion/remotion/public/motion-assets/marca/logo-esq-branco.png`
   (pasta fora do Git). Para gerá-lo a partir do logo colorido:
   ```powershell
   python scripts\card_titulo_esquadrao\rodar.py logo motion\remotion\public\motion-assets\marca\logo-esq.png motion\remotion\public\motion-assets\marca\logo-esq-branco.png
   ```
   A fonte `motion/remotion/public/fonts/bebas-neue.ttf` também precisa estar lá (OFL).
2. Crie a pasta da edição (fora do Git) e copie [exemplo-projeto.json](exemplo-projeto.json) para `projeto.json`.
   Caminhos relativos são lidos a partir da pasta do `projeto.json`. Sem `saida` nem `saida_pasta`,
   cada vídeo vai para `Com card\` ao lado do vertical, com o mesmo nome.
3. Proponha os títulos e aprove-os com o cliente. Depois valide:
   ```powershell
   python scripts\card_titulo_esquadrao\rodar.py validar --projeto C:\edicao\projeto.json
   ```
4. Amostra de um corte (gera também um trecho de 12 s em `work\`), para aprovação humana:
   ```powershell
   python scripts\card_titulo_esquadrao\rodar.py amostra --projeto C:\edicao\projeto.json C01
   ```
5. Com a amostra aprovada, rode o lote (pula as saídas que já existem e tenta de novo uma vez se um corte falhar)
   e confira tudo:
   ```powershell
   python scripts\card_titulo_esquadrao\rodar.py lote --projeto C:\edicao\projeto.json
   python scripts\card_titulo_esquadrao\rodar.py verificar --projeto C:\edicao\projeto.json
   ```
   `verificar` compara quadros, duração, resolução, fps e MD5 do áudio com o vertical e gera uma folha
   de quadros por corte em `work\qc\` (0 s, meio do card, fim do card e logo depois da emenda).

O render usa `h264_nvenc` quando a placa tem NVENC; `--cpu` força `libx264`. Cada corte leva cerca de 2 min
numa RTX 5060 (render do card + emenda de um vertical de ~2 min).

## Campos do projeto

| Campo | Padrão | Uso |
| --- | --- | --- |
| `card_segundos` | 6 | duração do card antes da transição |
| `transicao` | 0,45 | duração da volta para o vertical |
| `logo` | `motion-assets/marca/logo-esq-branco.png` | caminho em `motion/remotion/public/` |
| `verde` | `#03A67E` | cor do título |
| `saida_pasta` | — | pasta única para todas as saídas |
| `cortes[]` | — | `id`, `horizontal`, `vertical`, `titulo`, `legenda` (opcional), `saida` (opcional) |

## Observações

- Se o corte começa com slide ou gráfico, a faixa central mostra o slide (como a referência faz com o
  quadro branco), e o vertical depois da transição também.
- Os clipes de entrada do Remotion são recodificados com GOP curto e sem B-frames. Com `-c copy` o
  Remotion pode estourar o tempo limite ao buscar quadros.
- Mídias, logo e fonte não vão para o Git. O teste usa só dados sintéticos.
