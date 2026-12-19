import arsenal,sys
vid,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
import os
p=f'{arsenal.BASE}/{vid}.pt-orig.vtt'
if not os.path.exists(p): p=f'{arsenal.BASE}/{vid}.pt.vtt'
w=arsenal.vtt2words(p); out=[];last=-99
for t,x in w:
    if a<=t<=b:
        if t-last>5: out.append('\n[%d:%05.2f]'%(t//60,t%60)); last=t
        out.append(x)
print(' '.join(out))
