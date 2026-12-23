"""给网页里每个文件的地址加上内容指纹，更新以后刷新一下就全是新的，不会新旧混着用。没变的文件地址不变，不用重新下载。
推送前跑一次：python tools/stamp.py。改的是根目录的 index.html 和 gh-pages 用的 build/pages/index.html，web/index.html 不动，本地测试照常。"""
import hashlib, json, os, re
W='web'; V={}
for d,_,fs in os.walk(W):
    for f in fs:
        p=os.path.join(d,f); k=os.path.relpath(p,W)
        if k!='index.html': V[k]=hashlib.sha1(open(p,'rb').read()).hexdigest()[:8]
s=open('web/index.html',encoding='utf8').read(); m=re.search(r'<script type="importmap">(.*?)</script>',s,re.S); im=json.loads(m[1])
for k in sorted(V):
    if k.endswith('.js') and '/' not in k and k!='main.js': im['imports'][f'./{k}']=f'./{k}?v={V[k]}'
A={k:v for k,v in V.items() if k.startswith(('assets/','snd/'))}
s=s.replace(m[0],'<script>VER='+json.dumps(A,separators=(',',':'))+'</script>\n<script type="importmap">'+json.dumps(im,separators=(',',':'))+'</script>')
s=re.sub(r'((?:src|href)="\./)([^"?]+)"',lambda q: f'{q[1]}{q[2]}?v={V[q[2]]}"' if q[2] in V else q[0],s)
os.makedirs('build/pages',exist_ok=True); open('build/pages/index.html','w',encoding='utf8').write(s)
open('index.html','w',encoding='utf8').write(s.replace('<meta charset="utf-8">','<meta charset="utf-8">\n<base href="./web/">',1)); print(len(V),'个文件',len(s),'字节')
