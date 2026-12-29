"""Prélèvement de couleurs (médianes sRGB) sur orthophotos ; valeurs brutes et normalisées sur la bande blanche."""
import cv2,numpy as np,json
def med(im,x,y,r=6): p=im[y-r:y+r,x-r:x+r].reshape(-1,3); return np.median(p,0)[::-1]
def lin(c): c=np.array(c)/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(l): l=np.clip(l,0,1); return np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)*255
out={}
v=cv2.imread('meas/mrv_ortho_raw.png'); f=lambda X,Z:(int((X+23.5)*100),int((4.6-Z)*100))
m=cv2.imread('meas/mr6v_ortho_raw.png'); g=lambda X,Z:(int((X+20.5)*110),int((3.2-(Z-1.10))*110))
S={'MRV':(v,f,dict(bleu=[(-3.3,2.5),(-1.2,2.5),(3.3,2.5),(8.15,2.6),(11.6,2.6),(13.7,2.6),(18.3,2.6)],blanc=[(-3.3,1.6),(-2,1.6),(2.9,1.6),(8.2,1.6),(12.5,1.6),(17,1.6)],gris=[(-3.3,1.2),(-2,1.2),(2.9,1.2),(12.5,1.2),(17,1.2)],toit=[(-3,3.5),(-1.5,3.5),(3,3.5),(9,3.5),(12.5,3.5)])),
'MR6V':(m,g,dict(bleu=[(-1.15,2.5),(-3.0,2.5),(-4.8,2.5),(-7.2,2.6),(1.2,3.1),(-13.2,2.5)],blanc=[(1.2,1.65),(-4.85,1.7),(-7.1,1.65),(-13.2,1.55),(-14.2,1.5)],gris=[(1.2,1.2),(-1.2,1.2),(-7.1,1.2),(-13.2,1.2),(-14.2,1.2)],toit=[(-1.3,3.4),(-3,3.4),(-7.4,3.4),(1.2,3.4)]))}
for t,(im,h,d) in S.items():
    r={k:np.median([med(im,*h(*p)) for p in pts],0) for k,pts in d.items()}; w=lin(r['blanc'])
    for k,c in r.items():
        n=srgb(lin(c)/w*0.60); sd=np.std([med(im,*h(*p)) for p in d[k]],0)
        out[f'{t}_{k}']=dict(brut=[int(x) for x in c],normalise=[int(round(x)) for x in n],hex='#%02X%02X%02X'%tuple(int(round(x)) for x in n),dispersion=[round(float(x),1) for x in sd])
def big(p,pts):
    im=cv2.imdecode(np.fromfile(p,np.uint8),1); return im
json.dump(out,open('meas/couleurs.json','w'),indent=1); print(json.dumps(out))
