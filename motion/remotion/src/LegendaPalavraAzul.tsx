// Legenda "palavra ativa em azul": Bebas Neue branca, blocos curtos, e a palavra que está
// sendo dita ganha um fundo azul arredondado. Renderiza só a legenda (fundo transparente);
// o vídeo original é composto por cima no ffmpeg, com o áudio copiado sem alteração.
import React from 'react';
import {AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig, interpolate, Easing} from 'remotion';

export type PalavraAzulWord = {w: string; s: number; e: number};
export type PalavraAzulBlock = {s: number; e: number; words: PalavraAzulWord[]; y?: number};
export type LegendaPalavraAzulProps = {
  duration: number; fps?: number;
  y?: number;               // centro vertical da legenda, em px (1920 de altura)
  fontSize?: number;
  blue?: string;
  blocks: PalavraAzulBlock[];
};

export const legendaPalavraAzulDemo: LegendaPalavraAzulProps = {
  duration: 4, fps: 30, y: 1480,
  blocks: [{s: .2, e: 3.8, words: [{w: 'CADA', s: .2, e: .6}, {w: 'PALAVRA', s: .6, e: 1.3}, {w: 'EM', s: 1.3, e: 1.6}, {w: 'AZUL', s: 1.6, e: 3.8}]}],
};

export const validateLegendaPalavraAzul = (p: LegendaPalavraAzulProps) => {
  if (!(p.duration > 0)) throw new Error('duration inválida');
  if (!Array.isArray(p.blocks)) throw new Error('blocks ausente');
};

const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const out = Easing.bezier(.2, 1.4, .4, 1);   // leve overshoot no "pop"

export const LegendaPalavraAzul: React.FC<LegendaPalavraAzulProps> = (p) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const BLUE = p.blue ?? '#1f6bff';
  const size = p.fontSize ?? 118;
  const y = p.y ?? 1480;
  const block = p.blocks.find((b) => t >= b.s && t < b.e);

  return <AbsoluteFill style={{backgroundColor: 'transparent'}}>
    <style>{`@font-face{font-family:LPABebas;src:url('${staticFile('fonts/bebas-neue.ttf')}')}`}</style>
    {block && (() => {
      const enter = interpolate(t, [block.s, block.s + 0.16], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
      return <div style={{
        position: 'absolute', left: 70, right: 70, top: block.y ?? y, transform: `translateY(-50%) translateY(${(1 - enter) * 18}px)`,
        opacity: enter, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'center',
        columnGap: size * 0.16, rowGap: size * 0.1,
        fontFamily: 'LPABebas, Impact, sans-serif', fontSize: size, lineHeight: 1, color: '#fff', textTransform: 'uppercase',
      }}>
        {block.words.map((w, i) => {
          const next = block.words[i + 1];
          const end = next ? next.s : block.e;
          const active = t >= w.s && t < end;
          const pop = interpolate(t, [w.s, w.s + 0.12], [0.82, 1], {...clamp, easing: out});
          return <span key={i} style={{position: 'relative', display: 'inline-block', padding: `${size * 0.1}px ${size * 0.14}px ${size * 0.04}px`}}>
            {active && <span style={{
              position: 'absolute', inset: 0, background: BLUE, borderRadius: size * 0.14,
              transform: `scale(${pop})`, boxShadow: '0 6px 18px rgba(0,0,0,.35)',
            }}/>}
            <span style={{
              position: 'relative', letterSpacing: size * 0.01,
              textShadow: active ? 'none' : '0 0 3px rgba(0,0,0,.9), 0 4px 14px rgba(0,0,0,.75)',
              WebkitTextStroke: active ? undefined : `${size * 0.018}px rgba(0,0,0,.55)`, paintOrder: 'stroke fill',
            }}>{w.w}</span>
          </span>;
        })}
      </div>;
    })()}
  </AbsoluteFill>;
};
