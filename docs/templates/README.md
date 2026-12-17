# Templates de vídeo

Templates prontos para reutilizar em novas edições. Cada um tem código no
repositório, exemplo sintético e um caminho para usar pela central ou pelo chat.

## Prompts de referência

[Quatro prompts de motion](prompts-motion/README.md), transcritos das capturas
enviadas em 20/10/2026: Showreel de motion, Lançamento de app, Tipografia cinética
e Interfaces em movimento. Templates textuais para adaptar em novos pedidos;
ainda não possuem composição ou render validado.

## Templates principais

| Template | Formato | Para quê | Motores | Pedido na central |
| --- | --- | --- | --- | --- |
| [Lower third básico](lower-third-basico/README.md) | 16:9 | identificar nomes e cargos em vídeos formais | Remotion | Identificação → Lower third básico |
| [Short editorial 9:16](short-editorial-9x16/README.md) | 9:16 | short de 20–40 s de entrevista com muito motion e transições do Concat | Remotion + HyperFrames | Animação → Short editorial 9:16 |
| [Caderno 3D · Three.js](caderno-3d-threejs/README.md) | 9:16 | conversa de ~2 min com cards 3D, cenas de caderno com profundidade e luz, foto viva, legendas e logo final; aprovado numa aplicação real | Concat + HyperFrames/Three.js | Animação → Caderno 3D · Three.js |
| [Interface Explicativa](interface-explicativa/README.md) | 9:16 | fala com legenda central e destaque violeta alternada a cada 2–4 s com inserts de interface em 3D (perfil, busca, pergunta, checklist), ícones extrudados e cartão 3D com a fala viva; troca-se só o tema; direção 3D aprovada em 22/10/2026 com amostra sintética (ainda sem vídeo real) | Concat + HyperFrames/Three.js + Remotion (elementos) | Animação → Interface Explicativa |
| [Legenda Cinética Dourada + CTA](legenda-cinetica-cta/README.md) | 9:16 | anúncio/depoimento com 1–2 pessoas: câmera alternando os dois e quem fala, legenda empilhada com palavra-chave grande e brilho na cor da marca, inserts com flash, cenas de título, CTA de chat estilo WhatsApp com logo 3D e música que sobe no final; aprovado numa entrega real em 25/11/2026 | Remotion + HyperFrames + Blender + Concat | Animação → Legenda Cinética Dourada + CTA |
| [ELAINE EDIÇÃO YOUTUBE](elaine-edicao-youtube/README.md) | 16:9 | vídeo longo de YouTube com câmera e slides: jump cuts nas pausas, legenda em máquina de escrever com palavra-chave verde só na câmera, punch-in de 115% nas ênfases, zoom de ~1,65× que segue o mouse e os riscos nos slides, lower third, transições nas trocas de tópico, SFX, −14 LUFS e capítulos; aprovado numa entrega real de 25 min em 29/11/2026 | Remotion + ffmpeg + OpenCV | Editar → ELAINE EDIÇÃO YOUTUBE |
| [CARD TÍTULO ESQUADRÃO](card-titulo-esquadrao/README.md) | 9:16 | abertura de Shorts já legendados: logo EE e título verde no topo, vídeo 16:9 no meio com fundo desfocado e legenda azul por 6 s, depois a faixa cresce e volta ao vertical em tela cheia; áudio e duração do vertical preservados; aprovado numa entrega real de 30 Shorts em 01/12/2026 | Remotion + ffmpeg | Animação → CARD TÍTULO ESQUADRÃO |
| [CARTOON 2,5D ARTICULADO](cartoon-25d-articulado/README.md) | 9:16 | desenho animado narrado: cenários pintados no Kie em palco 2,5D, bonecos 2D em peças com cotovelo e joelho que andam, ajoelham e trocam de rosto, câmera com profundidade, luz por plano, overlays que seguem os personagens e legenda de uma palavra; aprovado em duas amostras reais em 03/12/2026 (fábula de 61 s e passagem bíblica de 16 s) | Blender + Remotion + Kie + Kokoro | Animação → CARTOON 2,5D ARTICULADO |
| [CIDADE DE BLOQUINHOS](cidade-bloquinhos/README.md) | 9:16 | explicador 3D "jeito mais simples do mundo": mundo de brinquedo low-poly em cores chapadas, bonecos de cabeça cúbica, placas-rótulo com o nome de cada conceito, chicote entre ideias, rebobinar ◀◀ no "Mas…" e legenda 2–3 palavras com destaque amarelo; kit e amostra sintética de 5 s validados em 05/12/2026, falta amostra real aprovada | Blender + Remotion + Kokoro | Animação → CIDADE DE BLOQUINHOS |
| [CIDADE CARTOON](cidade-cartoon/README.md) | 9:16 | mescla do cenário 3D de bloquinhos com personagens 2D articulados do CARTOON 2,5D: um cenário de blocos por ideia, placas-rótulo na palavra, gags físicas, chicote, professor/câmera no topo e legenda dourada; tudo por código, sem Kie; aprovado numa entrega real (Corte 11, 1:29) em 05/12/2026 | Blender + Remotion | Animação → CIDADE CARTOON |
| [Gogo-Elaine](gogo-elaine/README.md) | 9:16 | corte de aula com motion neon roxo/magenta: aula num card com borda brilhante, título-gancho com glitch RGB, palavras gigantes no topo (uma com eco que pulsa no ritmo), legenda karaokê, dois quadros de comparação com foco/desfoque e recapitulação; só a voz da fonte, −14 LUFS, dentro da área livre do Reels; aprovado numa entrega real em 06/12/2026 | HyperFrames + ffmpeg | Animação → Gogo-Elaine |
| [Esquadrão Neon](esquadrao-neon/README.md) | 9:16 | variante do Gogo-Elaine nas cores do Esquadrão (azul-marinho, verde-água, branco), feita para o professor em tela cheia: título, palavras, comparação e recapitulação ficam no peito, abaixo do queixo, sem cobrir o rosto; aprovada em 07/12/2026 (Corte 55, FCC × Fumarc) | HyperFrames + ffmpeg | Animação → Esquadrão Neon |
| [Motion Amarelo](motion-amarelo/README.md) | 9:16 | alterna o professor em tela cheia com cenas de tipografia cinética amarela ou preta: itálico serifado, palavras gigantes Montserrat 900, ênfase em caixa, linhas que entram de baixo com desfoque, palavra vazada no fundo, botão com cursor, legenda em pílula; texto na câmera só abaixo do queixo; aprovado em 07/12/2026 (Corte 56, aposta na FCC) | HyperFrames + ffmpeg | Animação → Motion Amarelo |
| [ANTES × AGORA NEON](antes-agora-neon/README.md) | 9:16 | corte "N mudanças" de aula ou live: fundo preto com brilho verde × vermelho e grade, contador gigante de vidro, um bloco animado por mudança (lista que cresce, número que cai com piscada e balança, cartão que se parte em dois), professor em tela cheia só onde a fonte tem câmera e legenda branca com a palavra falada em verde; −14 LUFS, área livre do Reels; aprovado numa entrega real (Corte 16, 43,9 s) em 06/12/2026 | HyperFrames + ffmpeg | Animação → ANTES × AGORA NEON |
| [Editorial Film](editorial-film/README.md) | 9:16 | película, tipografia, legendas e painel com fotos; amostra sintética de 12 s | HyperFrames; requer pacote privado local | Animação → Editorial Film |

