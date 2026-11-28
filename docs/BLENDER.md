# Blender na pipeline

Fluxo autorizado pelo usuário em 19/10/2026: escolher os motores conforme a
cena, sem exigir nova decisão técnica a cada etapa. Blender cria **elementos,
personagens e textos 3D**; Remotion/HyperFrames compõem renders 3D com títulos,
cards e motions 2D; **Concat junta e finaliza tudo**. Uma cena simples pode ir
direto do Blender ao Concat. Não precisa passar pelos três criadores.

Concat continua sendo o único editor de montagem. Não usar o Video Sequence
Editor do Blender como substituto, nem transformar a central em outro editor.
A liberdade de escolher motores não dispensa a revisão humana da amostra atual.

## Preparação local

```powershell
PREPARAR-MOTION.ps1 -Engine Blender
python scripts/blender_motion.py doctor
```

O comando confere uma instalação existente; não baixa nem instala Blender.
Busca no PATH e em Program Files/Blender Foundation. Use `BLENDER_EXECUTABLE`
ou `python scripts/blender_motion.py --blender CAMINHO doctor` para selecionar
um executável. `-Engine Todos` prepara Remotion/HyperFrames e verifica Blender;
`Ambos` mantém o significado anterior (Remotion + HyperFrames).

Os comandos de cena usam background, factory-startup, autoexec desativado,
modo offline e um perfil isolado `.blender-user/` dentro da cópia de trabalho.
Não carregam nem alteram add-ons/configurações pessoais. Sem API Tripo, sem
serviços externos e sem custo de geração de modelos neste recorte.

## Blender ao vivo pelo MCP (modo interativo)

Além do fluxo headless acima, o Claude Code tem o servidor MCP
[MCP for Blender](https://github.com/ahujasid/mcp-for-blender) (pacote PyPI
`mcp-for-blender`, antigo `blender-mcp`) registrado no escopo do usuário como
`Blender`. Ele controla o **Blender aberto na janela**, com o perfil pessoal,
via socket local `localhost:9876`. Use-o para criar e ajustar cenas olhando o
resultado (`look`), montar personagens/textos 3D sob medida e iterar com o
usuário. O fluxo headless continua sendo o caminho reprodutível de render.

Instalação/atualização (uma vez por versão do Blender; rode com o Blender fechado):

```powershell
uvx mcp-for-blender@latest install-addon
uvx mcp-for-blender addon-paths
```

No Blender: Edit → Preferences → Add-ons → ativar **Interface: MCP for Blender**;
na Viewport 3D, tecla N → aba **MCP for Blender** → **Start MCP Server**. No chat,
comece por `get_addon_status` e `get_scene_info`. Depois de atualizar o pacote
ou o addon, reinicie o Blender e o Claude Code.

Configuração em `~/.claude.json` (fora do Git): `uvx mcp-for-blender` com
`BLENDER_HOST=localhost`, `BLENDER_PORT=9876` e `DISABLE_TELEMETRY=true`.
Mantenha a telemetria desligada e o servidor só em localhost: o socket não tem
autenticação e executa Python arbitrário.

Regras deste projeto para o MCP:

- Salve o `.blend` do usuário antes de mutações; trabalhe numa cópia nova em
  `Renders/<projeto>/` ou `projetos/`, nunca sobre originais.
- Poly Haven, Sketchfab, Poly Pizza e `generate_3d` (Hyper3D, Hunyuan, Tripo,
  Meshy, World Labs) são serviços externos: só com pedido explícito do usuário
  para aquela cena. Nunca envie mídias pessoais como referência de geração.
  `generate_3d` pode consumir créditos. Chaves ficam nas preferências do addon
  ou em variáveis de ambiente, nunca no repositório ou no chat.
- Entrega: salve `cena.blend` e renderize a sequência PNG (RGBA quando houver
  sobreposição) numa pasta nova; codifique com `blender_motion.py amostra` ou
  ffmpeg `h264_nvenc`, componha em Remotion/HyperFrames se preciso e finalize
  no Concat. A revisão humana da amostra continua obrigatória.
- Em timeout, confira o estado com `get_scene_info`/`look` antes de repetir.

## Três fixtures de partida

| Plano em `motion/blender/templates/` | Conteúdo |
| --- | --- |
| `editorial-3d.json` | Sinal abstrato de três colunas com movimento de rotação |
| `personagem-3d.json` | Personagem procedural simples que acena; articulação por pivôs |
| `texto-3d.json` | Palavra CRIE extrudada com rotação e luz de área |

As três são sintéticas, silenciosas, 960×540, 24 fps, 4 s e 96 frames.
Também aceitam 1920×1080, 540×960 e 1080×1920, 24/30/60 fps e duração de
2 a 15 s em frames inteiros. Usam a identidade editorial aprovada; isso não
aprova automaticamente essas novas animações. Personagem é uma base de teste,
sem rig humano completo, captura de movimento ou sincronização labial.

