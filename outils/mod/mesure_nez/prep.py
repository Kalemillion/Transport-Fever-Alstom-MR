import numpy as np, json, sys
from surf import F as FF, courbe2, NM
from courbes import rayon, proj, W
from traces import T
OUT='../entrees/nez_MR.json'
f=json.load(open('face.json')); xc,k=np.array(f['xc']),np.array(f['k']); z=np.arange(1.0,3.901,.02)
from scipy.interpolate import CubicSpline,PchipInterpolator
zc=np.clip(z,1.12,3.5); X=FF(xc,k,0*z,zc); X+=(z-zc)*np.where(z>3.5,-.17,.40); K=PchipInterpolator(f['KK'],k)(np.clip(z,1.12,3.4))
def lisse(Q): 
    q=courbe2(Q,601); w=np.ones(15)/15; p=np.vstack([q[14:0:-1]*[-1,1],q,q[-2:-16:-1]*[-1,1]]); s=np.stack([np.convolve(p[:,i],w,'same') for i in (0,1)],1)[14:-14]; s[0,0]=s[-1,0]=0; return s[::2]
d=dict(note="Mesuré par ajustement de faisceau sur P005, P006, P008, P009, P010 ; écart moyen 1,2 à 6,5 px (base 4000 px).",z=z.round(3).tolist(),xc=X.round(4).tolist(),k=K.round(4).tolist(),
 flanc=[(1.349,.94),(1.358,1.098),(1.372,1.39),(1.387,1.65),(1.399,1.85),(1.402,1.95),(1.397,2.05),(1.382,2.35),(1.368,2.62),(1.350,2.95),(1.336,3.2),(1.330,3.3),(1.323,3.41)],
 toit_nez=[(1.323,3.41),(1.29,3.46),(1.24,3.51),(1.18,3.56),(1.10,3.615),(1.0,3.672),(.83,3.738),(.565,3.795),(.3,3.832),(0,3.845)],**{c:lisse(f[c]).round(4).tolist() for c in NM})
json.dump(d,open(OUT,'w',encoding='utf8'),ensure_ascii=False,indent=0)
sys.path.insert(0,OUT.rsplit('/',2)[0]); import nez_mr as N
R,B=N.peau(24,14); TR=np.vstack([N.tris(R),N.tris(B)]); TR=np.vstack([TR,TR*[1,-1,1]])
def lance(p,uv,TR=TR):
    o,ds=rayon(p,uv); r=[]
    A,e1,e2=TR[:,0],TR[:,1]-TR[:,0],TR[:,2]-TR[:,0]
    for q in ds:
        h=np.cross(q,e2); a=(e1*h).sum(1); a=np.where(abs(a)<1e-12,1e-12,a); s=o-A; u=(s*h).sum(1)/a; g=np.cross(s,e1); v=(g@q)/a; t=(e2*g).sum(1)/a; m=(u>-1e-6)&(v>-1e-6)&(u+v<1+1e-6)&(t>0); r.append(o+q*t[m].min() if m.any() else [np.nan]*3)
    return np.array(r)
tab={}
for c in ('ble','acv'):
    L=[]
    for p,uv in T[c].items():
        for x in lance(p,uv):
            if np.isfinite(x[0]): L.append((np.degrees(np.arctan2(abs(x[1]),x[0]-7.4)),x[2],p,x.round(3).tolist()))
    L.sort(key=lambda q:q[0]); tab[c]=L; print(c); [print('  ',round(l[0],1),round(l[1],3),l[2],l[3]) for l in L]
