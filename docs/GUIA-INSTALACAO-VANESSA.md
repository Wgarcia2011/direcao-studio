# Direção Studio — guia de instalação para a Vanessa

Este guia instala o **Direção Studio** no seu PC Windows a partir do GitHub.
Siga na ordem. Cada bloco cinza é um comando: copie e cole no **PowerShell**
(menu Iniciar → digite *PowerShell* → abrir) e aperte Enter.

> Tempo estimado: 30–60 min (a maior parte é download).
> Repositório: https://github.com/Wgarcia2011/direcao-studio (público, não precisa de login).

---

## O que é o projeto, em uma frase

O **Concat** é o editor de vídeo (janela com timeline). A **Central** é uma
página local para montar pedidos e ideias. **Remotion**, **HyperFrames** e
**Blender** criam motions e elementos 3D que depois entram no Concat para a
montagem final. O Claude pode operar tudo isso pelo chat.

---

## 0. Antes de começar

- Windows 10/11 **64 bits**.
- Pelo menos **15 GB livres** (ou ~25 GB se for instalar a IA local, passo 6).
- Internet estável.
- Placa NVIDIA é opcional: acelera render, mas tudo funciona sem ela.

---

## 1. Instalar as ferramentas básicas

Cole **um comando por vez**. Se o Windows perguntar se permite alterações, clique **Sim**.
Se algum disser que já está instalado, tudo bem, siga para o próximo.

```powershell
winget install --id Git.Git -e
```

```powershell
winget install --id Python.Python.3.11 -e
```

```powershell
winget install --id OpenJS.NodeJS.LTS -e
```

```powershell
winget install --id Gyan.FFmpeg -e
```

```powershell
winget install --id BlenderFoundation.Blender -e
```

**Depois disso, feche o PowerShell e abra de novo** (para ele enxergar os
programas novos). Confira:

```powershell
git --version; python --version; node --version; ffmpeg -version | Select-Object -First 1
```

Deve aparecer a versão de cada um (Python 3.11.x, Node 22 ou maior).
Se algum der "não reconhecido", reinicie o PC e teste de novo.

> Se `winget` não existir no seu Windows, instale pela Microsoft Store o
> app **"Instalador de Aplicativo"** (App Installer) e repita.

---

## 2. Baixar o projeto do GitHub

Vamos guardar em `Documentos\direcao-studio`:

```powershell
cd $HOME\Documents
```

```powershell
git clone https://github.com/Wgarcia2011/direcao-studio.git
```

```powershell
cd direcao-studio
```

A partir daqui, **todos os comandos rodam dentro dessa pasta**.
Se fechar o PowerShell, volte com:

```powershell
cd $HOME\Documents\direcao-studio
```

---

## 3. Instalar e abrir o editor (Concat)

```powershell
powershell -ExecutionPolicy Bypass -File .\INSTALAR.ps1
```

Ele baixa o Concat 0.2.7 oficial, confere a assinatura (SHA256) e guarda em
`vendor\concat`. Não instala serviço nenhum no Windows. No final aparece
*"Configurado."*

Para abrir o editor:

```powershell
powershell -ExecutionPolicy Bypass -File .\INICIAR.ps1
```

Ou dê dois cliques em **`Iniciar-Direcao-Studio.cmd`** dentro da pasta.

---

## 4. Abrir a Central de ideias

```powershell
powershell -ExecutionPolicy Bypass -File .\ABRIR-CENTRAL.ps1
```

Abre no navegador em `http://127.0.0.1:8790`. Atalho: dois cliques em
**`Abrir-Central.cmd`**.

---

## 5. Preparar os motores de motion (Remotion, HyperFrames, Blender)

```powershell
powershell -ExecutionPolicy Bypass -File .\PREPARAR-MOTION.ps1 -Engine Todos
```

Isso instala as dependências do Remotion e do HyperFrames e verifica o Blender.
Pode demorar alguns minutos. Na primeira renderização eles podem baixar um
navegador interno (normal).

Conferir o Blender:

```powershell
python scripts/blender_motion.py doctor
```

---

## 6. (Opcional) IA local — análise de cortes e de quem está falando

Só faça se for usar análise automática. Baixa cerca de **3 GB** e precisa de
bastante memória RAM (16 GB ou mais).

```powershell
winget install --id astral-sh.uv -e
```

Feche e reabra o PowerShell, volte para a pasta do projeto e rode:

