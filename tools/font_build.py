# 界面字体：只留游戏里用到的字。python tools/font_build.py
import re,glob,io,os
from fontTools.ttLib import TTFont
from fontTools.subset import Subsetter,Options
from fontTools.merge import Merger
src=''.join(open(f,encoding='utf8').read() for f in glob.glob('web/*.js')+['web/index.html'])
src=re.sub(r'(?m)^\s*//.*$','',src); src=re.sub(r'/\*.*?\*/','',src,flags=re.S); src=re.sub(r'(?<=[;{}\s])//[^\n]*','',src)
ch={c for c in src if ord(c)>0x2000}|set('0123456789%/ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz·，。、：；？！“”‘’《》（）—…%+-. ')
D='npm/f/nss/package/files/'; css=open('npm/f/nss/package/600.css',encoding='utf8').read(); parts=[]; left=set(ch)
for m in re.finditer(r'@font-face\s*\{(.*?)\}',css,re.S):
    b=m[1]; f=re.search(r'files/([\w-]+\.woff2)',b); u=re.search(r'unicode-range:([^;]+);?',b)
    if not f: continue
    if u:
        have=set()
        for r in u[1].split(','):
            r=r.strip()[2:]; a,_,z=r.partition('-'); a=int(a,16); z=int(z,16) if z else a; have|={c for c in left if a<=ord(c)<=z}
    else: have=set(left)
    if not have: continue
    ft=TTFont(D+f[1]); cm=set(ft.getBestCmap()); have={c for c in have if ord(c) in cm}
    if not have: continue
    o=Options(); o.layout_features=[]; o.hinting=False; o.name_IDs=[1,2]; o.notdef_outline=True; s=Subsetter(o); s.populate(unicodes=[ord(c) for c in have]); s.subset(ft); ft.flavor=None; p=f'build/ft_{len(parts)}.ttf'; ft.save(p); parts.append(p); left-=have
print('没有的字：',''.join(sorted(left)))
mg=Merger().merge(parts) if len(parts)>1 else TTFont(parts[0]); mg.flavor='woff2'; mg.save('build/ui.woff2'); [os.remove(p) for p in parts]; import base64; d=open('build/ui.woff2','rb').read(); open('web/font.css','w').write('/* 界面字体，只含游戏里用到的字，由 tools/font_build.py 生成 */\n@font-face{font-family:jsz;font-display:swap;src:url(data:font/woff2;base64,'+base64.b64encode(d).decode()+") format('woff2')}\n"); print(len(ch),'字',len(parts),'块',len(d),'字节')
