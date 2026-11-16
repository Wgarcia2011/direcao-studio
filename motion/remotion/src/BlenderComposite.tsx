import React from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame, interpolate} from 'remotion';
import {editorialIdentity} from './identity';

export type BlenderCompositeProps = {
  video: string; width: number; height: number; fps: number; durationInFrames: number;
};

export const blenderCompositeDemo: BlenderCompositeProps = {
  video:'motion-assets/blender/elementos.mp4', width:960, height:540, fps:24, durationInFrames:96,
};

export function validateBlenderComposite(p: BlenderCompositeProps) {
  if (!p.video.startsWith('motion-assets/blender/') || p.video.includes('..') || !p.video.endsWith('.mp4')) throw new Error('Use MP4 local em public/motion-assets/blender');
  if (![[960,540],[1920,1080],[540,960],[1080,1920]].some(([w,h])=>p.width===w&&p.height===h)) throw new Error('Dimensões inválidas');
  if (![24,30,60].includes(p.fps) || !Number.isInteger(p.durationInFrames) || p.durationInFrames<1) throw new Error('Tempos inválidos');
}

/** Render 3D como mídia; selo 2D por frames. Sem editor de montagem paralelo. */
export const BlenderComposite: React.FC<BlenderCompositeProps> = (props) => {
  validateBlenderComposite(props);
  const frame = useCurrentFrame();
  const colors = editorialIdentity.colors;
  return <AbsoluteFill style={{backgroundColor:colors.ink}}>
    <OffthreadVideo src={staticFile(props.video)} muted style={{width:'100%',height:'100%',objectFit:'contain'}}/>
    <div style={{position:'absolute',right:'7.5%',top:'8%',padding:'12px 18px',backgroundColor:colors.paper,color:colors.ink,fontFamily:'monospace',fontSize:props.width*.015,letterSpacing:1,opacity:interpolate(frame,[0,props.fps*.6],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})}}>BLENDER + REMOTION</div>
  </AbsoluteFill>;
};
