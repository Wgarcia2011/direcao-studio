// CIDADE DE BLOQUINHOS · camada 2D por cima do render do Blender.
// - base: vídeo (base.mp4) ou sequência de imagens do Blender; o quadro mostrado é calculado,
//   o que permite o efeito "rebobinar" tocando a cena de trás para frente
// - legenda: 2–3 palavras em caixa alta, branca com contorno preto, palavra falada em amarelo
// - rebobinar: ◀◀ no canto, linhas de VHS e a cena voltando rápido (o "Só que…" que desfaz a tentativa)
// - termo: faixa amarela com o nome do conceito ("Esse é o CDB")
import React from 'react';
import {AbsoluteFill, Freeze, Img, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig, interpolate, Easing} from 'remotion';

export type Palavra = {w: string; s: number; e: number};
// em/dur/volta em quadros da timeline. encaixe:
//  'empurra'  → o rebobinar é tempo extra; depois a cena segue de onde voltou (amostra sintética)
//  'substitui'→ o rebobinar cobre quadros que já existem no render; depois a timeline segue normal (vídeo narrado)
export type Rebobinar = {em: number; dur: number; volta: number; encaixe?: 'empurra' | 'substitui'};
export type Termo = {texto: string; de: number; ate: number}; // segundos
export type CidadeBloquinhosProps = {
  quadros?: string;         // ex.: "bloquinhos/amostra/q/f_{n}.png" (n com 4 dígitos, começa em 1)
  video?: string;           // ex.: "bloquinhos/banco-master/base.mp4" (alternativa a `quadros`)
  totalQuadros: number;     // quadros existentes na base
  duracao: number;          // quadros da composição
  palavras: Palavra[];
  rebobinar: Rebobinar[];
  termos?: Termo[];
  topoLegenda?: number;
  corDestaque?: string;
};

export const BLOQ_FPS = 30;
const FONTE = 'BloqSora, "Arial Black", Impact, sans-serif';

// quadro da timeline -> quadro da base (1-based)
export const mapaQuadro = (f: number, rb: Rebobinar[], total: number) => {
  let fonte = f;
  for (const r of [...rb].sort((a, b) => a.em - b.em)) {
    if (f < r.em) break;
    if (f < r.em + r.dur) {
      const k = Easing.inOut(Easing.cubic)((f - r.em) / r.dur);
      const ini = r.em - (f - fonte);
      return Math.max(1, Math.min(total, Math.round(ini - r.volta * k) + 1));
    }
    if (r.encaixe !== 'substitui') fonte -= r.dur + r.volta;
  }
  return Math.max(1, Math.min(total, fonte + 1));
};

const grupos = (ps: Palavra[]) => {
  const out: Palavra[][] = []; let g: Palavra[] = [];
  ps.forEach((p, i) => {
    g.push(p);
    const prox = ps[i + 1];
    const quebra = !prox || g.length >= 3 || /[.,!?;:]$/.test(p.w) || prox.s - p.e > 0.25;
    if (quebra) { out.push(g); g = []; }
  });
  return out;
};

export const Legenda: React.FC<{palavras: Palavra[]; top: number; cor: string; ocultar: (t: number) => boolean}> = ({palavras, top, cor, ocultar}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps;
  if (ocultar(t)) return null;
  const gs = grupos(palavras);
  const gi = gs.findIndex((g, i) => t >= g[0].s - 0.03 && t < Math.min(gs[i + 1]?.[0].s ?? Infinity, g[g.length - 1].e + 0.5));
  if (gi < 0) return null;
  const g = gs[gi]; const ent = (f - g[0].s * fps) / 5;
  const sc = interpolate(ent, [0, 0.6, 1], [0.7, 1.08, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', top, left: 30, right: 30, textAlign: 'center', transform: `scale(${sc})`}}>
      {g.map((p, i) => {
        const ativa = t >= p.s - 0.03 && (i === g.length - 1 || t < g[i + 1].s - 0.03);
        return (
          <span key={i} style={{fontFamily: FONTE, fontWeight: 700, fontSize: 88, lineHeight: 1.12, textTransform: 'uppercase',
            color: ativa ? cor : '#FFFFFF', WebkitTextStroke: '14px #0E0E0E', paintOrder: 'stroke fill',
            textShadow: '0 8px 0 rgba(0,0,0,.35)', margin: '0 12px', letterSpacing: '0.01em', display: 'inline-block'}}>
            {p.w.replace(/[.,;:!?]+$/, '')}
          </span>
        );
      })}
    </div>
  );
};

export const CamadaRebobinar: React.FC<{rb: Rebobinar[]}> = ({rb}) => {
  const f = useCurrentFrame();
  const r = rb.find((x) => f >= x.em && f < x.em + x.dur);
  if (!r) return null;
  const k = f - r.em;
  const pisca = Math.floor(k / 6) % 2 === 0 ? 1 : 0.55;
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <AbsoluteFill style={{background: 'rgba(30,40,70,.10)', mixBlendMode: 'multiply'}}/>
      <AbsoluteFill style={{backgroundImage: 'repeating-linear-gradient(0deg, rgba(255,255,255,.07) 0 2px, transparent 2px 6px)'}}/>
      {[0, 1].map((i) => {
        const y = ((k * 37 + i * 900) % 2100) - 100;
        return <div key={i} style={{position: 'absolute', left: 0, right: 0, top: y, height: 26 + i * 10,
          background: 'rgba(255,255,255,.18)', filter: 'blur(2px)'}}/>;
      })}
      <svg width={150} height={90} viewBox="0 0 150 90" style={{position: 'absolute', left: 90, top: 110, opacity: pisca,
        filter: 'drop-shadow(0 4px 0 rgba(0,0,0,.35))'}}>
        <polygon points="72,5 72,85 4,45" fill="#fff"/>
        <polygon points="146,5 146,85 78,45" fill="#fff"/>
      </svg>
    </AbsoluteFill>
  );
};

