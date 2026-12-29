"""duo.py dossier photo x0 y0 x1 y1 (fractions) : photo | rendu | superposition, recadrés en pleine définition."""
import sys; from PIL import Image; import numpy as np
from comp import redresse
d,p=sys.argv[1:3]; b=[float(v) for v in sys.argv[3:7]]; r=Image.open(f'{d}/{p}.png').convert('RGBA'); W,H=r.size; k=(int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H)); ph=Image.fromarray(redresse(p,W)).crop(k); rc=r.crop(k); bg=Image.new('RGBA',rc.size,(60,60,60,255)); bg.alpha_composite(rc); mix=Image.blend(ph,bg.convert('RGB'),.5); s=min(3,1250/ph.width); L=[i.resize((round(i.width*s),round(i.height*s)),Image.LANCZOS) for i in (ph,bg.convert('RGB'),mix)]
o=Image.new('RGB',(L[0].width*2+6,L[0].height*2+6) if L[0].width>L[0].height*1.1 else (L[0].width*3+12,L[0].height)); 
if o.height>L[0].height: o.paste(L[0],(0,0)); o.paste(L[1],(L[0].width+6,0)); o.paste(L[2],(0,L[0].height+6))
else: [o.paste(i,(j*(i.width+6),0)) for j,i in enumerate(L)]
o.save(f'{d}/duo.jpg',quality=88); print(o.size)
