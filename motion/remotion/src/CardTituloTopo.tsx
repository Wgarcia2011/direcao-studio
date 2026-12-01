// Card de abertura "título no topo" para Shorts verticais (estilo Esquadrão):
// logo branco + título verde no topo, vídeo 16:9 numa faixa central, o mesmo vídeo
// ampliado e desfocado ao fundo e legenda na parte de baixo. Depois de `cardEnd`
// segundos, a faixa cresce até ocupar a tela e funde com a versão vertical legendada.
// O áudio NÃO sai daqui: o ffmpeg emenda este trecho no vertical e copia o áudio dele.
import React from 'react';
import {AbsoluteFill, OffthreadVideo, Img, staticFile, useCurrentFrame, useVideoConfig, interpolate, Easing} from 'remotion';
import {LegendaPalavraAzul, PalavraAzulBlock} from './LegendaPalavraAzul';

export type CardTituloTopoProps = {
  duration: number; fps?: number;
  cardEnd: number;          // segundos com o card (ex.: 6)
  transition?: number;      // duração da volta para o vertical (s)
  srcH: string;             // vídeo horizontal 16:9 (caminho em public/)
  srcV: string;             // vertical legendado, mesmo tempo (caminho em public/)
  logo?: string;            // logo branco com fundo transparente (public/)
  titulo: string;           // linhas separadas por \n
  green?: string;
  blocks: PalavraAzulBlock[];
  captionY?: number;
};

export const cardTituloTopoDemo: CardTituloTopoProps = {
  duration: 6.45, fps: 60000 / 1001, cardEnd: 6, transition: 0.45,
  srcH: 'local/card-titulo/demo-h.mp4', srcV: 'local/card-titulo/demo-v.mp4',
  logo: 'motion-assets/marca/logo-esq-branco.png',
  titulo: 'SERÁ QUE AINDA\nCOMPENSA FAZER TRT?', blocks: [],
};

export const validateCardTituloTopo = (p: CardTituloTopoProps) => {
  if (!(p.duration > 0)) throw new Error('duration inválida');
  if (!(p.cardEnd > 0 && p.cardEnd < p.duration)) throw new Error('cardEnd inválido');
  if (!p.srcH || !p.srcV) throw new Error('srcH/srcV ausentes');
  if (!p.titulo?.trim()) throw new Error('titulo ausente');
};

const W = 1080, H = 1920;
const BAND_H = 608, BAND_TOP = 655;          // medido na referência (1440x2560 -> 1080x1920)
const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};

export const CardTituloTopo: React.FC<CardTituloTopoProps> = (p) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const tr = p.transition ?? 0.45;
  const GREEN = p.green ?? '#03A67E';
  const k = interpolate(t, [p.cardEnd, p.cardEnd + tr], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const vOpacity = interpolate(t, [p.cardEnd + tr * 0.35, p.cardEnd + tr], [0, 1], clamp);
  const bandScale = 1 + k * (H / BAND_H - 1);
  const topOut = interpolate(k, [0, 0.6], [0, 1], clamp);
  const enter = interpolate(t, [0, 0.3], [0, 1], {...clamp, easing: Easing.out(Easing.back(1.6))});

  const linhas = p.titulo.split('\n').map((l) => l.trim()).filter(Boolean);
  const maxChars = Math.max(...linhas.map((l) => l.length));
  const fontSize = Math.min(132, Math.floor(920 / (maxChars * 0.37)));
  // desfoque na fusão: esconde a diferença de enquadramento entre o 16:9 ampliado e o vertical
  const bandBlur = interpolate(k, [0.3, 0.75], [0, 16], clamp);
  const vBlur = interpolate(t, [p.cardEnd + tr * 0.45, p.cardEnd + tr], [16, 0], clamp);
  const blocks = p.blocks.filter((b) => b.s < p.cardEnd + tr).map((b) => ({...b, y: p.captionY ?? 1568}));

  return <AbsoluteFill style={{backgroundColor: '#05070a'}}>
    <style>{`@font-face{font-family:CTTBebas;src:url('${staticFile('fonts/bebas-neue.ttf')}')}`}</style>
    {/* fundo: o próprio vídeo ampliado e desfocado */}
    <AbsoluteFill style={{opacity: 1 - k}}>
      <OffthreadVideo src={staticFile(p.srcH)} muted style={{
        position: 'absolute', height: H, width: H * 16 / 9, left: (W - H * 16 / 9) / 2, top: 0,
        filter: 'blur(40px) brightness(.5) saturate(1.05)', transform: 'scale(1.08)',
      }}/>
    </AbsoluteFill>
    {/* faixa 16:9 que cresce na transição */}
    <div style={{
      position: 'absolute', left: 0, top: BAND_TOP, width: W, height: BAND_H, overflow: 'hidden',
      transform: `scale(${bandScale})`, transformOrigin: `50% ${(H / 2 - BAND_TOP) / BAND_H * 100}%`,
      boxShadow: k < 0.02 ? '0 18px 50px rgba(0,0,0,.45)' : 'none',
    }}>
      <OffthreadVideo src={staticFile(p.srcH)} muted style={{width: W, height: BAND_H, filter: bandBlur > 0 ? `blur(${bandBlur / bandScale}px)` : undefined}}/>
    </div>
    {/* logo + título */}
    <div style={{
      position: 'absolute', left: 0, right: 0, top: 0, height: BAND_TOP,
      opacity: 1 - topOut, transform: `translateY(${-topOut * 120}px)`,
    }}>
      {p.logo && <Img src={staticFile(p.logo)} style={{
        position: 'absolute', height: 205, left: '50%', top: 60,
        transform: `translateX(-50%) scale(${0.92 + 0.08 * enter})`,
        filter: 'drop-shadow(0 4px 14px rgba(0,0,0,.45))',
      }}/>}
      <div style={{
        position: 'absolute', left: 40, right: 40, top: 300, height: 270,
        display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center',
        transform: `scale(${0.94 + 0.06 * enter})`,   // visível já no 1º quadro (vira a capa)
      }}>
        {linhas.map((l, i) => <div key={i} style={{
          fontFamily: 'CTTBebas, Impact, sans-serif', fontSize, lineHeight: 1.08, color: GREEN,
          letterSpacing: fontSize * 0.01, textAlign: 'center', whiteSpace: 'nowrap',
          WebkitTextStroke: `${fontSize * 0.13}px #000`, paintOrder: 'stroke fill',
          textShadow: '0 6px 18px rgba(0,0,0,.6)',
        }}>{l}</div>)}
      </div>
    </div>
    {/* legenda do card (mesmo estilo do vertical) */}
    <AbsoluteFill style={{opacity: 1 - topOut}}>
      <LegendaPalavraAzul duration={p.duration} blocks={blocks}/>
    </AbsoluteFill>
    {/* vertical legendado entra por cima no fim da transição */}
    <AbsoluteFill style={{opacity: vOpacity}}>
      <OffthreadVideo src={staticFile(p.srcV)} muted style={{width: W, height: H, filter: vBlur > 0.05 ? `blur(${vBlur}px)` : undefined, transform: vBlur > 0.05 ? 'scale(1.02)' : undefined}}/>
    </AbsoluteFill>
  </AbsoluteFill>;
};
