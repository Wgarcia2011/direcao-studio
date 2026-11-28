// Template "Legenda Cinética Dourada + CTA": fala 9:16 com câmera por pessoa, legenda empilhada
// (palavras pequenas + palavra-chave grande com brilho), inserts com flash e cenas de título.
// Tudo vem do plano (props). Silencioso: voz e música entram no Concat.
import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, interpolate, Easing} from 'remotion';

const FPS = 30, W = 1080, H = 1920;
const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const out = Easing.bezier(.16, 1, .3, 1);
const ramp = (t: number, a: number, d = .35) => interpolate(t, [a, a + d], [0, 1], {...clamp, easing: out});
const win = (t: number, a: number, b: number, i = .3, o = .22) => ramp(t, a, i) * (1 - ramp(t, b - o, o));
const inside = (t: number, r: [number, number][] = []) => r.some(([a, b]) => t >= a && t < b);

export type Tok = {w: string; t: number; e?: number};
export type Leg = {start: number; until: number; before: Tok[]; key: Tok[]; after: Tok[]};
type Span = {a: number; b: number};
export type LegendaCineticaProps = {
  dir: string; duration: number; base: string;
  theme?: {key?: string; keyDark?: string; cream?: string; fontKey?: string; fontSmall?: string; grade?: boolean};
  people: Record<string, {x: number; y: number}>;
  shots: {t: number; on: string; s?: number}[];
  captions: Leg[]; captionY?: number; captionYAt?: [number, number, number][]; hideCaptions?: [number, number][];
  hook?: {small: string; key: string; until: number};
  tags?: (Span & {name: string; firm: string; side: 'l' | 'r'; logo?: string; top?: number})[];
  inserts?: (Span & {src: string; skip?: number})[];
  cutaways?: (Span & {src: string})[];
  gray?: [number, number][]; blur?: [number, number][];
  cards?: (Span & {text: string})[];
  splits?: (Span & {top: string; bottom: string; labelTop?: string; labelBottom?: string; pill?: {small: string; key: string}})[];
  stamps?: (Span & {at: number; x: number; y: number; ring: string; center: string})[];
  strikes?: (Span & {kicker: string; old: string; strikeAt: number; small: string; key: string; keyAt: number; pickAt?: number; pills?: {label: string; at: number}[]})[];
  pillStacks?: (Span & {small: string; key: string; items: {label: string; at: number}[]})[];
  memories?: (Span & {title: string; cards: {src: string; at: number}[]})[];
  badges?: (Span & {text: string})[];
  sweeps?: number[];
  manualStacks?: (Span & {y: number; before: string; key: string})[];
  pickFrames?: {dir: string; count: number};
  picks?: {at: number; size: number; x: number; y: number}[];
};

export const legendaCineticaDemo: LegendaCineticaProps = {
  dir: 'projects/legenda-cinetica-demo/', duration: 8, base: 'base.mp4',
  people: {a: {x: .3, y: .34}, b: {x: .7, y: .34}, both: {x: .5, y: .34}},
  shots: [{t: 0, on: 'both', s: 1.02}, {t: 3, on: 'a'}, {t: 5.5, on: 'b'}],
  hook: {small: 'Exemplo de', key: 'gancho', until: 2.6},
  captions: [
    {start: .4, until: 2.9, before: [{w: 'esta', t: .5}, {w: 'é', t: .7}, {w: 'uma', t: .8}], key: [{w: 'legenda', t: 1.0}], after: [{w: 'sintética', t: 1.5}]},
    {start: 3.0, until: 5.4, before: [{w: 'palavra', t: 3.1}], key: [{w: 'grande', t: 3.5}], after: []},
    {start: 5.5, until: 7.8, before: [{w: 'com', t: 5.6}, {w: 'muito', t: 5.8}], key: [{w: 'brilho', t: 6.1}], after: [{w: 'dourado', t: 6.6}]},
  ],
  tags: [{a: 3.1, b: 5.3, name: 'PESSOA A', firm: 'Empresa Exemplo', side: 'l'}],
  cards: [{a: 2.6, b: 3.0, text: 'oficialmente'}],
};

