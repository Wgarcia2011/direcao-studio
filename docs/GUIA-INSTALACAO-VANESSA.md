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

Ele baixa o Concat 0.2.13 oficial, confere a assinatura (SHA256) e guarda em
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

## 8.1 Extras que deixam o Claude mais completo (opcionais)

Faça só os que for usar. Em todos, se travar, **peça ao Claude no chat** — ele
segue a documentação do projeto e faz junto com você.

### A) Blender ao vivo (o Claude monta cenas 3D no Blender aberto)

É o que permite pedir coisas como *"faça um boneco 3D caindo da moto"* e o
Claude construir a cena olhando o resultado.

1. Instale o `uv` (se ainda não fez no passo 6) e **feche/reabra o PowerShell**:

   ```powershell
   winget install --id astral-sh.uv -e
   ```

2. Com o **Blender fechado**, instale o complemento:

   ```powershell
   uvx mcp-for-blender@latest install-addon
   ```

3. Abra o Blender → **Edit → Preferences → Add-ons** → ative
   **Interface: MCP for Blender**. Na área 3D aperte **N** → aba
   **MCP for Blender** → **Start MCP Server**. (Faça esse "Start" sempre que
   abrir o Blender para trabalhar com o Claude.)

4. Ligue o Blender ao Claude. No app Claude (aba Code, pasta do projeto),
   escreva:

   > Configure o MCP do Blender no meu Claude conforme docs/BLENDER.md,
   > com telemetria desligada.

   O Claude registra o servidor `Blender` (comando `uvx mcp-for-blender`,
   `BLENDER_HOST=localhost`, `BLENDER_PORT=9876`, `DISABLE_TELEMETRY=true`).
   **Feche e abra o app Claude** depois. Para testar, peça:
   *"Veja o status do Blender"*.

> Segurança: o servidor só escuta no seu próprio PC (`localhost`). Bancos de
> modelos 3D e geradores por IA dentro do Blender são serviços externos: o
> Claude só usa quando você pedir.

### B) Voz de narração local (Kokoro, grátis, roda no seu PC)

Para Shorts narrados sem pagar serviço de voz. Peça no chat:

> Instale a voz local Kokoro em português (pt-BR) para narração, num ambiente
> Python separado, usando a placa de vídeo se eu tiver NVIDIA.

Vozes boas em português: **`pf_dora`** (feminina) e **`pm_santa`** (masculina).
Para conferir a pronúncia, o Claude transcreve o áudio de volta com o
faster-whisper e troca palavras que saírem erradas.

### C) Imagens e sons por IA (Kie.ai — pago por crédito, conta sua)

1. Crie sua conta em https://kie.ai e gere uma **chave de API** lá.
2. Guarde a chave **só no Windows**, nunca no chat nem em arquivo. No
   PowerShell, troque `SUA_CHAVE` pela sua e aperte Enter:

   ```powershell
   setx KIE_API_KEY "SUA_CHAVE"
   ```

3. Feche e abra o app Claude. A partir daí o Claude consegue gerar imagens
   (ex.: GPT Image econômico, ~5 créditos) e efeitos sonoros (~2,5 créditos
   por pedido), e **avisa o custo** antes.

---

## 8.2 Como pedir (exemplos que já funcionam)

Escreva no chat do app Claude, com a pasta do projeto aberta:

| Você quer | Escreva algo como |
|---|---|
| Ver os modelos prontos | **Listar Templates** |
| Short educativo 3D | *"Faça um Short 9:16 de 45 s com bonecos 3D sobre o que fazer se alguém desmaiar. Confira os fatos em fontes oficiais e me mostre o roteiro antes."* |
| Intro do canal | *"Crie uma intro de 3 s para meu canal, 16:9 e 9:16, com a paleta do canal."* |
| Vídeo de oração | *"Monte um Short narrado com a voz pf_dora para o Salmo 23, no estilo papel."* |
| Ajustar algo | *"No segundo 12, a legenda ficou cortada; corrija só esse trecho."* |

Como o Claude trabalha (para você saber o que esperar):

1. Pesquisa e escreve o **plano + roteiro** → você aprova.
2. Gera narração, cena 3D, textos e sons, e manda uma **amostra**.
3. Você aprova ou pede ajustes. Só depois ele prepara a versão final.
4. Postar no YouTube: o Claude preenche título, descrição, tags e
   configurações no navegador do app, mas **quem escolhe o arquivo e decide
   publicar é você**.

---

## 9. O que NÃO vem pelo GitHub (é normal)

Ficam só no PC do Wagner, por serem pessoais, pesados ou privados:

- Projetos, vídeos, renders e áudios.
- Fontes, ilustrações e assets de alguns templates
  (`motion/remotion/public/...`). Templates que dependem deles avisam no
  próprio README; o Wagner pode te passar à parte o que precisar.
- O kit de bonecos 3D dos Shorts educativos (personagens, bebê, veículos,
  esqueleto de raio X) e as cenas já feitas ficam em `E:\claude\blender` no PC
  do Wagner. Se quiser os mesmos personagens, peça a pasta `kit` a ele; sem
  ela, o Claude cria bonecos novos do zero.
- A voz Kokoro, o faster-whisper e o complemento do Blender são instalados no
  seu PC pelos passos do 8.1 — não são copiados.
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
| `INSTALAR.ps1` diz "Checksum incorreto" | Apague `vendor\Concat-0.2.13-windows-x86_64.msi` e rode de novo. |
| `INSTALAR.ps1` diz "Distribuição existente" | O Concat já está instalado; só rode `INICIAR.ps1`. |
| Central não abre | Confira `python --version` (3.11+) ou tente `.\ABRIR-CENTRAL.ps1 -Port 8791`. |
| "Blender não encontrado" | Instale o Blender (passo 1) ou peça ao Claude para configurar `BLENDER_EXECUTABLE`. |
| `npm ci` falha no passo 5 | Confira `node --version` (22+) e a internet; rode o passo 5 de novo. |

Documentação completa dentro do projeto: `README.md`,
`docs/INSTALACAO-WINDOWS.md`, `docs/CLI.md`, `docs/MOTION.md`, `docs/BLENDER.md`.
