// CIDADE DE BLOQUINHOS · variante "corte com professor": o rosto de quem fala no topo e a história 3D
// rolando embaixo, sincronizada com a fala. Usada nos cortes do Concurso de Clipadores.
// - topo (0..alturaRosto): vídeo do rosto já recortado/corrigido (rosto.mp4), com áudio separado (voz.wav)
// - cartão de pergunta próprio no início (a caixinha original queimada fica fora do recorte)
// - palco (alturaRosto..1920): sequência PNG do Blender, com o mesmo "rebobinar" do template
// - legenda do template na emenda, cobrindo o peito/ombros do recorte
import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {CamadaRebobinar, Legenda, Palavra, Rebobinar, mapaQuadro} from './CidadeBloquinhos';

export type CorteBloquinhosProps = {
  rosto: string;            // ex.: "bloquinhos/serasa/rosto.mp4" (1080 × alturaRosto)
  voz: string;              // ex.: "bloquinhos/serasa/voz.wav"
  inicio?: number;          // quadro do vídeo-fonte onde a amostra começa
  quadros?: string;         // sequência do palco "…/q/f_{n}.png"; sem ela aparece um palco provisório
  totalQuadros: number;
  duracao: number;
  alturaRosto?: number;
  palavras: Palavra[];
  rebobinar: Rebobinar[];
  pergunta?: {titulo: string; texto: string; ate: number; topo?: number}; // ate em segundos; topo em px (padrão 46)
  topoLegenda?: number;
};

const FONTE = 'BloqSora, "Arial Black", Impact, sans-serif';

const Pergunta: React.FC<{titulo: string; texto: string; ate: number; topo?: number}> = ({titulo, texto, ate, topo = 46}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const sai = ate * fps - f;
  if (sai < -1) return null;
  const s = interpolate(f, [0, 6, 10], [0.5, 1.06, 1], {extrapolateRight: 'clamp'}) * interpolate(sai, [0, 6], [0.3, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const o = interpolate(sai, [0, 4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', top: topo, left: 70, right: 70, opacity: o, transform: `scale(${s}) rotate(-1.5deg)`, transformOrigin: '50% 0%'}}>
      <div style={{background: '#FFFFFF', border: '9px solid #0E0E0E', borderRadius: 30, boxShadow: '0 12px 0 rgba(0,0,0,.35)', overflow: 'hidden'}}>
        <div style={{background: '#FFD21F', borderBottom: '7px solid #0E0E0E', padding: '10px 0', textAlign: 'center',
          fontFamily: FONTE, fontSize: 40, color: '#0E0E0E', letterSpacing: '0.06em'}}>{titulo}</div>
        <div style={{padding: '22px 34px 26px', textAlign: 'center', fontFamily: FONTE, fontSize: 50, lineHeight: 1.12, color: '#0E0E0E'}}>{texto}</div>
      </div>
    </div>
  );
};

const PalcoProvisorio: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: 'linear-gradient(#D6ECF5 0 62%, #62C64E 62% 100%)', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontFamily: FONTE, fontSize: 64, color: '#0E0E0E', opacity: 0.35, transform: `translateY(${Math.sin(f / 10) * 6}px)`}}>PALCO 3D (BLENDER)</div>
    </AbsoluteFill>
  );
};

export const CorteBloquinhos: React.FC<CorteBloquinhosProps> = (p) => {
  const f = useCurrentFrame();
  const H = p.alturaRosto ?? 1010;
  const n = mapaQuadro(f, p.rebobinar, p.totalQuadros);
  return (
    <AbsoluteFill style={{background: '#0E0E0E'}}>
      <style>{`@font-face{font-family:BloqSora;src:url('${staticFile('fonts/sora-700.ttf')}')}`}</style>
      <div style={{position: 'absolute', top: 0, left: 0, width: 1080, height: H, overflow: 'hidden'}}>
        <OffthreadVideo src={staticFile(p.rosto)} startFrom={p.inicio ?? 0} muted style={{width: 1080, height: H}}/>
      </div>
      <div style={{position: 'absolute', top: H, left: 0, width: 1080, height: 1920 - H, overflow: 'hidden'}}>
        {p.quadros
          ? <Img src={staticFile(p.quadros.replace('{n}', String(n).padStart(4, '0')))} style={{width: 1080, height: 1920 - H}}/>
          : <PalcoProvisorio/>}
        <CamadaRebobinar rb={p.rebobinar}/>
      </div>
      <div style={{position: 'absolute', top: H - 6, left: 0, right: 0, height: 12, background: '#0E0E0E'}}/>
      {p.pergunta && <Pergunta {...p.pergunta}/>}
      <Legenda palavras={p.palavras} top={p.topoLegenda ?? H - 150} cor="#FFD21F" ocultar={() => false}/>
      <Sequence from={0}><Audio src={staticFile(p.voz)} startFrom={p.inicio ?? 0}/></Sequence>
    </AbsoluteFill>
  );
};