## Capas

[Capas · dez estilos](capas/README.md), 9:16, a partir de um quadro do vídeo, com o texto sempre fora do rosto:
**TÍTULO MISTO** (letras misturadas, branco), **PALAVRA LARANJA** (palavra-chave enorme), **RABISCO NA PAREDE**
(letra riscada), **OLHANDO O CARD** (reação a outro vídeo), **BLOCO CREME** (frase em bloco, fundo esverdeado),
**PINCEL TORTO** (pincel inclinado com desenho), **PROVA NA MÃO** (objeto que prova a fala), **NOTÍCIA COMENTADA**
(foto, número e comentarista recortado), **PLAQUINHAS 3D** (placas em relevo, paletas café e Esquadrão) e
**TARJA SECRETA** (linha vermelha e emoji). Criados em 17/12/2026; estilos aprovados no mesmo dia (12 exemplos); falta a primeira capa publicada.
Pedido na central: Animação → Capas · dez estilos.

## Biblioteca de motion

[Blender 3D](../BLENDER.md): bases sintéticas de elementos, personagem
articulado por pivôs e texto extrudado; cena `.blend`, PNGs e MP4 local.
Composição opcional em Remotion/HyperFrames; montagem final no Concat.

[Kit editorial · identidade v1](editorial-kit/README.md): três templates
HyperFrames — **Título editorial**, **Card de dados** e **Encerramento** —
com identidade compartilhada entre motores, exemplos sintéticos e preparação
local. Peças opacas 9:16 ou 16:9, para montagem no Concat. A identidade é uma
proposta para revisão; os três pedidos estão na categoria Animação da central.

