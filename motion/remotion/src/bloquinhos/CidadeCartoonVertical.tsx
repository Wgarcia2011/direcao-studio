// CIDADE CARTOON · variante vertical sem professor (palco 3D em tela cheia 1080×1920).
// Primeiro uso: "Noé e a arca" (Ore por ele, Gn 6–9). O palco é a sequência JPEG do Blender (f_0001 = quadro 0);
// por cima: cartão de referência bíblica no canto superior esquerdo, legenda palavra a palavra no terço de baixo
// e um cartão de versículo no fecho. Sem áudio: a mix entra depois, no mux.
import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Legenda, Palavra} from './CidadeBloquinhos';

export type Referencia = {texto: string; de: number; ate: number}; // segundos
export type CidadeCartoonVerticalProps = {
  quadros: string;            // "bloquinhos/noe/q/f_{n}.jpg"
  totalQuadros: number;
  duracao: number;
  palavras: Palavra[];
  referencias: Referencia[];
  livro?: string;             // rótulo pequeno acima da referência
  versiculo?: {texto: string; ref: string; de: number; ate: number};
  topoLegenda?: number;
  corLegenda?: string;
  ocultarLegenda?: Array<[number, number]>;
  respiro?: boolean;
  cortes?: number[];          // segundos das trocas de plano: o push-in do respiro recomeça em cada uma          // zoom/deriva lenta contínua no palco: nada fica parado (QA de congelamento)
};

const FONTE = 'BloqSora, "Arial Black", Impact, sans-serif';
const TINTA = '#1E130D', CREME = '#F3E6CF', CORAL = '#EC6F57', AMBAR = '#F2A65A';

const pop = (f: number, de: number, ate: number, fps: number) => {
  const a = f - de * fps, b = ate * fps - f;
  const s = interpolate(a, [0, 5, 9], [0.6, 1.06, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const o = Math.min(interpolate(a, [0, 4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
    interpolate(b, [0, 6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  return {s, o};
};

const CartaoRef: React.FC<{r: Referencia; livro: string}> = ({r, livro}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  if (f < r.de * fps - 1 || f > r.ate * fps + 1) return null;
  const {s, o} = pop(f, r.de, r.ate, fps);
  return (
    <div style={{position: 'absolute', top: 70, left: 56, opacity: o, transform: `scale(${s}) rotate(-2deg)`, transformOrigin: '0% 0%'}}>
      <div style={{background: TINTA, color: CREME, borderRadius: 22, padding: '12px 26px 16px', boxShadow: '0 10px 0 rgba(0,0,0,.28)',
        border: `5px solid ${AMBAR}`}}>
        <div style={{fontFamily: FONTE, fontSize: 24, letterSpacing: '0.18em', color: AMBAR}}>{livro}</div>
        <div style={{fontFamily: FONTE, fontSize: 52, lineHeight: 1.05}}>{r.texto}</div>
      </div>
    </div>
  );
};

const Versiculo: React.FC<{v: NonNullable<CidadeCartoonVerticalProps['versiculo']>}> = ({v}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  if (f < v.de * fps - 1 || f > v.ate * fps + 1) return null;
  const {s, o} = pop(f, v.de, v.ate, fps);
  return (
    <div style={{position: 'absolute', top: 250, left: 80, right: 80, opacity: o, transform: `scale(${s})`, transformOrigin: '50% 0%'}}>
      <div style={{background: CREME, border: `8px solid ${TINTA}`, borderRadius: 34, padding: '34px 40px 30px', textAlign: 'center',
        boxShadow: '0 14px 0 rgba(0,0,0,.3)'}}>
        <div style={{fontFamily: FONTE, fontSize: 60, lineHeight: 1.12, color: TINTA}}>“{v.texto}”</div>
        <div style={{marginTop: 18, display: 'inline-block', background: CORAL, color: '#FFFFFF', borderRadius: 999, padding: '8px 28px',
          fontFamily: FONTE, fontSize: 36, letterSpacing: '0.06em'}}>{v.ref}</div>
      </div>
    </div>
  );
};

export const CidadeCartoonVertical: React.FC<CidadeCartoonVerticalProps> = (p) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps;
  const n = Math.min(p.totalQuadros, f + 1);
  const cs = [0, ...(p.cortes ?? []), p.duracao / fps + 1]; const ci = cs.findIndex((c, i) => t >= c && t < cs[i + 1]);
  const u = ci < 0 ? 0 : (t - cs[ci]) / (cs[ci + 1] - cs[ci]);
  const z = p.respiro ? 1.03 + 0.012 * Math.sin((2 * Math.PI * t) / 11) + 0.05 * u : 1;
  const dx = p.respiro ? 10 * Math.sin((2 * Math.PI * t) / 13) : 0, dy = p.respiro ? 8 * Math.cos((2 * Math.PI * t) / 17) : 0;
  return (
    <AbsoluteFill style={{background: TINTA}}>
      <style>{`@font-face{font-family:BloqSora;src:url('${staticFile('fonts/sora-700.ttf')}')}`}</style>
      <Img src={staticFile(p.quadros.replace('{n}', String(n).padStart(4, '0')))}
        style={{width: 1080, height: 1920, transform: `translate(${dx}px, ${dy}px) scale(${z})`, transformOrigin: '50% 45%'}}/>
      {p.referencias.map((r, i) => <CartaoRef key={i} r={r} livro={p.livro ?? 'GÊNESIS'}/>)}
      {p.versiculo && <Versiculo v={p.versiculo}/>}
      <Legenda palavras={p.palavras} top={p.topoLegenda ?? 1390} cor={p.corLegenda ?? CORAL}
        ocultar={(x) => (p.ocultarLegenda ?? []).some(([a, b]) => x >= a && x < b)}/>
    </AbsoluteFill>
  );
};
