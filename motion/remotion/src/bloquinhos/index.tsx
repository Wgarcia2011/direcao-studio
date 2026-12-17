// Entrada própria do template CIDADE DE BLOQUINHOS:
//   npx remotion render src/bloquinhos/index.tsx CidadeBloquinhos out.mp4 --props=props.json
import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {CidadeBloquinhos, cidadeBloquinhosDemo, BLOQ_FPS, CidadeBloquinhosProps} from './CidadeBloquinhos';
import {CorteBloquinhos, CorteBloquinhosProps} from './CorteBloquinhos';
import {CidadeCartoonVertical, CidadeCartoonVerticalProps} from './CidadeCartoonVertical';

const RootBloquinhos: React.FC = () => (
  <Composition id="CidadeBloquinhos" component={CidadeBloquinhos} width={1080} height={1920} fps={BLOQ_FPS}
    durationInFrames={cidadeBloquinhosDemo.duracao} defaultProps={cidadeBloquinhosDemo}
    calculateMetadata={({props}: {props: CidadeBloquinhosProps}) => ({durationInFrames: props.duracao})}/>
);
const corteDemo: CorteBloquinhosProps = {rosto: 'bloquinhos/serasa/rosto.mp4', voz: 'bloquinhos/serasa/voz.wav',
  totalQuadros: 1, duracao: 60, palavras: [], rebobinar: []};
const cartoonDemo: CidadeCartoonVerticalProps = {quadros: 'bloquinhos/noe/q/f_{n}.jpg', totalQuadros: 1, duracao: 60,
  palavras: [], referencias: []};
const Raiz: React.FC = () => (
  <>
    <RootBloquinhos/>
    <Composition id="CorteBloquinhos" component={CorteBloquinhos} width={1080} height={1920} fps={BLOQ_FPS}
      durationInFrames={corteDemo.duracao} defaultProps={corteDemo}
      calculateMetadata={({props}: {props: CorteBloquinhosProps}) => ({durationInFrames: props.duracao})}/>
    <Composition id="CidadeCartoonVertical" component={CidadeCartoonVertical} width={1080} height={1920} fps={BLOQ_FPS}
      durationInFrames={cartoonDemo.duracao} defaultProps={cartoonDemo}
      calculateMetadata={({props}: {props: CidadeCartoonVerticalProps}) => ({durationInFrames: props.duracao})}/>
  </>
);

registerRoot(Raiz);
