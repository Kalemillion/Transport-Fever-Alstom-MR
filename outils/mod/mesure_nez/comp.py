"""Photo redressée | rendu | superposition."""
import sys,json,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates,binary_dilation
Image.MAX_IMAGE_PIXELS=None
C=json.load(open('../entrees/cameras_MR.json',encoding='utf8'))['cameras']
def redresse(p,L):
    c=C[p]; W,H=c['taille']; im=Image.open(f'ph/{p}.jpg').convert('RGB'); h=round(L*H/W); s=W/L; f=c['f_milliers_px']*1000
    if s>1.5: im=im.resize((round(W/s),h),Image.LANCZOS); g=1/s
    else: g=1
    X,Y=np.meshgrid((np.arange(L)+.5)*s,(np.arange(h)+.5)*s); x,y=(X-W/2)/f,(Y-H/2)/f; d=1+c['k1']*(x*x+y*y); a=np.asarray(im).astype(float); return np.stack([map_coordinates(a[...,i],[(H/2+f*y*d)*g-.5,(W/2+f*x*d)*g-.5],order=1,mode='nearest') for i in range(3)],-1).astype(np.uint8)
if __name__=='__main__':
    d=sys.argv[1]
    for p in sys.argv[2].split(','):
        r=np.asarray(Image.open(f'{d}/{p}.png').convert('RGBA')).astype(float); L=r.shape[1]; ph=redresse(p,L); a=r[...,3:]/255; ren=(r[...,:3]*a+ph*.35*(1-a)).astype(np.uint8)
        g=r[...,:3].mean(-1)*a[...,0]; e=np.hypot(*np.gradient(g))>14; mix=(ph*.75).astype(np.uint8); mix[e]=(255,40,40); Image.fromarray(np.hstack([ph,ren,mix])).save(f'{d}/{p}_cmp.jpg',quality=88)
        Image.fromarray(ph).save(f'{d}/{p}_ph.jpg',quality=90)
