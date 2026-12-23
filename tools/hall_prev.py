import sys,pickle; sys.path.insert(0,'tools'); from prev import view; import numpy as np
D=pickle.load(open('build/hall.pkl','rb')); C=dict(block=(.35,.35,.33),wall=(.42,.07,.04),tile=(.10,.11,.12),paint=(.10,.3,.32),gold=(.75,.5,.15),dark=(.02,.02,.02)); ms=[]
for g in D.values():
    for k,(v,n,uv,f,c) in g.items(): ms.append((v,f,c.astype('f4') if k=='lacq' else C[k]))
k=sys.argv[1]; a=dict(a=((3,3.2,17),(0,7.5,-17),58,(900,620)),b=((9,2.0,-9.5),(3,8.2,-17),62,(700,620)),c=((26,22,28),(0,3,-8),46,(700,620)))[k]; view(ms,f'build/h_{k}.png',a[0],a[1],a[2],a[3],spp=10,key=(-.5,.6,.55),env=.35)