const CartaoTermo: React.FC<{termos: Termo[]}> = ({termos}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps;
  const tm = termos.find((x) => t >= x.de && t < x.ate);
  if (!tm) return null;
  const ent = (t - tm.de) * fps; const sai = (tm.ate - t) * fps;
  const s = interpolate(ent, [0, 5, 8], [0.4, 1.12, 1], {extrapolateRight: 'clamp'}) * interpolate(sai, [0, 5], [0.6, 1], {extrapolateRight: 'clamp'});
  const o = Math.min(interpolate(ent, [0, 3], [0, 1], {extrapolateRight: 'clamp'}), interpolate(sai, [0, 4], [0, 1], {extrapolateRight: 'clamp'}));
  return (
    <div style={{position: 'absolute', top: 250, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{transform: `rotate(-3deg) scale(${s})`, background: '#FFD21F', border: '10px solid #0E0E0E', borderRadius: 26,
        padding: '18px 40px', boxShadow: '0 12px 0 rgba(0,0,0,.35)', maxWidth: 940}}>
        <span style={{fontFamily: FONTE, fontWeight: 700, fontSize: tm.texto.length > 16 ? 70 : 96, color: '#0E0E0E',
          textTransform: 'uppercase', lineHeight: 1.05, display: 'block', textAlign: 'center'}}>{tm.texto}</span>
      </div>
    </div>
  );
};

const Base: React.FC<{p: CidadeBloquinhosProps; n: number}> = ({p, n}) => {
  if (p.video) {
    return (
      <Freeze frame={n - 1}>
        <OffthreadVideo src={staticFile(p.video)} muted style={{width: '100%', height: '100%'}}/>
      </Freeze>
    );
  }
  return <Img src={staticFile((p.quadros ?? '').replace('{n}', String(n).padStart(4, '0')))} style={{width: '100%', height: '100%'}}/>;
};

export const CidadeBloquinhos: React.FC<CidadeBloquinhosProps> = (p) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const n = mapaQuadro(f, p.rebobinar, p.totalQuadros);
  const ocultar = (t: number) => p.rebobinar.some((r) => r.encaixe !== 'substitui' && t * fps >= r.em && t * fps < r.em + r.dur);
  return (
    <AbsoluteFill style={{background: '#D6ECF5'}}>
      <style>{`@font-face{font-family:BloqSora;src:url('${staticFile('fonts/sora-700.ttf')}')}`}</style>
      <Base p={p} n={n}/>
      <CamadaRebobinar rb={p.rebobinar}/>
      <CartaoTermo termos={p.termos ?? []}/>
      <Legenda palavras={p.palavras} top={p.topoLegenda ?? 1180} cor={p.corDestaque ?? '#FFD21F'} ocultar={ocultar}/>
    </AbsoluteFill>
  );
};

export const cidadeBloquinhosDemo: CidadeBloquinhosProps = {
  quadros: 'bloquinhos/amostra/q/f_{n}.png', totalQuadros: 120, duracao: 150,
  rebobinar: [{em: 112, dur: 26, volta: 70}],
  palavras: [
    {w: 'Se', s: 0.1, e: 0.25}, {w: 'tu', s: 0.25, e: 0.4}, {w: 'quer', s: 0.4, e: 0.65},
    {w: 'guardar', s: 0.7, e: 1.05}, {w: 'dinheiro,', s: 1.05, e: 1.5},
    {w: 'tu', s: 1.6, e: 1.75}, {w: 'enche', s: 1.75, e: 2.0}, {w: 'uma', s: 2.0, e: 2.15}, {w: 'mala.', s: 2.15, e: 2.6},
    {w: 'Mas', s: 2.75, e: 2.95}, {w: 'o', s: 2.95, e: 3.02}, {w: 'fiscal', s: 3.02, e: 3.4},
    {w: 'pergunta', s: 3.45, e: 3.75}, {w: 'de', s: 3.75, e: 3.82}, {w: 'onde', s: 3.82, e: 4.0},
    {w: 'veio.', s: 4.0, e: 4.4},
    {w: 'Então', s: 4.62, e: 4.9},
  ],
};
