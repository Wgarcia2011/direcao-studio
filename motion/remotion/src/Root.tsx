import React from 'react';
import {Composition} from 'remotion';
import {Motion, demo} from './Motion';
import {LowerThirdBasic,lowerThirdDemo,validateLowerThird,LT_WIDTH,LT_HEIGHT,LT_FPS} from './LowerThirdBasic';
import {EditorialCompositions} from './editorial';
import {BibliotecaCompositions} from './biblioteca';
import {BlenderComposite,blenderCompositeDemo,validateBlenderComposite} from './BlenderComposite';
import {CardsCadernoBlender,cardsCadernoBlenderDemo,validateCardsCadernoBlender} from './CardsCadernoBlender';
import {InterfaceElementos3D,interfaceElementos3DDemo,validateInterfaceElementos3D} from './InterfaceElementos3D';
import {LegendaCinetica,legendaCineticaDemo,validateLegendaCinetica} from './LegendaCinetica';
import {LegendaPalavraAzul,legendaPalavraAzulDemo,validateLegendaPalavraAzul} from './LegendaPalavraAzul';
import {LegendaElaineYoutube,legendaElaineYoutubeDemo,validateLegendaElaineYoutube,LEY_FPS,LEY_W,LEY_H} from './LegendaElaineYoutube';
import {CardTituloTopo,cardTituloTopoDemo,validateCardTituloTopo} from './CardTituloTopo';
import {StickerPop,stickerPopDemo,validateStickerPop} from './StickerPop';

export const Root: React.FC = () => <>
  <Composition id="DirecaoMotion" component={Motion} width={1080} height={1920}
    fps={30} durationInFrames={120} defaultProps={demo}/>
  <Composition id="LowerThirdBasico" component={LowerThirdBasic}
    width={LT_WIDTH} height={LT_HEIGHT} fps={LT_FPS} durationInFrames={600}
    defaultProps={lowerThirdDemo} calculateMetadata={({props})=>{
      validateLowerThird(props);
      return {durationInFrames:props.durationInFrames};
    }}/>
  <EditorialCompositions/>
  <Composition id="CardsCadernoBlender" component={CardsCadernoBlender} width={1080} height={1920}
    fps={30} durationInFrames={240} defaultProps={cardsCadernoBlenderDemo}
    calculateMetadata={({props})=>{validateCardsCadernoBlender(props);return {durationInFrames:Math.round(props.duration*30)};}}/>
  <Composition id="BlenderComposite" component={BlenderComposite} width={960} height={540}
    fps={24} durationInFrames={96} defaultProps={blenderCompositeDemo}
    calculateMetadata={({props})=>{validateBlenderComposite(props);return {width:props.width,height:props.height,fps:props.fps,durationInFrames:props.durationInFrames};}}/>
  <Composition id="InterfaceElementos3D" component={InterfaceElementos3D} width={1080} height={1920}
    fps={30} durationInFrames={180} defaultProps={interfaceElementos3DDemo}
    calculateMetadata={({props})=>{validateInterfaceElementos3D(props);return {width:props.width,height:props.height,durationInFrames:Math.round(props.duration*30)};}}/>
  <Composition id="LegendaCinetica" component={LegendaCinetica} width={1080} height={1920}
    fps={30} durationInFrames={240} defaultProps={legendaCineticaDemo}
    calculateMetadata={({props})=>{validateLegendaCinetica(props);return {durationInFrames:Math.round(props.duration*30)};}}/>
  <Composition id="LegendaPalavraAzul" component={LegendaPalavraAzul} width={1080} height={1920}
    fps={60} durationInFrames={240} defaultProps={legendaPalavraAzulDemo}
    calculateMetadata={({props})=>{validateLegendaPalavraAzul(props);const fps=props.fps??60;return {fps,durationInFrames:Math.max(1,Math.round(props.duration*fps))};}}/>
  <Composition id="LegendaElaineYoutube" component={LegendaElaineYoutube} width={LEY_W} height={LEY_H}
    fps={LEY_FPS} durationInFrames={105} defaultProps={legendaElaineYoutubeDemo}
    calculateMetadata={({props})=>{validateLegendaElaineYoutube(props);return {durationInFrames:Math.max(1,Math.ceil(props.dur*LEY_FPS))};}}/>
  <Composition id="CardTituloTopo" component={CardTituloTopo} width={1080} height={1920}
    fps={60000/1001} durationInFrames={387} defaultProps={cardTituloTopoDemo}
    calculateMetadata={({props})=>{validateCardTituloTopo(props);const fps=props.fps??60000/1001;return {fps,durationInFrames:Math.max(1,Math.round(props.duration*fps))};}}/>
  <Composition id="StickerPop" component={StickerPop} width={1080} height={1920}
    fps={30} durationInFrames={120} defaultProps={stickerPopDemo}
    calculateMetadata={({props})=>{validateStickerPop(props);return {durationInFrames:Math.max(1,Math.round(props.duration*30))};}}/>
  <BibliotecaCompositions/>
</>;
