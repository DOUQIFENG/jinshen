# 把 build/raw/snd.bin 拆成页面用的 web/snd/*.mp3，并报一下 web/ 总大小。几何归 tools/mesh.mjs，贴图归 tools/tex.py
# 第二章的声音归 tools/snd2_build.py，这里不碰它的文件和名单
# python tools/ship.py
import json,os,glob
R='build/raw/'; A='web/assets/'
b=open(R+'snd.bin','rb').read(); j=json.load(open(R+'snd.json')); os.makedirs('web/snd',exist_ok=True); P='web/snd/list.json'; old=json.load(open(P)) if os.path.exists(P) else {}; keep=set(old.get('c2',[]))-set(old.get('names',[])); [os.remove(f) for f in glob.glob('web/snd/*.mp3') if os.path.basename(f)[:-4] not in keep]; t=0
for k,v in j.items():
    if k[0]=='_': continue
    open(f'web/snd/{k}.mp3','wb').write(b[v[0]:v[0]+v[1]]); t+=v[1]
json.dump({**old,'loop':j['_loop'],'names':[k for k in j if k[0]!='_']},open(P,'w'),separators=(',',':')); print('声音',len(j)-1,'个',t)
for f in ('snd.bin','snd.json'):
    if os.path.exists(A+f): os.remove(A+f)
print('合计 %.1f MB'%(sum(os.path.getsize(os.path.join(d,f)) for d,_,fs in os.walk('web') for f in fs)/1e6), sum(len(fs) for _,_,fs in os.walk('web')),'个文件')
