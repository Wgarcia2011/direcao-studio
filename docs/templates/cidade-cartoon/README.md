# CIDADE CARTOON · mundo de bloquinhos 3D + personagens 2D articulados (9:16)

Mescla de dois templates: o **cenário** do [CIDADE DE BLOQUINHOS](../cidade-bloquinhos/README.md)
(mundo low-poly em cores chapadas, placas-rótulo, luz de sol, chicote) com os **personagens** do
[CARTOON 2,5D ARTICULADO](../cartoon-25d-articulado/README.md) (peças 2D com contorno, cotovelo e
joelho, caminhada procedural, rostos trocáveis). Tudo por código — **não usa Kie**.

Pedido no chat: **"Use o template CIDADE CARTOON em \<vídeo/corte ou roteiro\>"**.
Estado: **aprovado numa entrega real em 05/12/2026** — Corte 11 do Concurso de Clipadores
("5 passos para estudar para tribunais", 1:29, professor no topo + palco embaixo).

## Visual

| Camada | Como fica | Motor |
| --- | --- | --- |
| Cenário | um cenário de blocos por ideia (praça, biblioteca, quarto, trilho, sala de prova, degraus), lado a lado em x = 0, 40, 80…; placas-rótulo grandes que entram com pop na palavra | Blender EEVEE (`mundo.py`) |
| Personagem | boneco 2D (peças PNG) em pé no mundo 3D, sempre de frente/perfil/costas para a câmera; sombra de contato própria; materiais emissivos (chapado) contra o mundo iluminado pelo sol | Blender (`cartoon_25d/rig.py`) |
| Figurantes | bloquinhos 3D (`Bloquinho`: fiscal, candidatos, multidão) convivem com o personagem 2D | Blender (`bloquinho.py`) |
| Atuação | pose a cada fala: aponta, coça a cabeça, abraça o livro, senta, comemora; gags físicas (morcego de ponta-cabeça com asas 3D presas ao tronco) | `ps`/`ato`/`lugar` em `mescla.py` |
| Câmera | um plano por ideia com push-in lento e **chicote** (whip lateral de 5 quadros) nas trocas; cartão PASSO preso à câmera no canto | Blender |
| Overlays | topo com o professor (câmera ou slide), cartão de pergunta inicial, legenda dourada com palavra dita em destaque | Remotion `CorteBloquinhos` |
| Som | pop nas placas, whoosh nos chicotes, ding nos ✓, tum nas quedas, tique no relógio, subida no termômetro, festa no fecho; −14 LUFS em 2 passadas; `h264_nvenc` | numpy + ffmpeg |

## Peças

- `scripts/cidade_cartoon/mescla.py` — `iniciar(projeto, fim=…)` carrega o rig 2D no espaço global e o kit de
  blocos em `BQ[...]` (os dois têm `placa`, `vazio`… com assinaturas diferentes). Traz `iv`/`seco`/`pulsa`,
  `xis`/`certo`, `sala`, `ps`/`ato`/`lugar`, `SENTA_P` e `normaliza_chaves` (a chave CONSTANT do Blender vaza para
  as vizinhas — registre as secas e normalize no fim).
- `scripts/cidade_cartoon/personagem_bia.py` — personagem de exemplo (moletom, mochila, rabo de cavalo) sobre
  `pecas_base`; também cria `kie_rec/sombra.png` e `tamanhos.json`, que o rig exige, sem Kie.
- `scripts/cidade_cartoon/amostra.py` — 4 s: a Bia anda até o TRIBUNAIS e acena ao lado do fiscal de blocos.
- `scripts/cidade_cartoon/exemplo_corte11.py` — cena real completa aprovada (6 cenários, 2.683 quadros).

## Fluxo

1. Fala/roteiro aprovado e tempos por palavra (faster-whisper) → plano de palco: 1 cenário por passo/ideia,
   placas na palavra, uma gag por cenário.
2. Personagem: copie `personagem_bia.py`, troque cores/cabeça, rode e mostre a folha de peças.
3. Cena: `exec(mescla.py)` → `iniciar(...)` → cenários → câmera (`PLANO` + `ROTEIRO`) → personagem → `normaliza_chaves`.
4. Folha de 20 quadros (`-- <saida> "40,250,…"`), conferir corte de placas pelo cartão PASSO e personagem saindo
   do quadro; só então `todos` em segundo plano (~33 min para 2.700 quadros a 24 amostras).
5. Remotion `CorteBloquinhos` (assets em `motion/remotion/public/bloquinhos/<id>`, não versionar), sfx, finalizar
   −14 LUFS, `qa_final.py` (slide parado no topo aparece como "congelado": esperado). Amostra → aprovação → Concat.

## Regras aprendidas

- Câmera nunca logo atrás do personagem 2D: a cabeça vira um disco gigante. Plano de costas = câmera alta e recuada.
- Personagem e placas centrados no plano; o cartão PASSO ocupa o canto superior esquerdo — nada importante ali.
- Placas ≥ 0,55 m de altura para leitura no palco de 1080×910; texto curto em caixa alta.
- Sala de prova/multidão: sem parede de fundo, senão as fileiras somem.
- Objeto 3D preso ao boneco (livro, asas): filho de `pulsoD`/`T`, troca seca com `seco`.

## Variante vertical sem professor (05/12/2026)

Composição Remotion `CidadeCartoonVertical` (`motion/remotion/src/bloquinhos/CidadeCartoonVertical.tsx`): palco 3D em
tela cheia 1080×1920, cartão de referência bíblica no canto superior esquerdo, legenda palavra a palavra, cartão de
versículo no fecho e `respiro` (push-in por plano a partir de `cortes`, contra congelamento). Primeiro uso aprovado:
`projetos/ore-noe-arca` (Noé e a arca, Ore por ele, 2:06 com intro e CTA). Render: `--concurrency=4 --timeout=180000`.
