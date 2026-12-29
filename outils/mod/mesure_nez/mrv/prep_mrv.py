"""Rassemble les mesures dans entrees/nez_MRV.json, puis projette les limites de couleur sur la peau."""
import numpy as np, json, sys, os
from surf_mrv import F as FF, c2, poly, KZ, rayon, proj
from traces import MAIN
S=sys.argv[1]; OUT=os.path.join(S,'entrees','nez_MRV.json'); f=json.load(open('face.json')); xc,k=np.array(f['xc']),np.array(f['k'])
# hauteurs du calage ramenées aux niveaux du dossier (porte 3,23 ; bas de caisse 0,94)
ZB,ZD=[.80,.915,1.088,1.338,1.927,3.269,3.9],[.825,.94,1.10,1.34,1.92,3.23,3.845]; zc=lambda z:np.interp(z,ZB,ZD); zi=lambda z:np.interp(z,ZD,ZB)
z=np.arange(1.0,3.70,.02); b=np.clip(zi(z),1.12,3.5); X=FF(xc,k,0*b,b)+(zi(z)-b)*-.6*(zi(z)>3.5); from scipy.interpolate import PchipInterpolator as PC; KK=np.array([1.2,1.7,2.3,3.4]); c=np.clip(zi(z),1.2,3.4)
def lis(P,n=301,w=9): q=c2(P,601); g=np.ones(w)/w; p=np.vstack([q[w:0:-1]*[-1,1],q,q[-2:-w-2:-1]*[-1,1]]); s=np.stack([np.convolve(p[:,i],g,'same') for i in (0,1)],1)[w:-w]; s[0,0]=s[-1,0]=0; return s[::2]
C={n:(poly(f[n],301) if n=='vit' else lis(f[n])) for n in ('ext','led_e','led_i','vit')}
for q in C.values(): q[:,1]=zc(q[:,1])
d=dict(note="Mesuré par ajustement de faisceau sur P015, P016, P018 ; écart médian 0,4 à 1,1 px (base 3000 px), silhouette ± 18 mm.",z=z.round(3).tolist(),xc=X.round(4).tolist(),k=PC(KK,k[:4])(c).round(4).tolist(),q=PC(KK,k[4:])(c).round(4).tolist(),
 flanc=[(1.203,.94),(1.206,1.10),(1.223,1.34),(1.234,1.52),(1.244,1.73),(1.250,1.92),(1.251,2.10),(1.245,2.35),(1.231,2.62),(1.214,2.95),(1.200,3.18),(1.194,3.26),(1.186,3.38)],
 toit_nez=[(1.186,3.38),(1.158,3.44),(1.115,3.51),(1.07,3.58),(1.01,3.67),(.94,3.735),(.84,3.782),(.66,3.815),(.39,3.835),(0,3.842)],
 aile=[(7.035,1.226,1.322),(7.10,1.226,1.320),(7.185,1.225,1.312),(7.373,1.224,1.270),(7.564,1.222,1.212),(7.74,1.214,1.165),(7.83,1.198,1.146)],
 levre=[(7.83,1.198,1.146),(7.885,1.165,1.139),(7.93,1.115,1.137),(7.985,1.0,1.139),(8.03,.80,1.143),(8.06,.55,1.145),(8.075,.30,1.146),(8.08,0,1.146)],
 bleu_bas=[(0,1.33),(20,1.33),(26,1.333),(30,1.357),(34,1.412),(38,1.47),(42,1.535),(47.6,1.65),(53,1.755),(58.8,1.85),(62.5,1.90),(66,1.918),(72,1.92)],bleu_haut=[(0,3.605),(40,3.592),(47,3.58),(50.7,3.545),(52.5,3.50),(55.5,3.44),(58,3.39),(60.5,3.36),(64,3.345),(72,3.34)],
 aile_bas=[(7.035,1.226,.915),(7.224,1.226,.915),(7.374,1.225,.925),(7.494,1.224,.950),(7.748,1.215,1.035),(7.83,1.196,1.066),(7.90,1.13,1.094)],**{n:q.round(4).tolist() for n,q in C.items()})
json.dump(d,open(OUT,'w',encoding='utf8'),ensure_ascii=False,indent=0); sys.path.insert(0,S); import nez_mrv as N
R=N.peau(20); T=N.tris(R); T=np.vstack([T,T*[1,-1,1]]); T[...,2]=zi(T[...,2])
def lance(p,uv):
    o,ds=rayon(p,uv); A,e1,e2=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0]; r=[]
    for q in ds: h=np.cross(q,e2); a=(e1*h).sum(1); a=np.where(abs(a)<1e-12,1e-12,a); s=o-A; u=(s*h).sum(1)/a; g=np.cross(s,e1); v=(g@q)/a; t=(e2*g).sum(1)/a; m=(u>-1e-6)&(v>-1e-6)&(u+v<1+1e-6)&(t>0); r.append(o+q*t[m].min() if m.any() else [np.nan]*3)
    return np.array(r)
for n in ('bleu_bas','bleu_haut'):
    L=[]
    for p,uv in MAIN[n].items(): L+=[(float(N.angle(x[0],x[1])),float(zc(x[2])),p) for x in lance(p,uv) if np.isfinite(x[0])]
    L.sort(); print(n,[(round(a,1),round(z,3),p[-2:]) for a,z,p in L]); d['_'+n]=L
json.dump(d,open('prep.json','w'))
