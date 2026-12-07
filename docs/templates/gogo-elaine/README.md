# Gogo-Elaine · corte vertical 9:16 com motion neon

Corte vertical de aula (ou de qualquer fala com um "bizu" ou uma regra fácil de decorar) com motion
no estilo neon roxo e magenta: fundo escuro com órbitas, a aula num card com borda brilhante,
título-gancho com glitch RGB, palavras grandes no topo, legenda karaokê palavra a palavra, dois
quadros de comparação com profundidade de campo e recapitulação no fim. Feito em HyperFrames, sem
música por cima: o áudio é só a voz da fonte, normalizada em −14 LUFS.

Aprovado numa entrega real em 06/12/2026 (corte de 34 s de um mnemônico cantado). A referência
visual foi um vídeo de tipografia cinética roxa do Pinterest: copiamos só a linguagem (paleta,
glow, glitch, foco/desfoque), nenhum conteúdo.

Pedido no chat: **"Use o template Gogo-Elaine no vídeo \<arquivo\>"**.

## O que o template faz

| Bloco | Como fica | Campo do props |
| --- | --- | --- |
| Gancho (0 s → `titulo.fim`) | kicker em lilás espaçado + duas linhas em Archivo Black com glow e glitch RGB, já na tela no quadro 0 (vira a capa); glitch extra em `glitch_em` | `titulo` |
| Palavras no topo | blocos "pequeno + GRANDE"; `estilo: "branco"` entra com zoom e desfoque; `estilo: "eco"` fica magenta gigante com dois contornos de eco que pulsam em `pulsos` | `topo` |
| Card da aula | faixa recortada do vídeo (`recorte`, formato `largura:altura:x:y` do ffmpeg) num card de 916×651 com borda neon; entra inclinado; aproximações em `camera.zoom` (`[t, escala, duração, ease opcional]`) no ponto `camera.foco_zoom` | `recorte`, `camera` |
| Comparação | o card sobe (`camera.card_topo`) e entram 2 quadros: tag, título, pílula (vermelha ou verde) e ícone (`documento` com assinatura que se desenha, ou `ondas` que pulsam); o foco passa do 1º para o 2º em `troca_foco` e os dois ficam nítidos em `juntas` | `comparacao` |
| Recapitulação | 2 títulos com pílula no topo, pulsando em `pulsos` | `recap` |
| Legenda | grupos `[início, fim, "palavra@t|palavra@t"]`; palavra ativa em amarelo, palavras-chave em magenta | `legenda` |

### Opções extras

| Opção | O que faz | Campo do props |
| --- | --- | --- |
| Abertura de site | um navegador de celular digita a URL, a barra de carregamento corre e abre um site (ex.: fofoca) com topo colorido, tarja URGENTE piscando, letreiro, manchete com palavras grifadas em amarelo, linha fina, autor e reações; a "foto" da matéria é o próprio vídeo e a legenda corre numa barra de player; o cursor toca na foto e a página cresce e some. O título do template entra depois dela | `abertura_site` (`url`, `nome`, `manchete`, `fim` ≥ 2,6 s; opcionais `selo`, `ticker`, `destaques`, `linha_fina`, `byline`, `reacoes`) |
| Tela cheia | o vídeo ocupa 1080×1920 em vez do card (com a abertura de site, cresce da foto até a tela toda); escurecimento em cima e embaixo, quadros de comparação no alto e legenda abaixo do rosto; o card não sobe na comparação e `recorte` deve ficar de fora | `tela_cheia: true` |

Aprovados em 06/12/2026 numa entrega real (corte de 1:15, "Constitucional com fofoca"). O site é fictício:
não imite nome, logo ou visual de um portal real.

Tudo fica entre 269 e 1248 px de altura e entre 65 e 1015 px de largura, a área que o Instagram
Reels deixa livre. O `check` só acusa avisos de TikTok e Shorts.

## Como usar

1. Crie a pasta da edição **fora do Git** e copie [exemplo-props.json](exemplo-props.json) para `props.json`.
   Caminhos relativos são lidos a partir da pasta do `props.json`.
2. Transcreva a fala com tempo por palavra (faster-whisper `large-v3`, `word_timestamps=True`), escolha
   entrada e saída e meça a faixa do vídeo que vai no card. Todos os tempos do props são **em segundos
   do corte** (tempo da fonte menos `entrada`).
3. Valide e monte o projeto HyperFrames (recorta a faixa, corta entrada/saída e normaliza a voz):
   ```powershell
   python scripts\gogo_elaine\rodar.py validar --props C:\edicao\props.json
   python scripts\gogo_elaine\rodar.py montar  --props C:\edicao\props.json
   python scripts\gogo_elaine\rodar.py checar  --projeto C:\edicao\projeto
   ```
4. Abra o preview editável (ajuste de textos e tempos ao vivo) e revise com o cliente:
   ```powershell
   python scripts\gogo_elaine\rodar.py abrir --projeto C:\edicao\projeto
   ```
5. Com a amostra aprovada, renderize:
   ```powershell
   python scripts\gogo_elaine\rodar.py render --projeto C:\edicao\projeto --saida C:\edicao\corte.mp4
   ```

Mudou o props? Rode `montar` de novo (a mídia só é refeita com `--refazer-midia`).

## Cuidados

- Títulos, pílulas e recapitulação são citação ou paráfrase fiel da fala; não atribua à pessoa algo que ela não disse.
- Não use marca-d'água, @ ou logotipo do editor. Se a fonte for repostagem com textos ou selo queimados,
  o `recorte` precisa deixar tudo isso de fora.
- Sem música por baixo: se a fala tem melodia conhecida, mantenha só a voz.
- Fontes: Archivo Black e Inter (incluídas no HyperFrames).
