# Motion Amarelo · câmera + tipografia cinética 9:16

Corte vertical que alterna o professor em **tela cheia** com cenas de **tipografia cinética** em fundo
amarelo ou preto, no estilo "anúncio em motion". A voz da fonte corre o tempo todo e as cenas de texto
escondem os cortes de câmera. A linguagem visual veio de uma gravação de tela de referência (07/12/2026).
Copiamos só a linguagem: nenhuma marca, selo ou logotipo dela.

Pedido no chat: **"Use o template Motion Amarelo no vídeo \<link\> \<trecho\>"**.

## Linguagem

| Elemento | Como fica |
| --- | --- |
| Fundos | amarelo `#FFD60A` com brilhos e vinheta (texto preto) ou preto com brilho amarelo (texto branco); entram com cortina de baixo para cima (`entrada: "cortina"`, padrão) ou corte seco (`"corte"`) |
| Linha de apoio | Playfair Display itálica, palavra a palavra (`italico`) |
| Palavras gigantes | Montserrat 900 com sombra longa; o tamanho se ajusta à largura; cada palavra sobe de baixo com desfoque; o bloco se recentra a cada linha nova (`linhas`) |
| Ênfase | `[PALAVRA]` dentro da linha vira caixa (pontuação colada, como `[BATEU]?`, entra na caixa): preta com texto amarelo no fundo amarelo, amarela com texto preto no preto e na câmera |
| Fundo vazado | palavra gigante só com contorno passando no topo (`fundo_palavra`) |
| Extras | `nota` (itálico pequeno) e `botao` (pílula preta, cursor entra e clica) |
| Câmera | vídeo em tela cheia; cada volta à câmera alterna enquadramento aberto/fechado (1,14×) com leve aproximação; `camera.zoom` dá socos de ênfase `[t, +escala, duração]`; até 3 linhas no peito, abaixo do queixo (y = 1060), nunca sobre o rosto |
| Modo faixa | `camera.layout: "faixa"` + `camera.aspecto` (ex.: 1080/768) + `recorte`: para fonte repostada ou de baixa resolução, a aula aparece inteira numa faixa de 1080 px no alto (y = 300, bordas amarelas), sem ampliar, sobre fundo preto com brilho; o texto da câmera fica logo abaixo da faixa. Usado no Corte 57 (Short com tarjas) |
| Legenda | pílula preta em y = 1560, 2–3 palavras, palavra falada em amarelo, palavras-chave ficam amarelas |

## Props

```json
{
  "fonte": "E:/.../fonte.mp4", "entrada": 3687.5, "saida": 3731.0, "duracao": 43.5,
  "camera": {"foco_zoom": "50% 34%", "zoom": [[12.72, 0.06, 0.2]]},
  "cenas": [
    {"tipo": "preto", "inicio": 0, "fim": 4.4, "entrada": "corte", "fundo_palavra": "FCC",
     "italico": {"texto": "Pelo cenário atual", "em": 0},
     "linhas": [{"texto": "QUAL BANCA", "em": 0}, {"texto": "[APOSTAR?]", "em": 0.5}]},
    {"tipo": "camera", "inicio": 4.4, "fim": 8.1, "linhas": [{"texto": "A FUMARC", "em": 4.5}]}
  ],
  "legenda": {"palavras_chave": ["FCC"], "grupos": [[0.0, 1.2, "Então,@0.02|de@0.68"]]}
}
```

As cenas cobrem o corte inteiro, em sequência, sem buracos. Os tempos são em segundos do corte e
cada texto entra no instante em que é falado. Exemplo completo: [exemplo-props.json](exemplo-props.json).
Entrega de referência: `Editor Cortes Clipadores\c56-aposta-na-fcc\build56.py`.

## Como usar

```powershell
python scripts\motion_amarelo\rodar.py validar --props C:\edicao\props.json
python scripts\motion_amarelo\rodar.py montar  --props C:\edicao\props.json --projeto E:\render\...\projeto
python scripts\motion_amarelo\rodar.py checar  --projeto E:\render\...\projeto
python scripts\motion_amarelo\rodar.py render  --projeto E:\render\...\projeto --saida E:\render\...\corte.mp4
```

## Cuidados

- Os textos repetem a fala ou a resumem fielmente. O título de abertura pode enquadrar o tema, mas nunca
  pode atribuir ao professor algo que ele não disse.
- Alterne amarelo, preto e câmera; não faça duas cenas de texto seguidas da mesma cor.
- O `check` pode marcar `line_unread` na última cena de câmera; confira o quadro final de cada cena.
- Sem música por cima; a voz é normalizada em −14 LUFS.
