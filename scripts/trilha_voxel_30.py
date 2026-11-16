"""Trilha instrumental original e pulsos alinhados à cena voxel de 30 s."""
import json, math, wave, sys
from pathlib import Path
import numpy as np

out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
sr=48000;seconds=30;n=sr*seconds;rng=np.random.default_rng(102326)
music=np.zeros((n,2),dtype=np.float64);pulses=np.zeros_like(music)
def add(target,start,signal,amp=.1,pan=0):
    at=round(start*sr);length=min(len(signal),n-at)
    if at<0 or length<=0:return
    target[at:at+length,0]+=signal[:length]*amp*math.sqrt((1-pan)/2)
    target[at:at+length,1]+=signal[:length]*amp*math.sqrt((1+pan)/2)
def hz(m):return 440*2**((m-69)/12)
def note(m,dur,tone='bell'):
    t=np.arange(round(dur*sr))/sr;f=hz(m)
    if tone=='pad':
        s=(np.sin(2*np.pi*f*t)+.30*np.sin(2*np.pi*f*1.002*t)+.15*np.sin(4*np.pi*f*t))/1.45
        env=np.minimum(t/.22,1)*np.minimum((dur-t)/.8,1)
    elif tone=='bass':
        s=np.sin(2*np.pi*f*t)+.20*np.sin(4*np.pi*f*t)
        env=np.minimum(t/.008,1)*np.exp(-t*3)*np.minimum((dur-t)/.08,1)
    else:
        s=np.sin(2*np.pi*f*t)+.25*np.sin(2*np.pi*f*2*t)*np.exp(-t*7)+.08*np.sin(2*np.pi*f*3*t)
        env=np.minimum(t/.005,1)*np.exp(-t*5)*np.minimum((dur-t)/.1,1)
    return s*env
chords=[(50,57,60,65),(46,53,57,62),(53,60,64,69),(48,55,58,64)]
for block in range(8):
    start=block*4
    if start>=30:break
    chord=chords[block%4]
    for j,m in enumerate(chord):add(music,start,note(m+12,4.5,'pad'),.058,(-.6+j*.4))
for beat in range(60):
    start=beat*.5;root=chords[(beat//8)%4][0]-12
    t=np.arange(round(.23*sr))/sr
    kick=np.sin(2*np.pi*(48*t+40*.025*(1-np.exp(-t/.025))))*np.exp(-t*23)
    add(music,start,kick,.27)
    add(music,start+.01,note(root,.42,'bass'),.14)
    if beat%2:
        t=np.arange(round(.12*sr))/sr
        noise=rng.normal(0,1,len(t));noise=np.concatenate(([0],np.diff(noise)))
        add(music,start,noise*np.exp(-t*45),.036)
    for off in (0,.25):
        t=np.arange(round(.045*sr))/sr;noise=rng.normal(0,1,len(t))
        high=np.concatenate(([0],np.diff(noise)))
        add(music,start+off,high*np.exp(-t*95),.012,(-.3 if off else .3))
melody=[0,2,1,3,2,1,0,2,3,2,1,0,1,2,3,1]
for k in range(112):
    start=1+k*.25
    if start>=28.5:break
    if k%8 in (3,7):continue
    chord=chords[int(start//4)%4]
    m=chord[melody[k%16]]+24
    s=note(m,.9)
    add(music,start,s,.052,.45*math.sin(k*.7))
    add(music,start+.375,s,.015,-.45*math.sin(k*.7))

# Chaque batida audível acompanha o coração selecionado; não é gravação biológica.
rates=[2,30,130,250,600];events=[]
for i,bpm in enumerate(rates):
    lo=i*5.4;hi=(i+1)*5.4 if i<4 else 27
    period=60/bpm;j=0
    while .4+j*period<hi:
        at=.4+j*period;j+=1
        if at<lo:continue
        t=np.arange(round(min(.15,period*.75)*sr))/sr
        tone=np.sin(2*np.pi*(100+i*20)*t)*np.exp(-t*42)
        add(pulses,at,tone,.15 if i<3 else .10)
        events.append({'time':round(at,6),'animal':i,'bpm':bpm})
    # Swell leve de transição, sem sobrescrever os pulsos de referência.
    if i:
        t=np.arange(round(.38*sr))/sr
        sw=rng.normal(0,1,len(t));sw=np.convolve(sw,np.ones(24)/24,mode='same')
        add(music,lo-.25,sw*np.sin(np.pi*t/.38)**2,.035)
# Cadência final: D menor.
for m in (50,57,62,65):add(music,28,note(m+12,2,'pad'),.08)
fade=np.minimum(np.arange(n)/(sr*.25),1)*np.minimum((n-np.arange(n))/(sr*.65),1)
music*=fade[:,None];pulses*=fade[:,None]
mix=music+pulses
factor=.85/max(.85,float(np.max(np.abs(mix))))
def save(name,data):
    with wave.open(str(out/name),'wb') as w:
        w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes((np.clip(data*factor,-1,1)*32767).astype('<i2').tobytes())
save('musica-original.wav',music);save('pulsos-sincronizados.wav',pulses);save('trilha-mix.wav',mix)
(out/'audio.json').write_text(json.dumps({'duration':30,'sampleRate':sr,'tempo':120,'voice':False,'copyright':'Composição instrumental original criada para este projeto; sem samples externos.','pulseEvents':events},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'duration':30,'pulseEvents':len(events),'peak':float(np.max(np.abs(mix*factor)))},ensure_ascii=False))