export const LegendaCinetica: React.FC<LegendaCineticaProps> = (p) => {
  const f = useCurrentFrame(); const t = f / FPS;
  const S = (x: string) => staticFile(p.dir + x);
  const KEY = p.theme?.key ?? '#f2c14e', KEY_D = p.theme?.keyDark ?? '#9c6a17', CREAM = p.theme?.cream ?? '#f6efe2', INK = '#15110c';
  const JK = 'LCKey, Arial Black, sans-serif', JKS = 'LCSmall, Arial, sans-serif';
  const GLOW = `0 0 22px ${KEY}8c, 0 0 60px ${KEY}38, 0 6px 22px rgba(0,0,0,.6)`;
  const SHADOW = '0 3px 14px rgba(0,0,0,.7)';

  // ---- câmera ----
  const shots = p.shots;
  let k = 0; for (let i = 0; i < shots.length; i++) if (t >= shots[i].t) k = i;
  const sh = shots[k]; const who = p.people[sh.on] ?? p.people.both ?? {x: .5, y: .34};
  const s0 = sh.s ?? (sh.on === 'both' ? 1.04 : 1.32);
  const s = s0 + (t - sh.t) * .014;
  const tx = Math.min(0, Math.max(W - W * s, W / 2 - who.x * W * s));
  const ty = Math.min(0, Math.max(H - H * s, H * .42 - who.y * H * s));
  const gray = (p.gray ?? []).reduce((m, [a, b]) => Math.max(m, ramp(t, a, .6) * (1 - ramp(t, b, .6))), 0);
  const blur = (p.blur ?? []).reduce((m, [a, b]) => Math.max(m, win(t, a, b, .3, .25)), 0);
  const grade = p.theme?.grade === false ? '' : 'contrast(1.05) ';

  // ---- peças ----
  const smallWord = (w: string, at: number, i: number) => {
    const v = ramp(t, at - .04, .18);
    return <span key={i} style={{display: 'inline-block', marginRight: 14, opacity: v, transform: `translateY(${(1 - v) * 16}px)`, filter: `blur(${(1 - v) * 8}px)`}}>{w}</span>;
  };
  const CLEAN = (x: string) => x.replace(/[,.;]+$/g, '');
  const Stack = ({leg, y}: {leg: Leg; y: number}) => {
    const keyTxt = leg.key.map(x => CLEAN(x.w)).join(' ');
    const size = Math.min(172, Math.floor(1000 / (Math.max(4, keyTxt.length) * .62)));
    const fade = 1 - ramp(t, leg.until - .12, .12);
    const kv = ramp(t, leg.key[0].t - .03, .24);
    const line = (toks: Tok[], self: 'flex-start' | 'flex-end', m: object) => <div style={{alignSelf: self, fontFamily: JKS, fontWeight: 600, fontSize: 54, color: '#fff', textShadow: SHADOW, letterSpacing: -1, whiteSpace: 'nowrap', ...m}}>{toks.map((x, i) => smallWord(CLEAN(x.w), x.t, i))}</div>;
    return <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', opacity: fade}}>
      <div style={{display: 'inline-flex', flexDirection: 'column', maxWidth: 1000}}>
        {leg.before.length > 0 && line(leg.before, 'flex-start', {marginBottom: -size * .1})}
        <div style={{fontFamily: JK, fontWeight: 800, fontSize: size, lineHeight: 1, letterSpacing: -size * .035, color: KEY, textShadow: GLOW, whiteSpace: 'nowrap', textAlign: 'center',
          opacity: kv, transform: `scale(${interpolate(kv, [0, 1], [1.28, 1])})`, filter: `blur(${(1 - kv) * 14}px)`}}>{keyTxt}</div>
        {leg.after.length > 0 && line(leg.after, 'flex-end', {marginTop: -size * .06})}
      </div>
    </div>;
  };
  const toLeg = (a: number, b: number, before: string, key: string): Leg => {
    const ws = before.split(' ').filter(Boolean);
    return {start: a, until: b, before: ws.map((w, i) => ({w, t: a + .05 + i * .13})), key: [{w: key, t: a + .1 + ws.length * .13}], after: []};
  };
  const flashes = new Set<number>();
  const addF = (x: Span) => {flashes.add(x.a); flashes.add(x.b);};
  [...(p.inserts ?? []), ...(p.cutaways ?? []), ...(p.cards ?? []), ...(p.splits ?? []), ...(p.strikes ?? []), ...(p.memories ?? [])].forEach(addF);
  const Pane = ({top, who: w}: {top: number; who: {x: number; y: number}}) => {
    const sc = 1.55, h = H / 2, faceY = top === 0 ? 440 : 560;
    const x0 = Math.min(0, Math.max(W - W * sc, W / 2 - w.x * W * sc)), y0 = Math.min(0, Math.max(h - H * sc, faceY - w.y * H * sc));
    return <div style={{position: 'absolute', left: 0, top, width: W, height: h, overflow: 'hidden'}}>
      <div style={{position: 'absolute', width: W, height: H, transformOrigin: '0 0', transform: `translate(${x0}px,${y0}px) scale(${sc})`}}>
        <OffthreadVideo src={S(p.base)} muted style={{width: W, height: H}}/></div></div>;
  };
  const Half = ({src, top}: {src: string; top: number}) => src.startsWith('@')
    ? <Pane top={top} who={p.people[src.slice(1)]}/>
    : <div style={{position: 'absolute', left: 0, top, width: W, height: H / 2, overflow: 'hidden'}}><OffthreadVideo src={S(src)} muted style={{width: W, height: H, marginTop: -H / 4}}/></div>;
  const Pick = ({at, size, x, y}: {at: number; size: number; x: number; y: number}) => {
    if (!p.pickFrames || t < at) return null;
    const i = Math.min(p.pickFrames.count, Math.max(1, Math.floor((t - at) * FPS) + 1));
    return <Img src={S(p.pickFrames.dir + String(i).padStart(4, '0') + '.png')} style={{position: 'absolute', width: size, height: size, left: x - size / 2, top: y - size / 2}}/>;
  };
  const Pill = ({at, label, top, big}: {at: number; label: string; top: number; big?: boolean}) => {
    const v = ramp(t, at, .3);
    return <div style={{position: 'absolute', left: 0, right: 0, top, display: 'flex', justifyContent: 'center', opacity: v, transform: `translateY(${(1 - v) * 40}px) scale(${.8 + .2 * v})`}}>
      <div style={{background: CREAM, color: INK, fontFamily: JK, fontSize: big ? 76 : 44, letterSpacing: -1.5, padding: big ? '22px 56px' : '14px 34px', borderRadius: 80, boxShadow: '0 14px 40px rgba(0,0,0,.45)', display: 'flex', gap: 18}}>
        <span style={{color: KEY_D}}>✓</span>{label}</div></div>;
  };
  const leg = inside(t, p.hideCaptions) ? undefined : p.captions.find(b => t >= b.start && t < b.until);
  const capY = (p.captionYAt ?? []).find(([a, b]) => t >= a && t < b)?.[2] ?? p.captionY ?? 1160;

  return <AbsoluteFill style={{background: '#000'}}>
    <style>{`@font-face{font-family:LCKey;src:url('${S(p.theme?.fontKey ?? 'fonts/key.ttf')}');font-weight:800}
      @font-face{font-family:LCSmall;src:url('${S(p.theme?.fontSmall ?? 'fonts/small.ttf')}');font-weight:600}`}</style>
    {/* base com câmera */}
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <div style={{position: 'absolute', width: W, height: H, transformOrigin: '0 0', transform: `translate(${tx}px,${ty}px) scale(${s})`}}>
        <OffthreadVideo src={S(p.base)} muted style={{width: W, height: H, filter: `${grade}saturate(${1.04 * (1 - gray)}) blur(${blur * 16}px) brightness(${1 - blur * .5 - gray * .08})`}}/>
      </div>
    </AbsoluteFill>
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%,rgba(0,0,0,0) 50%,rgba(20,12,4,.38) 100%)'}}/>
    <AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(0,0,0,0) 48%,rgba(10,7,3,.32) 72%,rgba(10,7,3,.5) 100%)'}}/>

    {p.hook && t < p.hook.until && <>
      <AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(8,6,3,.7) 0%,rgba(8,6,3,.35) 18%,rgba(0,0,0,0) 30%)', opacity: 1 - ramp(t, p.hook.until - .2, .2)}}/>
      <div style={{opacity: 1 - ramp(t, p.hook.until - .2, .2)}}><Stack y={70} leg={toLeg(.1, p.hook.until, p.hook.small, p.hook.key)}/></div>
    </>}
    {(p.tags ?? []).map((g, i) => t >= g.a && t < g.b && <div key={i} style={{position: 'absolute', top: g.top ?? 860, [g.side === 'l' ? 'left' : 'right']: 50, opacity: win(t, g.a, g.b, .4, .25),
      transform: `translateX(${(1 - win(t, g.a, g.b, .4, .25)) * (g.side === 'l' ? -60 : 60)}px)`, display: 'flex', alignItems: 'center', gap: 18, background: '#14110dee', borderRadius: 26, padding: '16px 30px 16px 18px'}}>
      {g.logo ? <Img src={S(g.logo)} style={{width: 62, height: 64, objectFit: 'contain'}}/> :
        <div style={{width: 62, height: 62, borderRadius: 31, border: `3px solid ${KEY}`, display: 'grid', placeItems: 'center', fontFamily: JK, color: KEY, fontSize: 34}}>{g.firm[0]}</div>}
      <div><div style={{fontFamily: JK, color: '#fff', fontSize: 40}}>{g.name}</div><div style={{fontFamily: JKS, color: KEY, fontSize: 28}}>{g.firm}</div></div>
    </div>)}

    {(p.inserts ?? []).map((x, i) => <Sequence key={'i' + i} from={Math.round(x.a * FPS)} durationInFrames={Math.max(1, Math.round((x.b - x.a) * FPS))} layout="none">
      <InsertInner src={S(x.src)} dur={Math.round((x.b - x.a) * FPS)} skip={x.skip ?? 0}/></Sequence>)}
    {(p.splits ?? []).map((x, i) => t >= x.a && t < x.b && <AbsoluteFill key={'s' + i} style={{background: '#000'}}>
      <Half src={x.top} top={0}/><Half src={x.bottom} top={H / 2}/>
      <div style={{position: 'absolute', left: 0, right: 0, top: H / 2 - 3, height: 6, background: KEY, boxShadow: `0 0 30px ${KEY}b3`}}/>
      {x.labelTop && <div style={{position: 'absolute', left: 50, top: 80, fontFamily: JK, fontSize: 56, color: '#fff', background: '#14110dd9', padding: '8px 30px 12px', borderRadius: 40, opacity: ramp(t, x.a + .05)}}>{x.labelTop}</div>}
      {x.labelBottom && <div style={{position: 'absolute', right: 50, bottom: 120, fontFamily: JK, fontSize: 56, color: KEY, background: '#14110dd9', padding: '8px 30px 12px', borderRadius: 40, opacity: ramp(t, x.a + .25)}}>{x.labelBottom}</div>}
      {x.pill && <div style={{position: 'absolute', left: 0, right: 0, top: H / 2 - 66, display: 'flex', justifyContent: 'center', opacity: ramp(t, x.a + .2)}}>
        <div style={{background: CREAM, color: INK, fontFamily: JKS, fontSize: 46, padding: '20px 44px', borderRadius: 70}}>{x.pill.small} <span style={{fontFamily: JK, color: KEY_D}}>{x.pill.key}</span></div></div>}
    </AbsoluteFill>)}
    {(p.cards ?? []).map((x, i) => t >= x.a && t < x.b && <AbsoluteFill key={'c' + i} style={{background: '#fbf8f2'}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 850, textAlign: 'center', fontFamily: JK, fontSize: 132, letterSpacing: -5, color: KEY_D, opacity: ramp(t, x.a + .04, .22), filter: `blur(${(1 - ramp(t, x.a + .04, .22)) * 12}px)`}}>{x.text}</div>
      <div style={{position: 'absolute', left: 170, right: 170, top: 1020, height: 7, borderRadius: 4, background: KEY_D, transformOrigin: 'left', transform: `scaleX(${ramp(t, x.a + .3, .4)})`}}/>
    </AbsoluteFill>)}
    {(p.stamps ?? []).map((x, i) => t >= x.a && t < x.b && ramp(t, x.at, .3) > 0 && <div key={'st' + i} style={{position: 'absolute', left: x.x - 150, top: x.y - 150, width: 300, height: 300,
      opacity: Math.min(1, ramp(t, x.at, .3) * 2), transform: `scale(${interpolate(ramp(t, x.at, .3), [0, .7, 1], [2.4, .92, 1])}) rotate(${-14 + (t - x.at) * 6}deg)`}}>
      <svg viewBox="0 0 300 300" width="300" height="300"><defs><path id={'ring' + i} d="M150,150 m-110,0 a110,110 0 1,1 220,0 a110,110 0 1,1 -220,0"/></defs>
        <circle cx="150" cy="150" r="140" fill="rgba(10,8,5,.35)" stroke={KEY} strokeWidth="6"/><circle cx="150" cy="150" r="122" fill="none" stroke={KEY} strokeWidth="2" strokeDasharray="4 8"/>
        <text fill={KEY} fontFamily="LCKey" fontSize="21" letterSpacing="4"><textPath href={'#ring' + i}>{x.ring}</textPath></text>
        <text x="150" y="166" textAnchor="middle" fill={KEY} fontFamily="LCKey" fontSize="46">{x.center}</text></svg></div>)}
    {(p.strikes ?? []).map((x, i) => t >= x.a && t < x.b && <AbsoluteFill key={'k' + i} style={{background: 'radial-gradient(circle at 50% 46%,#3a2a12 0%,#120d07 48%,#050403 100%)'}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 230, textAlign: 'center', opacity: win(t, x.a, (x.pickAt ?? x.b) + .65, .2, .25)}}>
        <div style={{fontFamily: JKS, fontSize: 40, color: '#cbbfa9', letterSpacing: 8}}>{x.kicker}</div>
        <div style={{position: 'relative', display: 'inline-block', marginTop: 16}}>
          <div style={{fontFamily: JK, fontSize: 150, color: '#fff', letterSpacing: -5, opacity: 1 - .55 * ramp(t, x.strikeAt + .15)}}>{x.old}</div>
          <div style={{position: 'absolute', left: -14, right: -14, top: '50%', height: 14, background: '#d8432f', borderRadius: 7, transformOrigin: 'left', transform: `scaleX(${ramp(t, x.strikeAt, .3)}) rotate(-3deg)`}}/>
        </div></div>
      {x.pickAt !== undefined && <Pick at={x.pickAt} size={1140} x={540} y={880}/>}
      <Stack y={1390} leg={{start: x.a, until: x.b, before: [{w: x.small, t: x.keyAt - .4}], key: [{w: x.key, t: x.keyAt}], after: []}}/>
      {(x.pills ?? []).length > 0 && <div style={{position: 'absolute', left: 0, right: 0, top: 130, display: 'flex', justifyContent: 'center', gap: 22}}>
        {x.pills!.map(pl => <div key={pl.label} style={{background: CREAM, color: INK, fontFamily: JK, fontSize: 46, padding: '14px 34px', borderRadius: 60, opacity: ramp(t, pl.at, .28)}}>{pl.label}</div>)}</div>}
    </AbsoluteFill>)}
    {(p.pillStacks ?? []).map((x, i) => t >= x.a && t < x.b && <div key={'ps' + i} style={{opacity: win(t, x.a, x.b, .25, .25)}}>
      <Stack y={560} leg={toLeg(x.a, x.b + 1, x.small, x.key)}/>
      {x.items.map((it, j) => <Pill key={j} at={it.at} label={it.label} top={820 + j * 150} big/>)}
    </div>)}
    {(p.memories ?? []).map((x, i) => t >= x.a && t < x.b && <AbsoluteFill key={'m' + i} style={{background: 'radial-gradient(circle at 50% 40%,#2a2620 0%,#0d0c0a 60%,#050505 100%)'}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 120, textAlign: 'center', opacity: ramp(t, x.a + .05, .3)}}>
        <div style={{fontFamily: JK, fontSize: 64, color: '#f4efe6'}}>{x.title}</div>
        <div style={{margin: '14px auto 0', width: 220, height: 4, background: KEY, transform: `scaleX(${ramp(t, x.a + .2, .4)})`}}/></div>
      {x.cards.map((c, j) => {const v = ramp(t, c.at, .4); const pos = [[70, 300, -7], [510, 340, 6], [290, 420, -2]][j % 3];
        return v > 0 && <div key={j} style={{position: 'absolute', left: pos[0], top: pos[1], width: 500, height: 680, background: '#f4efe6', padding: 16, paddingBottom: 70, borderRadius: 10,
          boxShadow: '0 30px 70px rgba(0,0,0,.6)', opacity: v, transform: `translateY(${(1 - v) * -90}px) rotate(${pos[2] + (1 - v) * 8}deg) scale(${1.1 - .1 * v})`}}>
          <div style={{width: '100%', height: '100%', overflow: 'hidden', borderRadius: 4}}><Sequence from={Math.round(c.at * FPS)} layout="none">
            <OffthreadVideo src={S(c.src)} muted style={{width: 468, height: 832, marginTop: -110, filter: 'grayscale(1) contrast(1.1)'}}/></Sequence></div></div>;})}
    </AbsoluteFill>)}
    {(p.cutaways ?? []).map((x, i) => <Sequence key={'cw' + i} from={Math.round(x.a * FPS)} durationInFrames={Math.max(1, Math.round((x.b - x.a) * FPS))} layout="none">
      <AbsoluteFill><OffthreadVideo src={S(x.src)} muted style={{width: W, height: H}}/></AbsoluteFill></Sequence>)}
    {(p.manualStacks ?? []).map((x, i) => t >= x.a && t < x.b && <Stack key={'ms' + i} y={x.y} leg={toLeg(x.a, x.b, x.before, x.key)}/>)}
    {(p.badges ?? []).map((x, i) => t >= x.a && t < x.b && <div key={'b' + i} style={{position: 'absolute', left: 0, right: 0, top: 150, display: 'flex', justifyContent: 'center', opacity: win(t, x.a, x.b, .3, .3)}}>
      <div style={{background: '#1f9d55', color: '#fff', fontFamily: JK, fontSize: 48, padding: '18px 40px', borderRadius: 70, transform: `scale(${interpolate(ramp(t, x.a, .3), [0, .7, 1], [.4, 1.08, 1])})`}}>{x.text}</div></div>)}
    {(p.sweeps ?? []).map((a, i) => t >= a && t < a + .9 && <AbsoluteFill key={'w' + i} style={{mixBlendMode: 'screen',
      background: `linear-gradient(115deg,rgba(0,0,0,0) ${interpolate(t, [a, a + .9], [-40, 100])}%,rgba(255,214,120,.38) ${interpolate(t, [a, a + .9], [-20, 120])}%,rgba(0,0,0,0) ${interpolate(t, [a, a + .9], [0, 140])}%)`}}/>)}
    {leg && <Stack leg={leg} y={capY}/>}
    {(p.picks ?? []).map((x, i) => <Pick key={'p' + i} {...x}/>)}
    {[...flashes].map(a => {const d = Math.abs(t - a); return d <= .12 && a > 0 && a < p.duration ? <AbsoluteFill key={'f' + a} style={{background: '#fff', opacity: (1 - d / .12) * .85}}/> : null;})}
  </AbsoluteFill>;
};

const InsertInner: React.FC<{src: string; dur: number; skip: number}> = ({src, dur, skip}) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, dur], [1.12, 1.0], {...clamp, easing: Easing.out(Easing.quad)});
  return <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
    <OffthreadVideo src={src} startFrom={Math.round(skip * FPS)} muted style={{width: W, height: H, transform: `scale(${s})`, filter: 'contrast(1.06) saturate(1.05)'}}/>
    <AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(0,0,0,.4) 0%,rgba(0,0,0,0) 28%,rgba(0,0,0,.15) 52%,rgba(0,0,0,.6) 100%)'}}/>
  </AbsoluteFill>;
};

export const validateLegendaCinetica = (p: LegendaCineticaProps) => {
  if (!p.dir || !p.base) throw new Error('dir e base são obrigatórios');
  if (!(p.duration > 0)) throw new Error('duration deve ser > 0');
  if (!p.shots?.length || p.shots[0].t !== 0) throw new Error('shots deve começar em t=0');
  for (const sh of p.shots) if (!p.people[sh.on]) throw new Error(`shot.on "${sh.on}" não existe em people`);
  for (const c of p.captions) if (!c.key?.length) throw new Error(`legenda em ${c.start}s sem palavra-chave`);
};
