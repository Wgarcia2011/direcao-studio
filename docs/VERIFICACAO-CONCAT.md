# Verificação da migração — 16/10/2026

- 11 testes Python aprovados: cliente JSON-RPC autenticado, eventos de exportação,
  conexão encerrada sem retry, token protegido, revisão exigida pelo cliente,
  catálogo e limite de exposição do servidor da central.
- API local real consultada: Concat 0.2.7, contrato 0.2, JSON-RPC e eventos.
  A preferência enabled salva por outra janela não impede conexão autenticada
  com a instância que já está servindo.
- Executável existente, sem alteração, passou `--smoke` com exit code 0.
  O botão da central abriu a janela nativa original.
- Remotion: `npm run lint` (TypeScript) e reconstrução `node build-player.cjs`
  aprovados. Player usa a mesma composição que o renderizador.
- HyperFrames: lint sem erros/avisos; check sem problemas de execução, layout
  e movimento; nove amostras de layout e 10/10 verificações de contraste AA.
- Central conferida no navegador em janelas PC de 1440 e 927 pixels, sem
  overflow horizontal. Testados seleção dos motores, motor por bloco, montagem
  do pedido, gravação de template, recuperação do rascunho após reload e
  importação de um backup com restauração/combinação dos templates.
- Revisão independente da interface pediu proteção de rascunho e restauração
  dos templates; ambos corrigidos e reavaliados como resolvidos.
- Integridade dos 887 arquivos upstream preservada. Auditoria dos arquivos
  rastreados sem mídias, modelos, dependências, executáveis ou pacote privado.

O editor Rust completo não foi recompilado nesta máquina: não havia toolchain
Rust instalado. A migração preserva os fontes, usa o executável oficial já
existente e inclui CI para testes Rust de core/projeto. Nenhum vídeo pessoal
foi usado como teste, convertido ou exportado nesta migração. As bases motion
são exemplos sintéticos; não representam a conversão de todos os efeitos da
skill comercial ou dos projetos antigos.

## Atualização para 0.2.13 — 28/11/2026

- MSI oficial `Concat-0.2.13-windows-x86_64.msi` com SHA256 conferido contra o
  digest publicado no release (`C4548F52…FFE4D`), extraído ao lado da 0.2.7,
  que foi preservada. `portable/` copiado (configurações, modelos), sem logs.
- API real: `version` respondeu Concat 0.2.13, contrato 0.2, capacidades
  `events`, `captions`, `models`, `speech`, `json-rpc`; o token existente foi aceito.
- Fluxo sintético pela API: `project.create`, `media.import`, `edit.apply`
  (`addTextClip`), `project.save`, `preview.frame` e `project.close` sem erro.
- Novidades relevantes desde 0.2.7: servidor MCP embutido (`concat --mcp`),
  `concat --schema` com o contrato em JSON Schema, lock de um processo por
  pasta de projeto e recusa de tokens fracos. JSON-RPC sem mudança declarada.
- O snapshot de fontes em `editor/` continua sendo o do commit `afe8383`.
