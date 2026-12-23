# 把 build/raw/*.bin 装成页面能用的文件：几何 → web/assets/*.json（按字节平面重排、deflate、base64），声音 → web/snd/*.mp3
# python tools/ship.py
import json,zlib,base64,os,glob,numpy as np
R='build/raw/'; A='web/assets/'
for n in ['env','statue','props','head','demon','people']:
    b=open(R+n+'.bin','rb').read(); j=json.load(open(R+n+'.json')); best=None
    for s in (1,4,8):
        m=len(b)//s*s; q=(np.frombuffer(b[:m],'u1').reshape(-1,s).T.tobytes()+b[m:]) if s>1 else b; z=zlib.compress(q,9)
        if best is None or len(z)<len(best[1]): best=(s,z)
    s,z=best; j['_bin']={'note':'几何数据：按字节平面重排后 deflate 再 base64，由 gfx.js 的 unpack 还原','n':len(b),'s':s,'d':base64.b64encode(z).decode()}; open(A+n+'.json','w').write(json.dumps(j,separators=(',',':'),ensure_ascii=False)); print(n,len(b),'->',os.path.getsize(A+n+'.json'))
    if os.path.exists(A+n+'.bin'): os.remove(A+n+'.bin')
b=open(R+'snd.bin','rb').read(); j=json.load(open(R+'snd.json')); os.makedirs('web/snd',exist_ok=True); [os.remove(f) for f in glob.glob('web/snd/*.mp3')]; t=0
for k,v in j.items():
    if k[0]=='_': continue
    open(f'web/snd/{k}.mp3','wb').write(b[v[0]:v[0]+v[1]]); t+=v[1]
json.dump({'loop':j['_loop'],'names':[k for k in j if k[0]!='_']},open('web/snd/list.json','w'),separators=(',',':')); print('声音',len(j)-1,'个',t)
for f in ('snd.bin','snd.json'):
    if os.path.exists(A+f): os.remove(A+f)
print('合计 %.1f MB'%(sum(os.path.getsize(os.path.join(d,f)) for d,_,fs in os.walk('web') for f in fs)/1e6), sum(len(fs) for _,_,fs in os.walk('web')),'个文件')
