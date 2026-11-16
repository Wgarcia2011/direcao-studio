# Guia de pedidos de edição

Biblioteca própria de prompts com campos genéricos. Pode ser usada com a skill `meia-briefing-de-edicao` ou copiada diretamente para uma conversa. Não depende de painel, assinatura ou pacote comercial. A skill organiza o pedido; ferramentas de edição dependem do ambiente disponível.

## Comece aqui

1. Escolha um pedido abaixo e substitua os campos que souber.
2. Anexe os materiais ou informe caminhos acessíveis ao assistente. Um caminho no seu computador não dá acesso ao Claude no navegador.
3. Diga se quer somente planejamento, uma amostra ou uma revisão.
4. Confira as decisões e a amostra antes da entrega final.

Para chamar depois de instalada:

```text
Use a skill meia-briefing-de-edicao para preparar o briefing deste vídeo.
Quero somente o planejamento. Use os arquivos e as informações que forneci.
Pergunte apenas o que for indispensável e deixe os demais pontos como pendentes.
```

No Claude Code: `/meia-briefing-de-edicao` seguido do pedido. No Codex: `$meia-briefing-de-edicao`, quando instalada em uma pasta de skills reconhecida. Para instalação, leia [o texto pronto](../INSTALAR-PELO-CLAUDE.md).

## Campos para preencher

Não é necessário preencher todos. Apague os opcionais sem uso; escreva “a definir” onde precisar de ajuda. Nunca substitua uma lacuna por uma oferta inventada.

| Campo | O que informar |
| --- | --- |
| `[ARQUIVO_ORIGINAL]` | Nome exato do vídeo ou anexo |
| `[MATERIAIS]` | Vídeos, logos e imagens disponíveis e permitidos |
| `[OBJETIVO]` | O que o vídeo deve comunicar |
| `[PUBLICO]` | Para quem é a mensagem |
| `[MENSAGEM]` | Ideia principal que deve permanecer |
| `[DESTINO]` / `[FORMATO]` | Canal e proporção desejados |
| `[DURACAO]` | Duração desejada ou limite |
| `[CTA]` | Ação final, se houver e estiver confirmada |
| `[REFERENCIA]` | Arquivo ou link e o aspecto a aproveitar |
| `[ESTILO]` | Critérios visuais, cores e restrições |
| `[TRECHO]` | Frase ou intervalo já conferido |
| `[MOTOR]` | Remotion, HyperFrames ou ambos, se houver motion |
| `[SAIDA]` | Pasta ou nome proposto para os resultados |

Informações comuns a todos os pedidos: preservar sentido e originais; não inventar fatos, falas ou tempos; não afirmar que um arquivo foi analisado sem acesso a ele. Música, imagens geradas e versões adicionais só entram se solicitadas. Pedir planejamento não autoriza renderização ou publicação.

## Biblioteca de prompts

### Planejar e organizar

**01 — Briefing inicial**
```text
Use a skill meia-briefing-de-edicao. Planeje a edição de [ARQUIVO_ORIGINAL]
para [PUBLICO], com objetivo [OBJETIVO] e mensagem [MENSAGEM].
Destino: [DESTINO], formato: [FORMATO], duração: [DURACAO].
Materiais: [MATERIAIS]. Entregue somente o briefing e as pendências essenciais.
```

**02 — Organizar os materiais**
```text
Confira [MATERIAIS] e organize uma lista de originais, apoios e referências.
Indique arquivos não acessíveis e ambiguidades. Não mova nem renomeie nada.
Depois proponha o que pode ser planejado com o material disponível.
```

**03 — Pedido ainda vago**
```text
Quero melhorar [ARQUIVO_ORIGINAL] para [DESTINO]. Minha intenção é [OBJETIVO].
Traduza isso em poucas decisões concretas de ritmo, enquadramento e texto.
Separe informações confirmadas, sugestões e dúvidas indispensáveis.
```

**04 — Adaptar uma referência**
```text
Analise [REFERENCIA] para orientar [ARQUIVO_ORIGINAL]. Quero aproveitar
[ESTILO]. Descreva critérios reproduzíveis de composição, ritmo e tipografia.
Não copie marcas ou textos exclusivos. Se não conseguir acessar, informe.
```

### Estrutura e fala

**05 — Selecionar um corte**
```text
Encontre em [ARQUIVO_ORIGINAL] um trecho coerente de até [DURACAO] sobre
[MENSAGEM]. Preserve o contexto. Justifique a seleção usando a fala real;
registre tempos somente se conferidos. Entregue o plano do corte.
```

**06 — Melhorar a abertura**
```text
Proponha uma abertura para [ARQUIVO_ORIGINAL] usando uma fala já existente
que apresente [MENSAGEM]. Não crie promessa nova. Mostre como ligar a
abertura ao restante sem distorcer o sentido. Ainda não edite.
```

**07 — Plano por blocos**
```text
Organize [ARQUIVO_ORIGINAL] em abertura, desenvolvimento e encerramento,
se essa estrutura fizer sentido. Para cada bloco, registre fala, função e
apoio visual permitido. Use [CTA] apenas se estiver confirmado.
```

**08 — Cortar repetições**
```text
Identifique pausas e repetições dispensáveis em [ARQUIVO_ORIGINAL].
Proponha cortes sem retirar ressalvas, mudar a intenção ou prejudicar
a compreensão. Marque os intervalos que conseguir verificar.
```

