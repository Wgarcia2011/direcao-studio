# Capas · dez estilos 9:16

Capas de 1080×1920 para Reels, Shorts e TikTok, feitas a partir de um quadro do vídeo.
Vieram de capas de referência enviadas em 17/12/2026; copiamos só a linguagem visual
(tipografia, cor, posição), nunca a foto, o texto ou a marca de ninguém.
Estado: os dez estilos foram aprovados em 17/12/2026 pela galeria de 12 exemplos; falta a primeira capa de um vídeo publicado.

Pedido no chat: **"Faça a capa PLAQUINHAS 3D no vídeo X com o texto …"** ou **"me dê 3 opções de capa para o vídeo X"**.

| Nome | `template` | Como é | Quando usar |
| --- | --- | --- | --- |
| **TÍTULO MISTO** | `titulo-misto` | branco, cada palavra numa letra: normal, grossa, serifada fina e itálico serifado preto; luz quente | conselho forte, "pare de…", opinião |
| **PALAVRA LARANJA** | `palavra-laranja` | rosto bem de perto, linha branca pequena e a palavra-chave enorme em laranja | uma ideia em 3–4 palavras |
| **RABISCO NA PAREDE** | `rabisco-na-parede` | letra rabiscada vermelha e azul, como riscada no cenário | desabafo, história, cena cotidiana; pede parede ou quadro limpo |
| **OLHANDO O CARD** | `olhando-o-card` | card de outro vídeo no alto, a pessoa na frente olhando para cima, legendinha itálica | reação, resposta a vídeo ou comentário |
| **BLOCO CREME** | `bloco-creme` | imagem esverdeada e escura, frase em creme maiúsculo com as linhas na mesma largura | comparação, lista, frase de aula |
| **PINCEL TORTO** | `pincel-torto` | texto de pincel inclinado com desenho à mão (`lampada`, `estrelas`, `seta`); `"variante": "redondo"` troca por letra redonda | história, "o que parecia…", série em partes |
| **PROVA NA MÃO** | `prova-na-mao` | rosto e um objeto que prova a fala; legenda curta no alto com uma palavra em roxo | gabarito, nota, livro, boleto |
| **NOTÍCIA COMENTADA** | `noticia-comentada` | foto do fato ao fundo, manchete itálica, cartão com número e o comentarista recortado no canto | notícia, caso, número que choca |
| **PLAQUINHAS 3D** | `plaquinhas-3d` | uma placa em relevo por linha, inclinadas, com estrelas e corações dourados; paletas `cafe` e `esquadrao` | dica, "se você é…", carrossel |
| **TARJA SECRETA** | `tarja-secreta` | branco com contorno preto, linha do meio em tarja vermelha, um emoji em cima | dica, segredo, passo a passo |

## Regras

- **Nada no rosto.** O programa acha o rosto e põe o texto acima da cabeça ou no peito; avisa se encostar.
  As referências BLOCO CREME e PALAVRA LARANJA cobrem o rosto; aqui elas vão para o peito.
- Texto curto: 3 a 6 palavras é o ideal. O aviso aparece quando passa do limite do estilo.
- Tudo dentro de y 240–1680, a parte que aparece na grade 3:4 do perfil.
- Número no cartão, curtidas e manchete só se forem reais.
- Conferir o quadro antes: sem marca de outro curso, olhos abertos, sem legenda queimada.

## Uso

```
python scripts/capas/capas.py listar
python scripts/capas/capas.py gerar --props C:/edicao/capa.json
```

O JSON é uma capa ou uma lista delas ([exemplo](exemplo-props.json)). Para cada uma saem a capa pronta
(`.png`) e `-texto.png`, só o texto com fundo transparente, para colocar no começo do vídeo pelo Concat.

Marcação do texto: `|` quebra a linha, `**forte**`, `*destaque*`, `_segunda letra ou cor_`.
Nas PLAQUINHAS 3D vale para a linha inteira: comum = placa clara, `**linha**` = escura, `*linha*` = grande com letra dourada.
Na TARJA SECRETA, `**linha**` vira a tarja.

| Campo | O que faz |
| --- | --- |
| `fundo`, `texto`, `saida` | obrigatórios; caminhos relativos ao JSON |
| `foco` `[x, y]`, `zoom` | onde recortar o quadro (0 a 1) e quanto aproximar |
| `descer` | empurra a foto N px para baixo e prolonga o topo, para abrir espaço acima da cabeça |
| `posicao` / `area` | `"topo"`, `"peito"` ou a faixa exata `[y0, y1]` |
| `grade` | `quente`, `teal` ou `nenhuma` |
| `letra_max`, `giro`, `largura`, `x` | ajuste fino do texto |
| `rostos` | `[[x, y, largura, altura]]` quando o detector não achar (perfil, óculos escuros) |
| `cartao`, `zoom_cartao`, `foco_cartao`, `icones`, `curtidas` | OLHANDO O CARD |
| `comentarista`, `comentarista_corte`, `comentarista_largura`, `comentarista_dx`, `dado`, `dado_em` | NOTÍCIA COMENTADA |
| `papel`, `papel_em`, `objeto`, `objeto_em` | PROVA NA MÃO (folhas desenhadas ou PNG recortado) |
| `rabisco`, `rabisco_em`, `variante` | PINCEL TORTO |
| `paleta`, `enfeites` | PLAQUINHAS 3D |
| `emoji` | TARJA SECRETA |

Precisa de Pillow, OpenCV e Chrome ou Edge; `rembg` só nos dois estilos com recorte. Nada sai do PC.
Fontes: as do editor e Playfair Display, todas com licença livre.
