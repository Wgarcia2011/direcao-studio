import React from 'react';
import {AbsoluteFill,Img,OffthreadVideo,Sequence,staticFile,interpolate,useCurrentFrame,useVideoConfig} from 'remotion';
import {MotionFloatingCard} from './biblioteca/cardsFluidos/MotionFloatingCard';
import {darkCadernoPalette} from './biblioteca/MotionCadernoEditorial';

export type CardsCadernoBlenderProps={video:string;blenderFrames:string;duration:number;title:string;label:string;stage:string;sections?:{from:number;stage:string}[]};
export const cardsCadernoBlenderDemo:CardsCadernoBlenderProps={video:'local/fixture.mp4',blenderFrames:'local/fixture/frames',duration:8,title:'Trabalho na bancada',label:'AMOSTRA',stage:'Detalhes da instalação'};
const clamp={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
export function validateCardsCadernoBlender(p:CardsCadernoBlenderProps){
  for(const path of [p.video,p.blenderFrames])if(!path.startsWith('local/')||path.includes('..')||path.includes('://'))throw Error('Use apenas mídia local do projeto');
  if(!Number.isFinite(p.duration)||p.duration<4||p.duration>30||!Number.isInteger(p.duration*30))throw Error('Duração inválida');
  if(!p.title||p.title.length>45||!p.stage||p.stage.length>45)throw Error('Texto inválido');
  if(p.sections?.some((s,i)=>!Number.isFinite(s.from)||s.from<0||s.from>=p.duration||!s.stage||s.stage.length>45||(i===0?s.from!==0:s.from<=p.sections![i-1].from)))throw Error('Seções inválidas');
  if(p.sections?.some((s,i)=>(p.sections![i+1]?.from??p.duration)-s.from<4))throw Error('Use pelo menos quatro segundos por seção');
}

/** Mesmo repertório de cards e caderno; vídeo horizontal preservado e PNG 3D com alfa. */
export const CardsCadernoBlender:React.FC<CardsCadernoBlenderProps>=(p)=>{
  validateCardsCadernoBlender(p);
  const frame=useCurrentFrame(),{fps}=useVideoConfig(),t=frame/fps;
  const end=Math.round(p.duration*fps);
  const sections=p.sections?.length?p.sections:[{from:0,stage:p.stage}];
  const sectionIndex=sections.reduce((found,s,i)=>t>=s.from?i:found,0);
  const section=sections[sectionIndex],sectionEnd=sections[sectionIndex+1]?.from??p.duration;
  const age=t-section.from,sectionDuration=sectionEnd-section.from;
  const artOpacity=interpolate(age,[2.3,3,sectionDuration-.5,sectionDuration],[0,1,1,0],clamp);
  const modelFrame=Math.max(1,Math.min(120,Math.floor((age-2.3)*fps)+1));
  const pal=darkCadernoPalette;
  return <AbsoluteFill style={{backgroundColor:pal.paper,color:pal.text,fontFamily:'Arial',overflow:'hidden'}}>
    <AbsoluteFill style={{backgroundImage:`radial-gradient(${pal.graph}50 1.5px,transparent 1.5px)`,backgroundSize:'38px 38px',opacity:.42}}/>
    <div style={{position:'absolute',left:140,top:235,fontSize:24,letterSpacing:5,color:pal.accent}}>{p.label}</div>
    <div style={{position:'absolute',left:140,top:285,width:800,fontSize:82,fontWeight:700,lineHeight:1.05,letterSpacing:-3}}>{p.title}</div>
    <div style={{position:'absolute',left:50,top:365,width:980,height:590,opacity:artOpacity,transform:`rotate(${interpolate(frame,[0,end],[-2,2],clamp)}deg)`}}>
      <Img src={staticFile(`${p.blenderFrames}/${String(modelFrame).padStart(4,'0')}.png`)} style={{width:'100%',height:'100%',objectFit:'contain',filter:'drop-shadow(0 30px 25px #0008)'}}/>
    </div>
    <div style={{position:'absolute',left:140,top:825,fontSize:20,letterSpacing:3,color:pal.graph,opacity:artOpacity}}>ILUSTRAÇÃO 3D · BLENDER</div>
    <div style={{position:'absolute',left:74,top:935,width:932,height:526,overflow:'hidden',border:`3px solid ${pal.accent}`,borderRadius:26,backgroundColor:'#111e3b',boxShadow:'0 26px 60px #0008'}}>
      <OffthreadVideo src={staticFile(p.video)} style={{width:'100%',height:'100%',objectFit:'contain'}}/>
    </div>
    <div style={{position:'absolute',left:140,top:1498,fontSize:27,color:pal.text,letterSpacing:1}}>{section.stage}</div>
    {sections.map((s,i)=><Sequence key={s.from} from={Math.round((s.from+.4)*fps)} durationInFrames={Math.min(Math.round(2.4*fps),end-Math.round((s.from+.4)*fps))}>
      <MotionFloatingCard scene={{text:s.stage,x:50,y:30,durationInFrames:Math.min(Math.round(2.4*fps),end-Math.round((s.from+.4)*fps))}}/>
    </Sequence>)}
    <div style={{position:'absolute',left:140,right:140,top:1570,height:3,backgroundColor:pal.sheet}}><div style={{height:'100%',width:`${Math.min(100,frame/end*100)}%`,backgroundColor:pal.accent}}/></div>
  </AbsoluteFill>;
};
