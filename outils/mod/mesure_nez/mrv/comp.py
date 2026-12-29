import sys; from PIL import Image, ImageDraw; import numpy as np, json
D=sys.argv[1]; E=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../../../references/photos/mrv/exterieur/'
for p in ('P015','P016','P018'):
    r=Image.open(f'{D}/{p}.png').convert('RGBA'); f=Image.open(E+p+'.jpg').convert('RGB').resize(r.size,Image.LANCZOS); a=np.asarray(r).astype(float); al=a[...,3:]/255; b=np.asarray(f).astype(float); g=Image.fromarray((a[...,:3]*al+90*(1-al)).astype('u1')); m=Image.fromarray(((a[...,:3]*.5+b*.5)*al+b*(1-al)).astype('u1'))
    o=Image.new('RGB',(r.width*3,r.height)); [o.paste(i,(k*r.width,0)) for k,i in enumerate((f,g,m))]; o.save(f'{D}/c_{p}.jpg',quality=90); print(o.size)