[Vinte templates do editor anterior](biblioteca/README.md), portados para o
Remotion atual: Editorial, Estúdio, Impacto, Impacto Dinâmico, Teatro Retrô,
Foco Total, Editorial Artístico, Túnel Narrativo, Caderno Editorial (claro e
dark), Cards Fluidos, Contraste Cinético, Cinético Estratégico (com e sem fala),
Percurso Editorial, Pin 129, Diorama Telejornal, Diorama 01 e variações do Impacto.
Pedido na central: Animação → Biblioteca de templates de motion.

## Legendas

[Editorial misto · 12 combinações](legendas/editorial-misto-12-combinacoes/README.md):
estilos de legenda (composições `CaptionTrack`/`CaptionCatalog` da biblioteca).
Referência de tipografia: [catálogo de legendas](../aprendizado/CATALOGO-TIPOGRAFIA-LEGENDAS.md).

[Podcast Impacto](legendas/podcast-impacto/README.md): corte de podcast 9:16 com legendas em
Bebas Neue, ênfases em Anton empilhadas, combinações editoriais, câmera (zoom de entrada, cortes,
push-in, punch-in, saída) e trechos negativos em preto e branco. Aplicado ao vivo no FilmCraft;
aprovado numa amostra real em 24/10/2026, com exemplo sintético.

## Listar Templates

Quando o usuário escrever **"Listar Templates"**, o agente lê este arquivo e
`motion/remotion/templates/biblioteca/indice.json` (ou roda
`python scripts/biblioteca_motion.py listar`) e responde com todos os templates,
agrupados como acima, explicando cada um em uma ou duas frases: o visual, quando
usar, o formato e se já foi testado nesta versão. Termina perguntando qual usar
e em qual vídeo.

## Como escolher

1. **Na central** (`ABRIR-CENTRAL.ps1`): busque "template" em Pedidos prontos,
   adicione o pedido, preencha a pasta do vídeo e copie o pedido para o chat.
2. **No chat**: "Listar Templates" ou "use o template X neste vídeo". O agente
   monta o plano, gera a amostra e pede revisão antes de qualquer entrega.
3. **Pelo arquivo**: copie o exemplo do template e rode o script indicado no README dele.

A aba Templates da central guarda combinações de pedidos no navegador; não é
a mesma coisa que estes templates de vídeo.

Para criar um template novo: componente(s) em `motion/`, exemplo sintético,
README nesta pasta, pedido em `central/catalog.json` e uma linha neste índice.
Guias de aprendizado do editor anterior: [docs/aprendizado](../aprendizado/).
