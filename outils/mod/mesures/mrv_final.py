exec(open('meas/mrv_side.py',encoding='utf8').read().split("for p in (4.90")[0])
print('=====')
W2=1.25; f=24/43.2666*np.hypot(8064,6048); xc=4032
from scipy.optimize import brentq
def total(p,a=None):
    ppm=(1000/ a_ )/p
    return ppm
a_=s.x[0]; pxp=1000/a_*(1+0)  # px par p au centre
Dp=f/pxp; print('f',round(f),'px ; D =',round(Dp,3),'p')
Xc=g(xc)
def nose(p):
    """demi-longueur (m) : nez elliptique (a, b=1.25) dont la silhouette apparente = nez_bas_ar"""
    D=Dp*p; seam=m['joint_cabine_ar']*p; app=m['nez_bas_ar']*p
    def sil(a):
        Y=np.linspace(0,W2,2000); X=seam+a*np.sqrt(np.clip(1-((W2-Y)/W2)**2,0,1)); return (X/(1+Y/D)).max()-app
    a=brentq(sil,.3,4); return a,seam+a
for p in (4.5,4.55,4.6,4.65,4.7,4.72):
    a,h=nose(p); print(f'p={p} nez a={a:.2f} longueur nez-nez={2*h:.2f} caisse interm={3.03418*p:.2f} interc={.1915*p:.3f} pas voiture={3.25645*p:.2f} 2vtx={.4025*p:.3f}')
pb=brentq(lambda p:2*nose(p)[1]-47,4,5); print('p pour 47,0 m hors attelages',pb)
p=4.60; D=Dp*p; ppm=pxp/p; print('px/m',ppm,'D',D)
cor=1+.465/D
ax=dict(v2a=3175,v2b=3519,v3a=5370,v3b=5701.5,v3c=6792,v3d=7124)
A={k:g(v)*p*cor for k,v in ax.items()}; print({k:round(v,3) for k,v in A.items()})
print('empattements',A['v2b']-A['v2a'],A['v3b']-A['v3a'],A['v3d']-A['v3c'])
print('centres',(A['v2b']+A['v2a'])/2,(A['v3b']+A['v3a'])/2,(A['v3d']+A['v3c'])/2,'pivots v3',(A['v3d']+A['v3c']-A['v3b']-A['v3a'])/2)
print('portes',{k:round(float(v)*p,3) for k,v in zip(order,Xm(q))}); print({k:round(v*p,3) for k,v in m.items()})
yc=2268; yr=3020; zc=(yr-yc)/ppm*(1+.53/D); print('hauteur caméra/rail',zc)
