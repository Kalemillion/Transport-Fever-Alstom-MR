import numpy as np; from scipy.optimize import least_squares; from scipy.ndimage import map_coordinates; from PIL import Image,ImageDraw
src=open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../mesures/mrv_side.py',encoding='utf8').read().split("marks=dict(")[0]; exec(src)
im=np.asarray(Image.open('ph/I-01.jpg').convert('RGB')).astype('f4'); S=130;p=4.60;ppm=149.8
u=np.arange(600,7700.); Xu=g(u)*p
def bout(n,x0,x1,z0=-.1,z1=4.3):
    X=np.arange(x0,x1,1/S); Z=np.arange(z1,z0,-1/S); U=np.interp(X,Xu,u); V=3030-Z*ppm; mu,mv=np.meshgrid(U,V); o=np.stack([map_coordinates(im[...,c],[mv,mu],order=1) for c in range(3)],2); i=Image.fromarray(np.clip(o*1.25,0,255).astype('u1')); d=ImageDraw.Draw(i)
    for x in np.arange(np.ceil(x0*2)/2,x1,.5): a=(x-x0)*S; d.line([(a,0),(a,i.height)],fill=(255,255,0) if x%1==0 else (110,110,40)); d.text((a+2,1),f'{x:g}',fill=(255,40,40))
    for z in np.arange(0,4.3,.5): b=(z1-z)*S; d.line([(0,b),(i.width,b)],fill=(110,110,40)); d.text((2,b),f'{z:g}',fill=(255,40,40))
    i.save(n)
for k,(a,b) in enumerate([(-23.6,-15.5),(-15.6,-7.4),(-7.6,.2),(-.2,7.7),(7.4,15.6),(15.4,23.6)]): bout(f'o{k}.jpg',a,b)
