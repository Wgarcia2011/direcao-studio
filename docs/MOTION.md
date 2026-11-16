# Concat + Blender + Remotion + HyperFrames

Concat é o editor de montagem e finalização. Blender cria elementos,
personagens e texto 3D. Remotion e HyperFrames criam motion 2D e compõem os
renders 3D quando necessário. Escolha os motores conforme cada cena, sem
obrigar o uso de todos. O usuário autorizou essa escolha técnica livre.

A central salva `engine`: `remotion`, `hyperframes`, `blender`, `both` ou `all`.
`both` mantém seu significado anterior (Remotion + HyperFrames); `all` permite
combinar os três criadores conforme a necessidade. O bloco pode indicar
`auto`, `remotion`, `hyperframes`, `blender` ou `concat`. A escolha explícita
do projeto continua tendo prioridade; Concat junta e finaliza todos os clipes.

Leia [Blender na pipeline](BLENDER.md). A sequência PNG do Blender pode ir ao
Remotion/HyperFrames; MP4 opaco pode entrar direto no Concat. `.blend` e fontes
dos motions ficam preservados. Transparência exige conferência real dos canais.

Execute `PREPARAR-MOTION.ps1 -Engine Ambos` para instalar e verificar os dois;
também aceita Remotion ou HyperFrames. Precisa de Node 22+ e acesso à internet
na instalação. Navegador do renderer pode exigir um download adicional.

Pontos de partida sintéticos em `motion/remotion` e `motion/hyperframes` não
são vídeos aprovados nem substituem a adaptação editorial. Copie o ponto de
partida para a pasta local do projeto antes de adaptá-lo. Use tempos medidos,
dimensões e fps iguais aos do projeto Concat e preserve seus arquivos fonte.

Remotion, dentro da cópia do projeto:

```powershell
npm ci
npm run lint
node build-player.cjs
npm run render -- --output 'C:/Users/SEU_USUARIO/Videos/Concat/cena-remotion.mp4'
```

Se mover a cópia, ajuste o destino do build-player.cjs para a pasta local de
prévia; o arquivo fornecido reconstrói a prévia técnica da central do repositório.
Depois de preparar o Remotion, `/motion-preview.html` na central mostra apenas
o exemplo sintético em um Player de leitura. Não é outro editor de montagem.

HyperFrames, dentro da cópia do projeto:

```powershell
npm ci
npm run lint
npm run check
npm run render -- --output 'C:/Users/SEU_USUARIO/Videos/Concat/cena-hyperframes.mp4'
```

Renderize uma amostra primeiro. A entrega completa requer aprovação humana
da versão atual. Os scripts npm são ferramentas de baixo nível; não aplicam
o portão do cliente Concat. Não execute renders de vídeos pessoais para testes.

Importe os MP4s na biblioteca do Concat, pela janela ou `media.import`, e
posicione-os na timeline nos intervalos planejados. Importe não significa
posicionar automaticamente. A edição dos elementos internos continua nos
fontes do motor escolhido: um MP4 é um clipe, não camadas de texto nativas.

As bases usam fundo opaco para compatibilidade em cenas de tela cheia. Para
compor sobre um apresentador, valide codec com alfa e suporte de importação;
não trate preto como transparência. Evite repetir voz, trilha ou legenda ao
combinar cenas de motores diferentes. Recursos e licenças dos frameworks
continuam sujeitos aos termos dos seus distribuidores.

## Kit editorial e identidade compartilhada

O [Kit editorial](templates/editorial-kit/README.md) acrescenta título,
card de dados e encerramento em HyperFrames. `motion/identity/editorial-v1/`
contém DESIGN.md e tokens.json; o adaptador Remotion em `src/identity.ts`
consome os mesmos tokens sem alterar templates anteriores. Os exemplos são
sintéticos, silenciosos e opacos; montagem e entrega continuam no Concat.

## Direção editorial de película

Para direção editorial de arquivo, película, tipografia sincronizada e tela
dividida, consulte a [adaptação editorial](../skills/direcao-studio/references/editorial-film-edit.md).
O [template Editorial Film](templates/editorial-film/README.md) prepara cópias
adaptadas dos módulos privados e renderiza a peça para importação no Concat.

## Template básico de lower thirds

Use [Lower third básico](templates/lower-third-basico/README.md) como padrão
formal 16:9 para nomes, cargos, logo e foguete discreto. O componente Remotion
`LowerThirdBasico` recebe os parâmetros do JSON; a central inclui um pedido
específico na categoria Identificação. Assets e dados pessoais ficam locais.

## Template short editorial 9:16

[Short editorial 9:16](templates/short-editorial-9x16/README.md) monta um short
vertical de entrevista com cinco tipos de cena (Remotion: pergunta, meta,
fechamento; HyperFrames: mosaico, contraste), legenda palavra a palavra e
transições nativas do Concat, a partir de um plano JSON e de
`scripts/short_editorial.py`. Veja também o [índice de templates](templates/README.md).

## Biblioteca de templates do editor anterior

A [biblioteca](templates/biblioteca/README.md) traz vinte templates de motion
portados para `motion/remotion/src/biblioteca/`, com exemplos neutros em
`motion/remotion/templates/biblioteca/` e o script `scripts/biblioteca_motion.py`
(listar, assets, preparar, renderizar, contraste, aplicar). Ilustrações, fontes e
marca ficam em `motion/remotion/public/` local, fora do Git.
