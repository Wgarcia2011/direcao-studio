# Arsenal de falas

Busca por regex nas legendas automáticas de um canal do YouTube. Cada resultado
traz o vídeo, o minuto e o link no segundo exato.

**Os dados não ficam neste repositório.** As legendas são conteúdo de terceiros e
este repositório é público. O pacote de dados (`json/` indexado, `canal.txt` e,
se quiser, os `.vtt`) chega por fora do git, num zip. Descompacte onde quiser
e aponte a variável `ARSENAL_BASE` para essa pasta.

## Configuração

```powershell
$env:ARSENAL_BASE = "D:\dados\busca-canal"   # pasta com json\ e canal.txt
$env:PYTHONIOENCODING = "utf-8"
```

- `ARSENAL_BASE`: padrão `E:/render/busca-canal`. Precisa conter `json/`. Os `.vtt` só são
  necessários para `indexar` e para `ctx.py`.
- `ARSENAL_CANAL`: opcional. Se não for definida, usa `ARSENAL_BASE/canal.txt`.
  O formato é uma linha por vídeo: `tipo | id | título`.

## Comandos

```powershell
python scripts/arsenal/arsenal.py buscar "regex" [ctx]   # ocorrências com contexto (ctx = palavras, padrão 14)
python scripts/arsenal/arsenal.py indexar                # converte .vtt novos em json/
python scripts/arsenal/ctx.py <id> <ini_s> <fim_s>       # transcrição de um trecho (precisa do .vtt)
python scripts/arsenal/soa_parecido.py alvos.txt [top]   # falas que soam parecido com um alvo
python scripts/arsenal/soa_som.py alvos.txt [top] [--sem id1,id2]   # idem, para frases cantadas
```

## Dicas

- Regex curto dá muito falso positivo. Use `\b` e variações (`\bpalavra\b`).
- Para novas legendas: `yt-dlp --write-auto-subs --sub-langs pt --skip-download`
  na pasta `ARSENAL_BASE`, depois `indexar`.
- Para baixar um trecho, `--download-sections` costuma travar. Baixe o arquivo
  inteiro (`-f 136` vídeo + `-f 140` áudio) e recorte com ffmpeg.
- Alguns vídeos têm áudio dublado como faixa padrão. Liste com `-F` e peça a
  faixa original em português (ex.: `-f "312+234-1"`).
- Leia o `CUIDADOS.md` que vem dentro do pacote de dados antes de usar uma fala.
