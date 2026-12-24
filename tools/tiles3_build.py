"""山道用的贴图：岩石（可平铺）、经幡、冰 → build/t/。python tools/tiles3_build.py"""
import sys; sys.path.insert(0,'tools'); import numpy as np
src=open('tools/tiles_build.py').read(); exec(compile(src[:src.index('N=2048')],'tiles','exec'))
N=1024; S=3.; y,x=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N,indexing='ij')
# 岩石 3 米：斜着的层理、竖向裂缝、崩落的棱面
def facets(m,seed,tilt,fall,ay=1.):
    """一堆斜面取最高的：崩出来的石头就是这种棱面。返回 高度(格宽为 1), 最高那面的编号, 和第二高差多少"""
    r=np.random.default_rng(seed); g=np.stack(np.meshgrid(np.arange(m),np.arange(m),indexing='ij'),-1).reshape(-1,2); p=((g+.5+(r.random((m*m,2))-.5)*.95)/m)%1; t=cKDTree(p,boxsize=1); q=np.stack([((y+W1/m*3)%1).ravel(),((x+W2/m*3)%1).ravel()],1); _,i=t.query(q,k=7,workers=4); T=r.normal(0,tilt,(m*m,2)); T[:,0]*=ay; H=r.random(m*m)*.5; best=np.full(N*N,-9.); sec=best.copy(); who=np.zeros(N*N,int)
    for k in range(7): j=i[:,k]; d=(q-p[j]+.5)%1-.5; d*=m; v=H[j]+(d*T[j]).sum(1)-fall*(d**2).sum(1); up=v>best; sec=np.where(up,best,np.maximum(sec,v)); who=np.where(up,j,who); best=np.where(up,v,best)
    return best.reshape(N,N),who.reshape(N,N),(best-sec).reshape(N,N)
W1=noise(N,1,9,1.2,101)*.07; W2=noise(N,1,9,1.2,102)*.07; a1,w1,s1=facets(4,11,.62,.55,1.5); a2,w2,s2=facets(9,12,.60,.55,1.4); a3,w3,s3=facets(22,13,.65,.6); a4,w4,s4=facets(54,14,.6,.6); rng=np.random.default_rng(3)
lay=(y+W1*.12)*11; bi=np.floor(lay).astype(int)%11; bf=lay-np.floor(lay); led=rng.random(11)[bi]*ss(0,.10,bf)*ss(1,.80,bf); lm=ss(-.4,.9,noise(N,1,8,1.2,115))
h=a1*.30+a2*.115+a3*.040*ss(-.8,.8,noise(N,2,20,1.1,116))+a4*.011+led*.030*lm+noise(N,20,400,.8,108)*.0026; ck=ss(.030,.0,s1)*ss(.2,1.0,noise(N,2,20,1.1,117))+ss(.035,.0,s2)*.6*ss(.1,1.1,noise(N,3,30,1.1,118)); ck=np.clip(ck,0,1); h=h-ck*.030; h-=h.mean()
c=mix(np.broadcast_to(hexc('#4d4f54'),(N,N,3)),hexc('#74736e'),ss(-1.6,1.6,noise(N,2,40,1.05,109)+(rng.random(81)[w2]-.5)*1.5+(rng.random(484)[w3]-.5)*.9)); c=mix(c,hexc('#8d8270'),ss(.5,1.9,noise(N,2,18,1.2,110)+(led-.3)*1.2)*.40); c=mix(c,hexc('#303338'),ss(.3,1.8,noise(N,10,260,.8,111))*.45); c=mix(c,hexc('#4a543f'),ss(1.0,2.2,noise(N,3,60,1.1,112))*.45); cv=cav(h,17,h.std()*.45); c=c*(1+.28*cv)[...,None]; c=mix(c,hexc('#17181b'),ck*.75); c=c*(1+.07*noise(N,80,500,.4,113)[...,None]); save('rock',c,h*.55,.86+.05*noise(N,4,60,1,114),S,ao=np.clip(1+cav(h,41,h.std()*.9)*.6,.30,1))
# 冰 4 米：青白，裂纹往里透，盖着一层吹薄的雪
S=4.; f1,f2,ci,rv=cells(N,4,120,.95); g1,g2,cj,rw=cells(N,11,121,.95); k1=ss(.035,.0,f2-f1+noise(N,6,160,1.,122)*.010); k2=ss(.03,.0,g2-g1+noise(N,8,200,1.,123)*.014)*.55; d=noise(N,1,16,1.25,124); c=mix(np.broadcast_to(hexc('#1c3f52'),(N,N,3)),hexc('#4f8396'),ss(-1.3,1.3,d+(rv[ci]-.5)*1.1)); c=mix(c,hexc('#b9d6e2'),np.clip(k1*.8+k2*.5,0,1)); bub=ss(1.9,2.6,noise(N,40,300,.5,125)); c=mix(c,hexc('#a9c9d6'),bub*.5); sn=ss(.35,1.25,noise(N,2,40,1.15,126)); c=mix(c,hexc('#d6e2ee'),sn*.85); h=noise(N,1,20,1.3,127)*.0022-k1*.004-k2*.0016+sn*.006; save('ice',c,h,.10+.70*sn+.08*k1,S)
print('岩石、冰')

# 树皮 1.6 米高、两圈宽：竖着裂开的鳞片
N=512; y,x=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N,indexing='ij'); rng=np.random.default_rng(6)
def plates(mx,my,seed):
    r=np.random.default_rng(seed); g=np.stack(np.meshgrid(np.arange(my),np.arange(mx),indexing='ij'),-1).reshape(-1,2); p=np.stack([(g[:,0]+.5+(r.random(len(g))-.5)*.9)/my,(g[:,1]+.5+(r.random(len(g))-.5)*.9)/mx],1)%1; k=np.array([my/mx,1.]); P=np.vstack([p+np.array([a,b]) for a in (-1,0,1) for b in (-1,0,1)])*np.array([my*.42,mx]); t=cKDTree(P); w1=noise(N,2,40,1.1,seed+1)*.10; w2=noise(N,2,40,1.1,seed+2)*.16; d,i=t.query(np.stack([(y*my*.42+w1).ravel(),(x*mx+w2).ravel()],1),k=2); return d[:,0].reshape(N,N),d[:,1].reshape(N,N),(i[:,0]%len(p)).reshape(N,N),r.random(len(p))
f1,f2,ci,rv=plates(9,7,31); g1,g2,cj,rw=plates(22,20,37); e=ss(.02,.34,f2-f1); e2=ss(.0,.25,g2-g1); h=e*(.020+.012*rv[ci])+e2*.004+noise(N,6,200,.9,38)*.0016; c=mix(np.broadcast_to(hexc('#2a211c'),(N,N,3)),hexc('#6e5a4a'),e*(.45+.55*rv[ci])); c=mix(c,hexc('#8b7a69'),e*e2*ss(.4,1.5,noise(N,3,90,1,39))*.6); c=mix(c,hexc('#5b5a50'),ss(1.2,2.4,noise(N,2,30,1.1,40))*.22); c=c*(.80+.30*e2)[...,None]; save('bark',c,h,.92+0*h,1.6)
print('树皮')
