# ANTES × AGORA NEON · corte 9:16 "N mudanças"

Corte vertical de aula, live ou explicação que compara **como era** com **como ficou** (edital, regra,
prova, rotina, preço). O miolo vira uma contagem de mudanças (1/3, 2/3, 3/3), cada uma com uma animação
própria. O fundo é preto, com brilho verde contra vermelho e grade fina; os cartões são de vidro; há
contador que sobe, número que cai com piscada vermelha, balança e cartão que se parte em dois. A legenda
é branca com a **palavra falada em verde** (#39FF5A), e as ênfases entram grandes, em linha própria.
O professor aparece em tela cheia só onde a fonte tem câmera (abertura e fecho); no miolo fica só o
motion com a voz dele. Feito em HyperFrames, com efeitos sonoros curtos e voz em −14 LUFS.

Aprovado numa entrega real em 06/12/2026: Corte 16, "O que a FCC mudou na prova do TRT", 43,9 s, a partir
de uma live em que o trecho só mostrava a tabela. A referência visual foi um vídeo de motion branding do
Pinterest; copiamos só a linguagem (preto, verde × vermelho, vidro, grade), nenhum conteúdo.

Pedido no chat: **"Use o template ANTES × AGORA NEON no vídeo \<link ou arquivo\>"**.

## O que o template faz

| Cena | Como fica | Campo do props |
| --- | --- | --- |
| Abertura (1º trecho, câmera) | professor em tela cheia com zoom lento; kicker verde espaçado e duas linhas em Archivo Black sobre a camiseta, com palavras em verde brilhante; o rosto fica livre | `abertura` (`kicker`, `linha1`, `linha2`, `destaques`, `linha1_em`, `linha2_em`) |
| Contador | clarão verde na troca; número gigante de vidro verde ("3"), texto "MUDANÇAS" e uma barrinha por mudança | `contador` (`texto`, `em`) |
| Bloco `lista` | painel em grade com contador de itens e curva que sobe; cartão ANTES (vermelho, depois apagado) e cartão AGORA (verde) que recebe uma pílula por item dito; selo "+N" | `antes.itens`, `agora.novos` (`[texto, âncora]`), `rotulo`, `curva_em`, `agora.em` |
| Bloco `numeros` | 1 ou 2 cartões com valor (ex.: ×3, ×2); ERA → AGORA no topo; o valor que muda cai com piscada vermelha e entra o novo em verde; selo opcional e balança opcional que pende para o lado que "pesa mais" | `cartoes` (`rotulo`, `antes`, `agora`, `em`, `valor_em`, `muda_em`), `era_antes`, `era_agora`, `era_em`, `troca_em`, `selo`, `balanca` (`mais`, `menos`, `em`, `pende_em`) |
| Bloco `divide` | cartão ANTES com ícone de documento e pílula; no `divide_em` ele se parte ao meio e as metades voam; entra a frase e duas linhas levam a duas colunas (branca e verde) com pílulas | `antes` (`rotulo`, `titulo`, `pilula`, `pilula_em`), `divide_em`, `frase`, `esquerda`, `direita` (`tag`, `titulo`, `em`, `itens`) |
| Fecho (último trecho, câmera) | o professor volta em tela cheia com clarão; selo verde sobre a camiseta e zoom rápido no `punch_em` | `fecho` (`chip`, `chip_em`, `punch_em`) |
| Legenda | grupos de até 3 palavras que quebram na pontuação e nas emendas; palavra falada em verde; `enfase` vira linha própria grande em verde; `trocas` corrige o Whisper | `legenda` (`trocas`, `enfase`) |

Cada bloco precisa de `tipo`, `titulo` (vai no topo com o selo "n/N") e `inicio` (a palavra em que a
cena começa). Podem ser de 1 a 5 blocos, de qualquer tipo e em qualquer ordem.

**Âncoras.** Todo campo `..._em` (e `inicio`, e o 2º item das pílulas) é uma palavra ou expressão da
fala, procurada **dentro da cena**, já com as `trocas` aplicadas, sem acento e sem pontuação:
`"aumentou"`, `"nos editais"`, `"peso#3"` (3ª vez que "peso" aparece na cena). Âncora que não existe
dá erro no `validar`, com o nome dela.

**Trechos.** `[início, fim, "camera" | "motion"]` em segundos da fonte original. O corte entra na
primeira palavra que começa no intervalo e sai na última, com pausas aparadas. Use `"camera"` só onde a
fonte mostra o rosto; com `abertura` o 1º trecho precisa ser câmera, com `fecho` o último também.
Se o vídeo baixado é só um pedaço da aula, `offset_fonte` diz em que segundo da aula ele começa.

Tudo fica entre 269 e 1248 px de altura (a legenda em 1240 px) e dentro da largura livre do Instagram
Reels. O `check` só acusa avisos de TikTok e Shorts.

## Como usar

1. Crie a pasta da edição **fora do Git** e baixe a fonte (só o trecho, se a aula for longa).
2. Transcreva com tempo por palavra (usa a GPU se o cuBLAS estiver instalado; senão, a CPU):
   ```powershell
   python scripts\antes_agora_neon\rodar.py transcrever --video C:\edicao\fonte.mp4 --saida C:\edicao\palavras.json --inicio 1095
   ```
3. Veja onde a fonte tem câmera e onde só tem tela, escolha os trechos (30 a 60 s no total) e copie
   [exemplo-props.json](exemplo-props.json) para `props.json`. O props real do Corte 16 está em
   `Editor Cortes Clipadores\c16-fcc-trt-pr\props.json`.
4. Valide, monte e cheque:
   ```powershell
   python scripts\antes_agora_neon\rodar.py validar --props C:\edicao\props.json
   python scripts\antes_agora_neon\rodar.py montar  --props C:\edicao\props.json
   python scripts\antes_agora_neon\rodar.py checar  --projeto C:\edicao\projeto
   ```
5. Abra o preview editável ou renderize uma amostra para aprovar:
   ```powershell
   python scripts\antes_agora_neon\rodar.py abrir  --projeto C:\edicao\projeto
   python scripts\antes_agora_neon\rodar.py render --projeto C:\edicao\projeto --saida C:\edicao\amostra.mp4 --ate 18
   ```
6. Com a amostra aprovada, renderize tudo (sem `--ate`). O `render` normaliza a voz em −14 LUFS com
   limitador de pico em −1,5 dB e copia o vídeo sem recodificar.

Mudou o props? Rode `montar` de novo.

## Efeitos sonoros

`sfx` aponta para uma **pasta local** com `whoosh.wav`, `pop.wav`, `count.wav`, `rise.wav` e
`snap.wav`. Ela não vai para o Git. Sem a pasta (ou com algum arquivo faltando) o corte sai só com a voz.
Os efeitos entram sozinhos: whoosh nas trocas de cena, count nos números, pop nas pílulas, rise na curva
e na balança, snap no número que cai e no cartão que se parte.

## Cuidados

- Títulos, cartões e pílulas são citação ou paráfrase fiel da fala; não atribua à pessoa o que ela não disse.
  Partes que mudariam o sentido ou que ela mesma diz serem irrelevantes ficam fora do corte.
- Câmera só onde a fonte tem o rosto. Não ponha o rosto de outro momento sobre a voz: a boca não bate.
- Confira de ouvido as `trocas` de legenda (nomes de cargos, siglas) ou pela tabela/slide da própria aula.
- Sem marca-d'água, @ ou logotipo do editor nem de outro curso.
- Fontes: Archivo Black e Inter (incluídas no HyperFrames). Paleta fixa: preto #030503, verde #39FF5A,
  vermelho #FF2D3D, branco #F4FFF6.