```powershell
python scripts/preparar_ia_local.py --pasta .models/local-ai
```

```powershell
uv venv .models/local-ai/.venv --python 3.11
```

```powershell
uv pip install --python .models/local-ai/.venv/Scripts/python.exe -r requirements-local-ai.txt
```

Ligar / ver status:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/ia_local.ps1 -Acao iniciar
```

```powershell
powershell -ExecutionPolicy Bypass -File scripts/ia_local.ps1 -Acao status
```

Detalhes em `docs/LOCAL_AI.md`. A transcrição (faster-whisper) é separada e
não vem baixada — veja `docs/VIDEO_AI_PIPELINE.md`.

---

## 7. Conferir se está tudo certo

```powershell
python -m unittest discover -s tests -p 'test_*.py'
```

```powershell
python scripts/auditar-publicacao.py
```

```powershell
python scripts/verificar-upstream.py
```

Os três devem terminar sem erro (o primeiro mostra **OK** no final).

---

## 8. Usar com o Claude

1. Instale o app **Claude** (https://claude.ai/download) e entre com a **sua** conta.
2. Na aba **Code**, escolha como pasta de trabalho `Documentos\direcao-studio`.
3. O Claude lê sozinho o `CLAUDE.md` do projeto e já sabe como operar.

Para o Claude editar pelo chat, ative a API local no Concat:
**Configurações do Concat → servidor/API local → habilitar**. Depois peça
ao Claude para rodar `python scripts/concat_rpc.py version`.

Regras importantes (o Claude já segue, mas é bom saber):

- **Feche o projeto na janela do Concat** antes de o Claude editar pelo chat,
  e vice-versa. Os dois ao mesmo tempo no mesmo projeto não sincronizam.
- Salve projetos e exportações dentro da sua pasta de usuário, por exemplo
  `C:\Users\SEU_USUARIO\Videos\Concat` — a API só grava ali.
- O Claude sempre gera uma **amostra** primeiro; a exportação final só sai
  depois que você aprovar.
- Para ver os modelos prontos, escreva no chat: **Listar Templates**.

---

## 9. O que NÃO vem pelo GitHub (é normal)

Ficam só no PC do Wagner, por serem pessoais, pesados ou privados:

- Projetos, vídeos, renders e áudios.
- Fontes, ilustrações e assets de alguns templates
  (`motion/remotion/public/...`). Templates que dependem deles avisam no
  próprio README; o Wagner pode te passar à parte o que precisar.
- A versão comercial privada da skill EDIT IA PRO (`skills-locais/`). A versão
  adaptada pública já vem em `skills/direcao-studio`.
- Chaves de serviços (ex.: geração de imagens). **Use as suas próprias**, nunca
  cole chave no chat nem em arquivo do projeto.
- `config.local.json` e configurações do Concat: são criados no seu PC pelos
  scripts. Não copie os de outra pessoa.

---

## 10. Atualizar quando o Wagner publicar novidades

```powershell
cd $HOME\Documents\direcao-studio
```

```powershell
git pull
```

Se aparecer erro dizendo que há alterações locais, **não apague nada** —
peça ajuda ao Claude ou ao Wagner antes. Depois de atualizar, se mudou algo de
motion, rode de novo o passo 5.

---

## Problemas comuns

| Sintoma | O que fazer |
|---|---|
| "não é reconhecido como comando" | Feche e reabra o PowerShell; se persistir, reinicie o PC. |
| "execução de scripts está desabilitada" | Use sempre o formato `powershell -ExecutionPolicy Bypass -File ...` deste guia. |
| `INSTALAR.ps1` diz "Checksum incorreto" | Apague `vendor\Concat-0.2.7-windows-x86_64.msi` e rode de novo. |
| `INSTALAR.ps1` diz "Distribuição existente" | O Concat já está instalado; só rode `INICIAR.ps1`. |
| Central não abre | Confira `python --version` (3.11+) ou tente `.\ABRIR-CENTRAL.ps1 -Port 8791`. |
| "Blender não encontrado" | Instale o Blender (passo 1) ou peça ao Claude para configurar `BLENDER_EXECUTABLE`. |
| `npm ci` falha no passo 5 | Confira `node --version` (22+) e a internet; rode o passo 5 de novo. |

Documentação completa dentro do projeto: `README.md`,
`docs/INSTALACAO-WINDOWS.md`, `docs/CLI.md`, `docs/MOTION.md`, `docs/BLENDER.md`.