```powershell
python scripts/blender_motion.py validar motion/blender/templates/editorial-3d.json
python scripts/blender_motion.py preparar motion/blender/templates/editorial-3d.json --pasta Renders/meu-3d/elementos
python scripts/blender_motion.py renderizar --pasta Renders/meu-3d/elementos
python scripts/blender_motion.py amostra --pasta Renders/meu-3d/elementos --saida Renders/meu-3d/elementos-amostra.mp4
```

Troque o plano e a pasta para personagem/texto. O preparador preserva
`cena.blend`, plano, script da cena, fontes locais, tokens e manifesto com
hashes. O render cria `frames/0001.png` em diante. O último comando somente
codifica essa sequência em MP4; não monta nem altera uma timeline. Nunca
sobrescreve saída, pasta ou sequência existente. Se houver timeout, confira o
processo e os frames; não repita a mutação às cegas. Use nova versão de pasta.

`fontFiles` no plano permite fontes TTF/OTF locais para `display`, `sans`,
`mono`, relativas ao plano. Sem override, copia fontes existentes do Windows.
Fontes não acompanham o Git. O `.blend` guarda as fontes empacotadas.

## Compor com os motores 2D

MP4 opaco local, com fps/dimensões iguais aos da composição:

```powershell
python scripts/preparar_blender_comp.py --video Renders/meu-3d/elementos-amostra.mp4 --pasta Renders/meu-3d/hyperframes --motor hyperframes
motion/hyperframes/node_modules/.bin/hyperframes.cmd check Renders/meu-3d/hyperframes
motion/hyperframes/node_modules/.bin/hyperframes.cmd render Renders/meu-3d/hyperframes --fps 24 --output Renders/meu-3d/hyperframes-amostra.mp4

python scripts/preparar_blender_comp.py --video Renders/meu-3d/elementos-amostra.mp4 --pasta Renders/meu-3d/remotion --motor remotion
```

Para renderizar a cópia Remotion, dentro de `motion/remotion`, use a composição
`BlenderComposite` e o caminho absoluto do `props.local.json` gerado:

```powershell
npx remotion render src/index.ts BlenderComposite --props CAMINHO_ABSOLUTO_PROPS --output CAMINHO_ABSOLUTO_AMOSTRA_MP4
```

Os templates de composição demonstram uma mídia Blender e uma camada 2D
animada por cima, sem áudio duplicado. O preparador deriva dimensões, fps e
quantidade de frames com ffprobe, congela o MP4 e registra o SHA256 da origem.
Remotion guarda a mídia em `public/motion-assets/blender/`, ignorada pelo Git.
O selo é apenas uma demonstração; adapte os fontes ao projeto real.

## Alfa e finalização

`transparent: true` gera PNG RGBA. O comando `amostra` recusa MP4 nessa opção,
pois H.264 não preserva alfa. Para sobrepor um elemento/personagem sobre vídeo,
componha a sequência RGBA num criador de motion e valide a transparência antes
de gerar o clipe opaco final. O preparador de composição deste recorte aceita
somente MP4 opaco; não é um importador automático de sequência RGBA. Não tratar
fundo preto como transparência nem prometer suporte de alfa do Concat sem teste.

Importe os clipes resultantes no Concat pela janela ou pela API de
`docs/CLI.md`; posicione, junte com a fala, ajuste transições e áudio e exporte
uma amostra. `.blend` e fontes 2D preservam a editabilidade; MP4 não se converte
em objetos 3D ou camadas nativas do Concat. Nunca usar vídeos pessoais como
fixture nem publicar modelos, fontes ou pacotes privados.

Referência: [argumentos oficiais da CLI Blender](https://docs.blender.org/manual/en/4.2/advanced/command_line/arguments.html).
Compatibilidade deste recorte conferida na instalação local Blender 5.1.2.

## Caderno Dark com Blender

`motion/blender/caderno_bancada.py` gera uma escala com trastes esquemáticos:
120 PNGs RGBA, 900×600, 30 fps e um `.blend`. É uma ilustração de volume,
sem medidas e sem pretensão de reproduzir um produto específico. Execute
com as mesmas flags/perfil isolado do fluxo acima e `-- --pasta NOVA_PASTA`.

A composição Remotion `CardsCadernoBlender` reutiliza o componente original
de cards e a paleta do Caderno Dark. Recebe `video`, `blenderFrames`, `duration`,
`title`, `label`, `stage` e `sections` opcionais (`from`, `stage`). Mídias ficam
em `public/local/` e os caminhos das props começam em `local/`. De 4 a 30 s,
1080×1920, 30 fps; cada seção precisa de ao menos 4 s. O vídeo horizontal fica
contido em uma moldura para preservar a região de trabalho, sem corte lateral.
Legendas de fala só devem ser adicionadas quando houver transcrição confiável.

Monte os trechos no Concat primeiro, componha o clipe e os PNGs no Remotion,
devolva a peça ao Concat e gere uma amostra para revisão. Preserve os templates
anteriores e os planos/fontes dessa nova versão. Valide código com fixtures
sintéticas antes de aplicar a vídeos reais.