### Legendas e composição

**09 — Legendas legíveis**
```text
Planeje legendas para [ARQUIVO_ORIGINAL], em [FORMATO], com estilo [ESTILO].
Use até duas linhas por vez e preserve rosto e informações importantes.
Baseie o texto na fala real. Sem áudio acessível, deixe sincronização pendente.
```

**10 — Enquadramento**
```text
Avalie a adaptação de [ARQUIVO_ORIGINAL] para [FORMATO]. Proponha
enquadramentos que preservem rosto, gestos e texto relevante. Identifique
trechos em que o recorte perde informação antes de aplicar a mudança.
```

**11 — Títulos e ênfases**
```text
Sugira títulos curtos e palavras de ênfase para [TRECHO], coerentes com
[MENSAGEM]. Associe cada inserção à frase real e evite repetir toda a legenda.
Mantenha a área do rosto livre. Entregue apenas o plano visual.
```

**12 — Apoios visuais**
```text
Use somente [MATERIAIS] para propor apoios visuais em [ARQUIVO_ORIGINAL].
Explique a função de cada apoio e sua relação com a fala. Não gere nem
busque imagens adicionais. Liste o que falta, se algo for indispensável.
```

### Motion e amostra

**13 — Planejar motion opcional**
```text
Planeje uma inserção em [MOTOR] para [TRECHO], com estilo [ESTILO].
Ela será importada na montagem do Concat. Defina duração, formato e conteúdo
conforme a fala verificada. Confirme suporte de transparência antes de prometê-la.
```

**14 — Escolher um template disponível**
```text
Consulte os templates realmente disponíveis neste projeto e indique os que
combinam com [MENSAGEM] e [FORMATO]. Informe dependências e limitações.
Não trate uma referência estética como um preset instalado. Não renderize ainda.
```

**15 — Produzir amostra representativa**
```text
Com o briefing definido e as ferramentas disponíveis, produza uma amostra
curta de [TRECHO], incluindo fala, legenda e a inserção prevista. Salve em
[SAIDA] sem substituir originais. Apresente para revisão antes da entrega final.
```

**16 — Comparar duas direções**
```text
Proponha duas direções para [ARQUIVO_ORIGINAL]: uma discreta e outra com
mais ênfase visual, ambas respeitando [ESTILO]. Compare legibilidade e
adequação à mensagem. Entregue os planos, sem gerar duas edições completas.
```

### Revisar e entregar

**17 — Revisar a amostra**
```text
Revise a amostra [ARQUIVO_ORIGINAL] quanto a fala, cortes, legibilidade,
enquadramento e sincronização. Liste problemas por intervalo conferido,
com correção sugerida. Diferencie defeitos de preferências visuais.
```

**18 — Corrigir pontos específicos**
```text
Na amostra atual, ajuste [TRECHO] desta forma: [ESTILO]. Preserve o restante
já aprovado. Gere uma nova amostra para eu conferir as mudanças, mantendo
a versão anterior. Não exporte a entrega completa nesta etapa.
```

**19 — Preparar a entrega após revisão**
```text
Confira qual é a versão atual da amostra e se existe aprovação explícita
dela nesta conversa. Se estiver aprovada e a exportação estiver autorizada,
prepare a entrega em [FORMATO] para [SAIDA]. Caso contrário, apresente a
amostra pendente. Preserve os originais e os arquivos editáveis disponíveis.
```

**20 — Passar o trabalho para outra pessoa**
```text
Resuma o briefing, os arquivos usados, decisões aprovadas, pendências e
próxima ação de [OBJETIVO]. Inclua localização dos editáveis e da amostra
quando disponíveis. Não inclua credenciais nem dados pessoais desnecessários.
```

## Amostra sintética preenchida

Todos os nomes e falas abaixo são fictícios. Não há vídeo anexado nem análise de mídia real. Tempos, cortes exatos e sincronização continuam pendentes.

**Pedido:**
```text
Use a skill meia-briefing-de-edicao para planejar um Reels educativo de até
20 segundos, vertical 9:16, para pessoas que querem organizar a mesa.
Arquivo previsto: mesa-demo.mp4 (fictício, ainda não fornecido).
Fala fictícia: “Antes de começar, tire o que você não vai usar. Separe um
espaço para o trabalho de agora. No final, devolva cada coisa ao seu lugar.”
Quero visual limpo, legendas de até duas linhas, sem música nem motion.
Entregue somente o briefing. Não há oferta comercial nem CTA obrigatório.
```

**Exemplo de resultado esperado:**

| Item | Decisão |
| --- | --- |
| Intenção | Explicar três ações simples para organizar a mesa |
| Material | mesa-demo.mp4 ainda ausente; fala fictícia serve apenas ao plano |
| Formato | Reels 9:16, limite desejado de 20 segundos; viabilidade depende da gravação |
| Direção | Legendas de até duas linhas; texto fora do rosto e dos objetos relevantes |
| Sequência | Retirar itens → reservar espaço → guardar; usar as frases como marcadores |
| Preservação | Manter a ordem lógica e o sentido; sem acrescentar promessa comercial |
| Pendência | Receber e analisar o vídeo para conferir duração, enquadramento e tempos |
| Próxima ação | Conferir a mídia; nenhuma edição ou exportação foi solicitada |

Não é uma amostra de vídeo renderizada. É uma demonstração do briefing que a skill deve produzir com informações incompletas, sem fingir acesso a arquivos.
