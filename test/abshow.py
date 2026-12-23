# 把 test/ab.mjs 拍的新旧图拼起来：左旧、中新、右差异×4。python test/abshow.py 名字 [宽]
import sys, numpy as np, glob
from PIL import Image
n=sys.argv[1]; w=int(sys.argv[2]) if len(sys.argv)>2 else 640; R=[]
for a in sorted(glob.glob(f'build/ab/{n}_*_a.png')):
    A=Image.open(a).convert('RGB'); B=Image.open(a.replace('_a.png','_b.png')).convert('RGB'); x,y=np.asarray(A).astype(int),np.asarray(B).astype(int); d=np.abs(x-y); print(a.split('/')[-1],'平均差',round(float(d.mean()),2),'大于24的像素',round(float((d.max(2)>24).mean()*100),2),'%')
    D=Image.fromarray(np.clip(d*4,0,255).astype('u1')); h=int(A.size[1]*w/A.size[0]); s=Image.new('RGB',(w*3+8,h)); [s.paste(q.resize((w,h),Image.LANCZOS),(i*(w+4),0)) for i,q in enumerate((A,B,D))]; R.append(s)
H=sum(r.size[1]+4 for r in R); S=Image.new('RGB',(R[0].size[0],H)); y=0
for r in R: S.paste(r,(0,y)); y+=r.size[1]+4
S.save(f'build/ab/{n}.jpg',quality=88)
