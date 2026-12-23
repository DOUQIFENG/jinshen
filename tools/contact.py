# python tools/contact.py out.jpg cols w a.png b.png ...   把截图拼成一张
import sys
from PIL import Image
out,cols,w,*fs=sys.argv[1:]; cols=int(cols); w=int(w); ims=[Image.open(f).convert('RGB') for f in fs]; h=max(int(m.height*w/m.width) for m in ims); S=Image.new('RGB',(cols*w,((len(ims)+cols-1)//cols)*h))
for i,m in enumerate(ims): S.paste(m.resize((w,int(m.height*w/m.width)),Image.LANCZOS),((i%cols)*w,(i//cols)*h))
S.save(out,quality=90); print(out,S.size)
