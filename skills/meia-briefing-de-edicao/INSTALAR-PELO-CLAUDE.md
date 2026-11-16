# Instalar e chamar a skill no Claude

Pacote: `meia-briefing-de-edicao.zip`. Contém instruções, guia com 20 prompts, exemplo fictício e metadados para Codex. Não inclui editor, mídia, código comercial ou instalador executável.

## Texto pronto para enviar junto com o ZIP

Copie o bloco abaixo para o Claude e anexe o ZIP; se usar Claude Code sem anexos, informe onde salvou o arquivo. Substitua `[PASTA_DO_PROJETO]` pelo caminho do projeto quando houver acesso local.

```text
Quero usar a skill meia-briefing-de-edicao deste ZIP para planejar minhas
edições de vídeo. Leia o SKILL.md, o guia e as instruções de instalação.

Se você tem acesso de escrita ao meu projeto em [PASTA_DO_PROJETO], instale
somente a pasta meia-briefing-de-edicao dentro de .claude/skills/ desse
projeto. Confira antes se já existe uma versão: se for igual, reutilize;
se for diferente, preserve uma cópia de segurança fora da pasta de skills
antes de atualizar. Não altere outras skills nem configurações globais.
Valide os arquivos e referências e informe o caminho instalado.

Se você está no Claude do navegador, sem acesso ao meu projeto, me oriente
a adicionar este ZIP em Customize > Skills. Não diga que instalou de forma
persistente apenas por ter lido o anexo. Se a instalação não estiver
disponível, use as instruções nesta conversa e explique essa limitação.

Depois, mostre como chamar a skill e demonstre o briefing com o exemplo
fictício do guia. Não instale editores nem edite vídeos durante a instalação.
```

## Claude no navegador ou aba de chat

Na interface atual, abra **Customize > Skills**, clique em **+**, **Create skill** e **Upload a skill**. Envie o ZIP e ative a skill. É necessário habilitar execução de código e criação de arquivos; em contas de equipe, a disponibilidade também depende das configurações da organização. Anexar o ZIP em uma conversa permite consultar o conteúdo quando a ferramenta consegue abri-lo, mas não confirma instalação persistente.

Depois de ativar:

```text
Use a skill meia-briefing-de-edicao para preparar o briefing do vídeo que
anexei. Quero um Reels de até 30 segundos. Comece pelo planejamento.
```

## Claude Code com acesso ao projeto

A estrutura instalada deve ser:

```text
.claude/skills/meia-briefing-de-edicao/
  SKILL.md
  INSTALAR-PELO-CLAUDE.md
  references/GUIA-DE-PEDIDOS.md
  agents/openai.yaml
```

Evite uma pasta duplicada `meia-briefing-de-edicao/meia-briefing-de-edicao`.
Abra o Claude Code na raiz do projeto e use:

```text
/meia-briefing-de-edicao Prepare o briefing do meu vídeo para um Reels.
```

Se não aparecer, confira a localização e o nome `SKILL.md` e abra uma nova sessão no projeto. Uma pasta pessoal `~/.claude/skills/` também é suportada, mas este pacote orienta instalação apenas no projeto escolhido.

## Conferência após instalar

- A pasta contém os quatro arquivos listados e o guia abre pelos links locais.
- A skill mantém campos desconhecidos como pendentes e usa o exemplo fictício sem alegar ter assistido a um vídeo.
- No Direção Studio, respeita Concat, a escolha de motor opcional e aprovação da amostra atual antes da exportação final pelo chat.
- Sem ferramentas de edição, entrega planejamento e informa as limitações de acesso.

No repositório Direção Studio, a fonte mantida está em `skills/meia-briefing-de-edicao/`; copie essa pasta completa para o local de descoberta do assistente. No Codex, o local de projeto é `.agents/skills/`. O arquivo `agents/openai.yaml` é metadado para Codex; o fluxo Claude depende de `SKILL.md` e suas referências.

Documentação oficial consultada em 17/10/2026: [Skills no Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) e [Skills no Claude Code](https://code.claude.com/docs/en/skills). Nomes dos menus podem variar com a versão.
