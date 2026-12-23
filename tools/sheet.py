import sys
from PIL import Image
o,h,*fs=sys.argv[1:]; h=int(h); a=[Image.open(f).convert('RGB') for f in fs]; a=[i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in a]; W=Image.new('RGB',(sum(i.width for i in a),h)); x=0
for i in a: W.paste(i,(x,0)); x+=i.width
W.save(o)
