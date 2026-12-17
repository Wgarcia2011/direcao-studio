// Template "Sticker Pop": fala 9:16 com legenda em blocos curtos (caixa preta, Bebas),
// objetos 3D do Blender (sequências PNG RGBA) que saltam na palavra-âncora e saem em corte seco,
// punch-ins de zoom e círculo vermelho de destaque. Tudo vem do plano (props).
import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig, interpolate, spring,
  continueRender, delayRender} from 'remotion';

export type StickerEnter = 'pop' | 'drop' | 'slide';
export type StickerPopProps = {
  video: string; startFrom?: number; duration: number; muted?: boolean;
  shots?: {t: number; s: number; x?: number; y?: number}[];
  captions: {t: number; e: number; text: string}[];
  captionY?: number; captionSize?: number; font?: string;
  stickers?: {t: number; dur: number; src: string; frames: number; x: number; y: number; w: number;
    enter?: StickerEnter; shake?: boolean; tilt?: number}[];
  circles?: {t: number; dur: number; x: number; y: number; r: number}[];
};

const W = 1080, H = 1920;
const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};

export const validateStickerPop = (p: StickerPopProps) => {
  if (!p.video) throw new Error('video obrigatório');
  if (!(p.duration > 0)) throw new Error('duration deve ser > 0');
  for (const s of p.stickers ?? []) if (!(s.frames > 0) || !s.src) throw new Error(`sticker inválido em ${s.t}`);
};

const useFont = (file: string) => {
  const [h] = React.useState(() => delayRender('fonte'));
  React.useEffect(() => {
    const f = new FontFace('StickerPopFont', `url(${staticFile(file)})`);
    f.load().then(ff => {document.fonts.add(ff); continueRender(h);}).catch(() => continueRender(h));
  }, [file, h]);
};

const Base: React.FC<{p: StickerPopProps; t: number}> = ({p, t}) => {
  const shot = [...(p.shots ?? [])].reverse().find(s => t >= s.t);
  const s = shot?.s ?? 1, x = shot?.x ?? .5, y = shot?.y ?? .4;
  return <AbsoluteFill style={{transform: `scale(${s})`, transformOrigin: `${x * 100}% ${y * 100}%`}}>
    <OffthreadVideo src={staticFile(p.video)} startFrom={Math.round((p.startFrom ?? 0) * 30)} muted={p.muted}
      style={{width: W, height: H, objectFit: 'cover'}}/>
  </AbsoluteFill>;
};

const Sticker: React.FC<{s: NonNullable<StickerPopProps['stickers']>[number]; f: number; fps: number}> = ({s, f, fps}) => {
  const local = f - Math.round(s.t * fps);
  if (local < 0 || local >= Math.round(s.dur * fps)) return null;
  const sp = spring({frame: local, fps, config: {damping: 11, stiffness: 190, mass: .7}});
  const grow = interpolate(local, [0, s.dur * fps], [0, .07], clamp);
  let scale = interpolate(sp, [0, 1], [.68, 1]) + grow, dx = 0, dy = 0, rot = s.tilt ?? 0;
  const enter = s.enter ?? 'pop';
  if (enter === 'drop') {dy = interpolate(sp, [0, 1], [-H * .45, 0]); scale = 1 + grow;}
  if (enter === 'slide') {
    dx = interpolate(sp, [0, 1], [-W * .8, 0]) + interpolate(local, [0, s.dur * fps], [0, W * .06], clamp);
    scale = 1 + grow * .5;
  }
  if (s.shake) rot += Math.sin(local * 1.9) * 7 * Math.exp(-local / 9);
  const idx = Math.min(local, s.frames - 1) + 1;
  const w = s.w * W;
  return <Img src={staticFile(`${s.src}/${String(idx).padStart(4, '0')}.png`)} style={{
    position: 'absolute', width: w, height: w, left: s.x * W - w / 2 + dx, top: s.y * H - w / 2 + dy,
    transform: `scale(${scale}) rotate(${rot}deg)`, opacity: interpolate(local, [0, 2], [0, 1], clamp),
    filter: 'drop-shadow(0 22px 26px rgba(0,0,0,.45))'}}/>;
};

const Circle: React.FC<{c: NonNullable<StickerPopProps['circles']>[number]; f: number; fps: number}> = ({c, f, fps}) => {
  const local = f - Math.round(c.t * fps);
  if (local < 0 || local >= Math.round(c.dur * fps)) return null;
  const r = c.r * W, draw = interpolate(local, [0, 9], [0, 1], {...clamp});
  const len = 2 * Math.PI * r;
  return <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
    <circle cx={c.x * W} cy={c.y * H} r={r} fill="none" stroke="#ff1f2d" strokeWidth={14} strokeLinecap="round"
      strokeDasharray={len} strokeDashoffset={len * (1 - draw)} transform={`rotate(-90 ${c.x * W} ${c.y * H})`}
      style={{filter: 'drop-shadow(0 4px 8px rgba(0,0,0,.5))'}}/>
  </svg>;
};

export const StickerPop: React.FC<StickerPopProps> = p => {
  const f = useCurrentFrame(), {fps} = useVideoConfig(), t = f / fps;
  useFont(p.font ?? 'fonts/bebas-neue.ttf');
  const cap = p.captions.find(c => t >= c.t && t < c.e);
  return <AbsoluteFill style={{background: '#000'}}>
    <Base p={p} t={t}/>
    {(p.circles ?? []).map((c, i) => <Circle key={i} c={c} f={f} fps={fps}/>)}
    {(p.stickers ?? []).map((s, i) => <Sticker key={i} s={s} f={f} fps={fps}/>)}
    {cap && <div style={{position: 'absolute', left: 60, right: 60, top: (p.captionY ?? .64) * H,
      display: 'flex', justifyContent: 'center', transform: 'translateY(-50%)'}}>
      <span style={{fontFamily: 'StickerPopFont, Impact, sans-serif', fontSize: p.captionSize ?? 82, lineHeight: 1.08,
        color: '#fff', background: 'rgba(12,12,14,.86)', padding: '6px 18px 2px', borderRadius: 12,
        textAlign: 'center', letterSpacing: 1, textTransform: 'uppercase', maxWidth: 820,
        boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'}}>{cap.text}</span>
    </div>}
  </AbsoluteFill>;
};

export const stickerPopDemo: StickerPopProps = {
  video: 'projects/stickerpop-exemplo/base.mp4', duration: 4,
  captions: [{t: 0, e: 2, text: 'exemplo sintético'}, {t: 2, e: 4, text: 'sticker pop'}],
  stickers: [],
};
