"""把拍好的剧照裁好、压好：build/n_u1_a.png … → web/assets/ui/c1..3 的 avif 和 webp"""
import os,numpy as np; from PIL import Image
os.makedirs('web/assets/ui',exist_ok=True)
for n,box,size in ((1,(0,0,1,1),(1280,800)),(2,(0,0,1,1),(1280,800)),(3,(.30,.06,.98,.876),(800,600))):
    a=Image.open(f'build/n_u{n}_a.png').convert('RGB'); W,H=a.size; a=a.crop((round(box[0]*W),round(box[1]*H),round(box[2]*W),round(box[3]*H))).resize(size,Image.LANCZOS)
    if n==3: q=np.asarray(a).astype('f4'); y=np.linspace(0,1,q.shape[0])[:,None,None]; q*=1-.55*np.clip((y-.45)/.55,0,1); a=Image.fromarray(q.clip(0,255).astype('u1'))   # 前景的雪压暗
    a.save(f'web/assets/ui/c{n}.webp',quality=74,method=6); a.save(f'web/assets/ui/c{n}.avif',quality=56,speed=2)
    print(n,a.size,*(f"{k} {os.path.getsize(f'web/assets/ui/c{n}.{k}')//1024}KB" for k in('avif','webp')))
