// ELAINE EDIÇÃO YOUTUBE · legenda dinâmica 16:9 (aprovada em 29/11/2026).
// Overlay transparente 1920×1080: máquina de escrever sincronizada com a fala, cursor verde,
// palavra-chave verde em linha própria, minúsculas em versalete (Bebas só tem maiúsculas),
// saída em corte seco. Renderizada em ProRes 4444 e composta no ffmpeg (scripts/elaine_youtube).
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, interpolate, Easing} from 'remotion';

export const LEY_FPS = 30, LEY_W = 1920, LEY_H = 1080;
const FONTE = 'BebasElaine';
const SIZE = {n: 66, k: 112};
const MAXW = 540;      // coluna de texto: cabe dentro da safe area de 5% em qualquer lado
const LETTER = 1.5;

type Linha = {txt: string; tipo: 'n' | 'k'; t: number};
export type LegendaElaineYoutubeProps = {
  linhas: Linha[]; lado: 'esq' | 'dir'; dur: number;
  fontSrc?: string; cor?: string; corCursor?: string;
};

export const legendaElaineYoutubeDemo: LegendaElaineYoutubeProps = {
  lado: 'dir', dur: 3.5, fontSrc: 'local/BebasNeue-Regular.ttf',
  linhas: [{txt: 'EXEMPLO DE LINHA', tipo: 'n', t: 0.05}, {txt: 'PALAVRA-CHAVE', tipo: 'k', t: 0.9}],
};

export const validateLegendaElaineYoutube = (p: LegendaElaineYoutubeProps) => {
  if (!Array.isArray(p.linhas) || !p.linhas.length) throw new Error('linhas vazias');
  if (p.lado !== 'esq' && p.lado !== 'dir') throw new Error('lado deve ser esq ou dir');
  if (!(p.dur > 0)) throw new Error('dur deve ser positivo');
  for (const l of p.linhas) {
    if (typeof l.txt !== 'string' || !l.txt.trim()) throw new Error('linha sem texto');
    if (l.tipo !== 'n' && l.tipo !== 'k') throw new Error('tipo deve ser n ou k: ' + l.txt);
    if (!(l.t >= 0)) throw new Error('t inválido: ' + l.txt);
  }
};

function medir(txt: string, px: number) {
  const c = document.createElement('canvas').getContext('2d')!;
  c.font = `${px}px ${FONTE}, 'Bebas Neue', Impact, sans-serif`;
  return c.measureText(txt).width + LETTER * txt.length;
}
const ajustar = (txt: string, px: number) => {
  let s = px;
  while (s > 48 && medir(txt, s) > MAXW) s -= 2;
  return s;
};
const contorno = (px: number) => {
  const w = Math.max(2, Math.round(px / 26));
  return {WebkitTextStroke: `${w * 2}px #000`, paintOrder: 'stroke fill' as const,
    textShadow: `0 ${w}px ${w * 3}px rgba(0,0,0,.55)`};
};

export const LegendaElaineYoutube: React.FC<LegendaElaineYoutubeProps> = ({linhas, lado, fontSrc, cor = '#19D39F', corCursor = '#03A67E'}) => {
  const t = useCurrentFrame() / LEY_FPS;
  const [sizes, setSizes] = useState<number[] | null>(null);
  useEffect(() => {
    const h = delayRender('fonte e medidas');
    const medirTudo = () => {setSizes(linhas.map((l) => ajustar(l.txt, SIZE[l.tipo]))); continueRender(h);};
    if (!fontSrc) {medirTudo(); return;}
    new FontFace(FONTE, `url(${staticFile(fontSrc)})`).load()
      .then((ff) => {document.fonts.add(ff); medirTudo();})
      .catch(() => medirTudo());
  }, [linhas, fontSrc]);
  if (!sizes) return null;

  const mostrados = linhas.map((l, i) => {
    const prox = i + 1 < linhas.length ? linhas[i + 1].t : l.t + 0.6;
    const span = Math.max(0.18, Math.min(prox - l.t, l.tipo === 'k' ? 0.35 : 0.55));
    const n = l.txt.length;
    return Math.max(0, Math.min(n, Math.floor(((t - l.t) / span) * n) + (t >= l.t ? 1 : 0)));
  });
  let ativa = -1; mostrados.forEach((m, i) => {if (m > 0) ativa = i;});
  const tudo = mostrados.every((m, i) => m >= linhas[i].txt.length);
  const piscaOn = !tudo || Math.floor(t * 2.4) % 2 === 0;
  const x = lado === 'dir' ? {left: 1284} : {right: LEY_W - 636};

  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', top: 540, ...x, width: MAXW + 40, display: 'flex', flexDirection: 'column',
        alignItems: lado === 'dir' ? 'flex-start' : 'flex-end'}}>
        {linhas.map((l, i) => {
          const m = mostrados[i];
          if (m <= 0) return null;
          const px = sizes[i];
          const pop = l.tipo === 'k' ? interpolate(t - l.t, [0, 0.16], [1.12, 1],
            {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}) : 1;
          const cursor = i === ativa && piscaOn;
          return (
            <div key={i} style={{fontFamily: `${FONTE}, 'Bebas Neue', Impact, sans-serif`, fontSize: px, lineHeight: 0.98,
              letterSpacing: LETTER, color: l.tipo === 'k' ? cor : '#FFFFFF', whiteSpace: 'nowrap',
              transform: `scale(${pop})`, transformOrigin: lado === 'dir' ? 'left center' : 'right center',
              marginTop: i === 0 ? 0 : (l.tipo === 'k' ? 2 : 6), ...contorno(px)}}>
              {l.txt.slice(0, m).split(/([a-zà-ú]+)/).map((p, j) => /^[a-zà-ú]+$/.test(p)
                ? <span key={j} style={{fontSize: '0.72em'}}>{p}</span> : p)}
              <span style={{color: corCursor, visibility: cursor ? 'visible' : 'hidden'}}>_</span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
