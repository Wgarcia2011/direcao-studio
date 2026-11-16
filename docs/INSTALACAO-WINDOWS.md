# Instalação em outro computador Windows

Este guia instala o conteúdo público do Git. Projetos pessoais, vídeos,
renders, fontes, modelos de IA, tokens e o pacote comercial privado não
acompanham o clone. Dependências e modelos públicos são obtidos separadamente.
Não copie `config.local.json` nem `portable/settings.json` de outra pessoa.

## Antes de começar

Use Windows x64. Confira RAM e espaço livre antes de baixar modelos ou
renderizar. Reaproveite ferramentas compatíveis já existentes:

- Git para obter o código.
- Python 3.11+ para a Central, API e testes. O ambiente de IA documentado usa 3.11.
- Node.js 22+ e npm para Remotion/HyperFrames.
- FFmpeg e ffprobe no PATH para análise e codificação.
- Blender para as cenas 3D; o recorte foi conferido localmente com 5.1.2.

Instale ferramentas ausentes por suas distribuições oficiais. Não é preciso
compilar o editor Rust para usar o aplicativo oficial. Se houver restrição de
acesso ao GitHub, autentique sua própria conta sem colar credenciais no chat.

## Obter e instalar

Na pasta escolhida para guardar o projeto:

```powershell
git clone https://github.com/Wgarcia2011/direcao-studio.git
cd direcao-studio
```

Leia `AGENTS.md`, `CLAUDE.md`, `README.md` e `docs/CLI.md` antes dos próximos
comandos. Se já houver um clone, confira origem, branch e alterações locais
antes de atualizar; não descarte arquivos existentes.

```powershell
powershell -ExecutionPolicy Bypass -File .\INSTALAR.ps1
powershell -ExecutionPolicy Bypass -File .\INICIAR.ps1
powershell -ExecutionPolicy Bypass -File .\ABRIR-CENTRAL.ps1
```

O instalador verifica o SHA256 e extrai a distribuição oficial do Concat.
Distribuição existente exige `-ExecutavelLocal` conforme o README. Concat é
o único editor; a Central planeja. Não inicie o editor web antigo.

## Motions, análise e IA

Depois de instalar Node.js e Blender:

```powershell
powershell -ExecutionPolicy Bypass -File .\PREPARAR-MOTION.ps1 -Engine Todos
python scripts/blender_motion.py doctor
```

`Todos` prepara Remotion/HyperFrames e verifica Blender; não instala o Blender.
Use `Ambos` para preparar só os dois motores 2D. Navegadores dos renderizadores
podem exigir download adicional. Consulte `docs/MOTION.md` e `docs/BLENDER.md`.

Para semântica e diarização, siga `docs/LOCAL_AI.md`: o preparador baixa modelos
públicos e o runtime CPU para `.models/local-ai`, com alguns GB de download.
Crie o ambiente isolado e instale `requirements-local-ai.txt` nesse ambiente.
O serviço deve permanecer em localhost; não requer PyTorch/CUDA nesse fluxo.

Transcrição é uma etapa separada: `docs/VIDEO_AI_PIPELINE.md` usa
`faster-whisper` e um modelo CTranslate2 local. O pipeline não baixa esse
modelo automaticamente. Disponibilize um modelo público compatível e registre
seu caminho, ou use uma transcrição JSON existente. Não declare transcrição
instalada apenas porque o modelo semântico foi baixado.

As skills públicas auxiliares já presentes em `.agents/skills` acompanham o
clone. A skill de briefing fica em `skills/meia-briefing-de-edicao`; para a
descoberta pelo Codex, copie a pasta completa para `.agents/skills`, preservando
qualquer versão existente. Seu guia explica o procedimento. Templates que usam
assets locais ou módulos privados continuam dependendo desses materiais;
consulte o README específico em vez de substituir silenciosamente os assets.

## Conferir antes de usar

```powershell
python -m unittest discover -s tests -p 'test_*.py'
python scripts/auditar-publicacao.py
python scripts/verificar-upstream.py
```

Execute `npm.cmd run lint` em `motion/remotion`; em `motion/hyperframes`,
execute `npm.cmd run lint` e `npm.cmd run check`. Use fixtures sintéticas.
Testes de protocolo não substituem a conexão real com a versão instalada.

Para editar pelo chat, habilite o servidor local nas configurações do Concat
e execute `python scripts/concat_rpc.py version`. Nunca imprima o token.
Feche o projeto na janela antes de editá-lo pela API. Salve e feche a sessão
API antes de voltar à janela. Gere uma amostra e obtenha revisão humana da
versão atual antes da exportação final pelo chat.

Registre commit instalado, versões das ferramentas, verificações realizadas
e pendências específicas da máquina. Não presuma capacidade de GPU ou
disponibilidade de vozes/fontes a partir da instalação de outro computador.
