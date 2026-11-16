# Validação da pipeline Blender · 19/10/2026

- Instalação local: Blender 5.1.2; execução em background, offline, com perfil
  isolado e autoexec desativado. Configurações pessoais preservadas.
- Bases sintéticas: elementos, personagem por pivôs e texto extrudado.
  Cada uma renderizada em 960×540, 24 fps, 96 frames/4 segundos.
  `.blend`, planos, fontes empacotadas e sequência PNG preservados localmente.
- Composição real entre motores validada com os renders sintéticos:
  Blender → HyperFrames e Blender → Remotion. MP4s de 4 segundos gerados.
  HyperFrames: sem erros/avisos de layout, execução e contraste após ajuste
  da entrada do selo. Remotion: TypeScript e render passaram.
- Central: motores globais/blocos/templates preservam Blender e combinação
  livre; planos antigos `both` continuam significando Remotion + HyperFrames.
- Suíte Python: 36 testes (inclui execução do teste JavaScript dos motores).
  Auditoria dos rastreados sem problemas e 887 arquivos upstream sem divergência.
- Caderno híbrido: fixture de vídeo sintética renderizada em Remotion;
  120 PNGs do objeto 3D conferidos como RGBA com alfa variando de 0 a 255.

As novas peças 3D continuam pendentes de revisão humana. A aprovação anterior
do kit editorial é específica dos hashes em `templates/editorial-kit/APROVACAO.json`.
Não houve publicação nem inclusão de modelos/fontes/mídias no Git.
Alfa foi validado na sequência PNG e na composição Remotion; não foi declarado
suporte de transparência na importação do Concat. MP4s desse recorte são opacos.
