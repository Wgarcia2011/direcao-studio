# Style-spec: ELAINE EDIÇÃO YOUTUBE

Referência: https://www.youtube.com/watch?v=fdthzmI0NaQ (18:40, 1280×720, 30 fps).
Análise: folhas de contato a cada 4 s em todo o vídeo, mais sequências a 6 fps
em 0:05, 0:53, 4:49, 7:33 e 14:25. Arquivos em pastas locais da edição (fora do Git).

## Tipografia
- Fonte condensada em caixa alta: **Bebas Neue** (está instalada no Windows).
  Peso único, sem itálico.
- Texto comum em branco `#FFFFFF`, com contorno/sombra preta fina (~2 px a 720p)
  para ler sobre o fundo da cidade.
- Palavra-chave em **verde da marca `#03A67E`** (medido no cursor). Ocupa uma linha
  própria, nunca fica ao lado do texto comum, conforme a regra de ênfase empilhada.
- Tamanhos: linha comum com altura de maiúscula de ~4,5% da tela. A ênfase forte
  ("VEZES", "CADA", "PROTEÇÃO", "IMPROBIDADE") tem cerca de 2× a linha comum.
  Palavras de apoio pequenas ("ÀS", "TEM", "DE", "A") ficam com cerca de 0,6×.

## Posição
- Ao lado do professor, na altura do peito/ombro (y ≈ 55–70% da altura). Nunca
  sobre o rosto.
- Esquerda (x ≈ 6–10%, alinhado à esquerda) ou direita (x ≈ 65–90%, alinhado à
  direita/centro), alternando conforme o lado livre do gesto.
- Variações pontuais: bloco no topo-esquerdo inclinado ~−8° com pílula verde
  atrás da palavra-chave ("EDITAL DE DIREITO / ADMINISTRATIVO"), ou texto na
  base central ("ADMINISTRAÇÃO PÚBLICA", "DIREITO ADMINISTRATIVO").

## Animação
- **Entrada em máquina de escrever sincronizada com a fala**: as letras aparecem
  conforme ele pronuncia cada palavra, seguidas de um **cursor verde `_`**.
  Nas palavras grandes, a entrada é um pop (escala ~1,15 → 1, ~4 quadros).
- As linhas se empilham para baixo enquanto a frase avança (ex.: "90% LEIS DE" /
  "DIREITO" / "ADMINISTRATIVO"; "OS OUTROS 10% É" / "REGIMENTO INTERNO").
- **Saída: corte seco** ~0,3–0,8 s depois da última palavra, sem fade.
- Duração total de cada legenda: 2–4 s, em média ~3 s.
- Na referência, as legendas costumam vir com **punch-in da câmera (~1,3×)**. Isso
  é corte e zoom no vídeo e **não será reproduzido**: o pedido proíbe alterar a imagem.

## Frequência
- Só nos trechos em que ele fala para a câmera. Nunca durante slides ou gráficos.
- Abertura densa: ~7 legendas nos primeiros 80 s (≈ 1 a cada 11 s).
- Corpo: ~2–3 por minuto de câmera, com intervalos de 30–90 s sem nada.
- Total de ~35 em 18 min.
- Conteúdo: números ("49", "90%", "2022"), banca/órgão ("FCC", "TRT", "AFO"),
  disciplinas, alertas ("ERRADA") e perguntas ("AJAJ COM TÉCNICO?").

## Lower third (não existe na referência)
- Template do projeto `LowerThirdBasico` com a JSON local da marca (`*.local.json`):
  logo da marca em disco branco, foguete recortado do logo, fundo azul-marinho
  `rgba(5,9,55,.96)`, acento `#00c9b1`, Manrope 700.
- Linhas: Nome / @perfil / marca.
- Canto inferior esquerdo, dentro da safe area de 5%, acima da faixa da barra do YouTube.

## Regras para este vídeo
- Texto sintetizado de 2–6 palavras, sem transcrição literal.
- Números e datas exatamente como foram ditos.
- Legenda nunca ao mesmo tempo que o lower third e nunca na mesma região.
- 0–2 emojis no vídeo inteiro (a referência não usa nenhum).

## Decisões de 29/11 (segundo prompt, aprovadas pelo usuário)
Estas decisões substituem o "Não mexer" do primeiro pedido.
- **Silence removal**: cortar pausas acima de 0,4 s (jump cuts). A duração final
  fica menor que a do original. Margem de ~0,08 s antes/depois da fala para não
  comer sílaba; conferir as emendas no ouvido.
- **Punch-in 115%** nas frases de ênfase, alternando com o enquadramento original
  (pacing de 3–5 s). Também aproxima do punch-in da referência. Centro no rosto.
- **Legendas: somente o estilo da referência** (máquina de escrever, verde, ao lado
  do professor). Sem a legenda .ass palavra por palavra amarela.
- **Transições**: hard cut como padrão; xfade zoomin/hblur só na troca de tópico.
- **SFX**: whoosh nas transições de tópico, pop na entrada dos textos, hit nas ênfases.
- **Sem música de fundo.**
- **Áudio**: afftdn + loudnorm I=-14 LUFS em 2 passadas.
- **Cor**: eq contrast=1.08 saturation=1.15 + unsharp leve.
- **Lower third** nos primeiros 10 s.
- **Capítulos** com timestamps (o primeiro em 0:00), em `capitulos.txt`.
- Saída em 1920×1080, mantendo o fps original; encode h264_nvenc ~CQ 18, yuv420p, faststart.

## Fluxo de aprovação
Antes de qualquer render, entregar `edl.md` (e `edl.csv`): uma linha por edição, com
timestamp de entrada/saída, tipo (corte de pausa, zoom, legenda, transição, SFX, lower
third, capítulo), parâmetro/texto e motivo. O render só começa depois do ok na EDL e nos
frames de preview. Remotion para tudo que é animado (lower third e legendas
kinetic); ffmpeg só para cortes, cor, áudio e composição.
