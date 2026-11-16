---
name: direcao-studio
description: Planeje e edite vídeos no Direção Studio com Concat como editor visual e motions em Remotion, HyperFrames ou ambos. Use para pedidos, pré-montagem, edição por chat, templates e adaptação local do EDIT IA PRO.
---

# Direção Studio

Leia CLAUDE.md e docs/CLI.md na raiz do projeto. A central abre com
ABRIR-CENTRAL.ps1. Os dados de pré-montagem não são um documento Concat:
são instruções editoriais a conferir contra os arquivos reais.

## Escolha de criação

Para formular ou esclarecer o pedido, use a [skill de briefing](../meia-briefing-de-edicao/SKILL.md)
e sua biblioteca de prompts, preservando decisões já aprovadas.

O plano exportado pela central contém `engine`: `remotion`, `hyperframes`,
`blender`, `both` ou `all`. Cada bloco também pode ter `engine`: `auto`,
`remotion`, `hyperframes`, `blender` ou `concat`. O usuário autorizou escolher
os motores conforme a cena: Blender para elementos, personagens e texto 3D;
Remotion/HyperFrames para compor; Concat junta e finaliza. Se o plano limitar
explicitamente um motor, respeite essa escolha. Em `both`, divida as cenas
entre Remotion e HyperFrames (significado anterior preservado) e registre
qual produz cada asset. Não duplique renders sem uma finalidade de comparação.
Se um bloco contrariar uma escolha global restrita, explique a combinação antes
de gerar. Em `all`, decida por cena, sem obrigar o uso dos três motores.

Concat é o único editor de montagem na tela. Use seu documento, comandos,
histórico e exportação para a edição principal. Remotion e HyperFrames criam
peças visuais importáveis; não substitua a montagem por outro editor.

- Remotion: leia remotion-best-practices e as referências de criação/markup/render.
  Animações determinísticas por frames, dimensões/fps iguais ao projeto de destino.
- HyperFrames: leia hyperframes, hyperframes-core, hyperframes-cli e a skill
  de domínio pertinente. Preserve o contrato de timeline pausada e mídias locais.
- Ambos: leia as duas rotas e mantenha tempos absolutos do mesmo plano; cada
  asset tem intervalo, duração, motor, parâmetros, caminho e status de revisão.
- Blender: leia `docs/BLENDER.md`. Use `scripts/blender_motion.py` com perfil
  isolado e as fixtures em `motion/blender/templates/`; preserve `.blend`,
  fontes, PNGs e plano. `scripts/preparar_blender_comp.py` prepara composição
  de MP4 opaco em Remotion/HyperFrames. Alfa precisa de validação própria.

Use os pontos de partida em motion/. Leia docs/MOTION.md para instalar e
verificar. Troque os textos/tempos sintéticos pela fala real antes de usar.
MP4 opaco serve a cenas de tela cheia. Não prometa sobreposição transparente
sem verificar codec/alfa tanto no arquivo quanto na importação do Concat.
Não duplique a voz nem legendas ao importar assets. Preserve editabilidade
guardando os fontes da peça; um MP4 importado não vira camadas nativas.

## Material privado EDIT IA PRO

Quando existir, a cópia privada fica em
`skills-locais/edit-ia-pro/editor-video/`. Leia o SKILL.md e as referências
somente da etapa necessária. Use como repertório editorial: seleção de tomadas,
plano por blocos, rosto livre, elementos na palavra certa e revisão de som.
Se o pacote não existir neste computador, use o fluxo documentado no projeto.
Não execute seu instalar.py/install.py: eles alteram skills globais e dependem
do motor antigo. Não copie o pacote comercial para o GitHub.

As regras de motor único, seleção de criador de motion e aprovação humana deste
projeto prevalecem sobre as sugestões do pacote original. Seu “modo automático”
não autoriza exportação final sem a aprovação exigida pelo projeto. Respiros e
tomadas são decisões a conferir na fala, não remoções automáticas universais.

## Entrega

Apresente plano e amostra. Após aprovação explícita da amostra atual, conclua a
montagem no Concat, confira a entrega e exporte. Use fixtures sintéticas para
testes de código. Nunca versione vídeos, modelos, tokens ou materiais privados.

## Direção editorial de película

Para pedidos de visual editorial de arquivo, película, grão, bloom, tipografia
cinética ou apresentador em tela dividida, consulte
[references/editorial-film-edit.md](references/editorial-film-edit.md).
O pacote local `skills-locais/editorial-film-edit/` é uma referência parcial:
não contém os guias e mídias citados em seu SKILL.md nem um projeto renderizável.
Para executar, use `docs/templates/editorial-film/README.md`,
`motion/hyperframes/templates/editorial-film/demo.json` e `scripts/editorial_film.py`.
O preparador gera um projeto HyperFrames local a partir dos módulos privados;
renderize a amostra e importe o MP4 opaco no Concat. Aceita fotos, não vídeo,
nos painéis. Preserve o briefing, o áudio da montagem e a revisão humana.

## Lower thirds básicos

Para identificações formais, comece por `docs/templates/lower-third-basico/README.md`
e `motion/remotion/templates/lower-third-basico.json`, composição Remotion
`LowerThirdBasico`. Adapte nomes, cargos, logo, foguete e tempos ao projeto.
A identificação principal aceita uma linha de especialidade; convidados têm
faixas independentes. Preserve quadro inteiro, rosto livre e voz única.
O exemplo é sintético: não reutilize nomes ou tempos de outro episódio.

## Short editorial 9:16

Para shorts verticais de entrevista com motion, use `docs/templates/short-editorial-9x16/README.md`
e o exemplo `motion/remotion/templates/short-editorial-9x16.json`. Escolha trechos que
começam e terminam em pausas, confira os cortes de câmera (`shots`) e mantenha o plano
do episódio como `*.local.json` na pasta MOTION do vídeo. Rode `scripts/short_editorial.py`
(validar, preparar, renderizar, montar, amostra) e revise quadros-chave antes de entregar.
Os templates disponíveis estão em `docs/templates/README.md`; ofereça-os quando o pedido combinar.

## Kit editorial · identidade v1

Para título editorial, comparação de percentuais ou encerramento com identidade
compartilhada, leia `docs/templates/editorial-kit/README.md`. Os três exemplos
estão em `motion/hyperframes/templates/editorial-kit/`; use
`scripts/editorial_kit.py` (validar, preparar, verificar, amostra). São peças
HyperFrames, opacas e silenciosas, para montagem no Concat. A identidade em
`motion/identity/editorial-v1/` foi aprovada com as três amostras em 19/10/2026,
conforme `docs/templates/editorial-kit/APROVACAO.json`; o adaptador
Remotion consome seus tokens sem mudar os templates anteriores. Dados
sintéticos precisam manter a indicação de demonstração. Fontes e renders
permanecem locais; aprovação da amostra continua humana.

## Listar Templates

Se o usuário pedir "Listar Templates", leia `docs/templates/README.md` e
`motion/remotion/templates/biblioteca/indice.json`, liste todos os templates
agrupados (principais, biblioteca de motion, legendas) e explique cada um em
1–2 frases: visual, quando usar, formato e se foi testado nesta versão. Para usar
um template da biblioteca, siga `docs/templates/biblioteca/README.md` e o script
`scripts/biblioteca_motion.py` (preparar, contraste, aplicar). Assets, fontes e
marca são locais (`biblioteca_motion.py assets`); nunca versione mídia pessoal.
