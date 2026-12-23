import sys,time; sys.path.insert(0,'tools')
from statue_shape import *; from pack import *
C=np.array([[.25,.42,.42],[.35,.10,.08],[.75,.52,.18],[.10,.08,.08],[.85,.82,.7],[.8,.75,.6],[.30,.20,.12],[.22,.14,.08],[.35,.04,.03],[.12,.28,.20],[.45,.30,.12]],'f4')
P=Pack(); t=time.time(); ps=parts()
for k,(s,lo,hi,n) in ps.items():
    st=max(hi-lo)/170; v,f=s.mesh(lo,hi,st); 
    if len(v)==0: print(k,'空'); continue
    v,f=biggest(v,f); d,m=s.field(v-vnorm(v,f)*st*.3); P.add(k,v,vnorm(v,f),np.zeros((len(v),2)),f,col=np.sqrt(C[m]))
P.j['_j']={k:list(map(float,v)) for k,v in J.items()}; P.save('build/sprev'); print(time.time()-t)
