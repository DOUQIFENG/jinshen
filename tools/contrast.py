# 命中声比它前面 0.15 秒响多少（越大越“重”）；python tools/contrast.py mixA …
import sys,json,wave,numpy as np
for n in sys.argv[1:]:
    w=wave.open(f'build/{n}.wav'); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).mean(1)/32768; sr=44100; ev=json.load(open(f'build/{n}.json')); o={}
    for t,k,v in ev:
        if not k.startswith(('thud','boom','hurt')) or t<.3: continue
        i=int(t*sr); a=x[max(0,i-int(.15*sr)):i]; win=int(.03*sr); b=max(np.sqrt((x[i+j:i+j+win]**2).mean()) for j in range(0,int(.09*sr),win//2)) if i+int(.13*sr)<len(x) else 0; ra=np.sqrt((a**2).mean())+1e-4; o.setdefault(k,[]).append(20*np.log10((b+1e-5)/ra))
    print(n,{k:f'{np.median(v):.1f}dB×{len(v)}' for k,v in sorted(o.items())},'峰值 %.2f 整体 %.1f dB'%(np.abs(x).max(),20*np.log10(np.sqrt((x**2).mean()))))
