import numpy as np, json
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline, PchipInterpolator
from courbes import proj,rayon,W
from traces import T,SIL
KZ=np.array([1.12,1.34,1.50,1.60,1.75,2.0,2.4,2.8,3.2,3.5]); KK=np.array([1.12,1.7,2.4,3.4])
xc0=np.array([8.72,8.83,8.88,8.89,8.83,8.75,8.68,8.61,8.53,8.45]); k0=np.full(4,.35)
Y0=dict(ext=[(0,3.486),(.5,3.47),(.85,3.45),(1.08,3.43),(1.23,3.32),(1.27,3.05),(1.275,2.7),(1.265,2.4),(1.2,2.16),(1.05,1.92),(.9,1.72),(.6,1.62),(.3,1.59),(0,1.582)],
 int=[(0,3.406),(.5,3.39),(.85,3.365),(1.05,3.35),(1.16,3.25),(1.19,3.0),(1.195,2.7),(1.19,2.42),(1.11,2.2),(.96,1.95),(.82,1.82),(.56,1.75),(.3,1.735),(0,1.729)],
 vit=[(0,3.294),(.5,3.28),(.8,3.26),(1.0,3.24),(1.09,3.18),(1.11,2.95),(1.12,2.75),(1.12,2.5),(1.08,2.34),(1.02,2.23),(.95,2.17),(.6,2.16),(.3,2.155),(0,2.15)])
NM=list(Y0)
def F(xc,k,y,z): return CubicSpline(KZ,xc,bc_type='natural')(z)-PchipInterpolator(KK,k,extrapolate=True)(z)*y*y
def courbe2(P,n=241):
    P=np.asarray(P); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return CubicSpline(s,P,bc_type=((1,np.array([1.,0])),(1,np.array([-1.,0]))))(np.linspace(0,s[-1],n))
def curve3(xc,k,P,n=241): q=courbe2(P,n); return np.c_[F(xc,k,q[:,0],q[:,1]),q]
nk,nq=len(KZ),len(KK); m=14
def split(v): return v[:nk],v[nk:nk+nq],{c:np.insert(v[nk+nq+i*(2*m-2):nk+nq+(i+1)*(2*m-2)],[0,2*m-3],0).reshape(m,2)[:, :] if 0 else pack(v[nk+nq+i*(2*m-2):nk+nq+(i+1)*(2*m-2)]) for i,c in enumerate(NM)}
def pack(w): P=np.zeros((m,2)); P[0]=(0,w[0]); P[-1]=(0,w[-1]); P[1:-1]=w[1:-1].reshape(-1,2); return P
def unpack(P): P=np.array(P,float); return np.r_[P[0,1],P[1:-1].ravel(),P[-1,1]]
def dist(p,Q,uv):
    f=np.vstack([Q[::-1]*[1,-1,1],Q[1:]]); q=proj(p,f); a,b=q[:-1],q[1:]; u=np.array(uv)[:,None]; t=np.clip(((u-a)*(b-a)).sum(2)/((b-a)**2).sum(1),0,1); return np.sqrt((((a+(b-a)*t[...,None])-u)**2).sum(2)+1e-9).min(1)/(W[p][0]/4000)
SI=[]
for s in ('pb','masque','bas'):
    o,d=rayon('P008',SIL[s]); SI+=[(o,x) for x in d]
def silh(xc,k):
    r=[]
    for o,d in SI:     # le rayon doit être tangent à la surface : maximum de F(y,z)-x le long du rayon = 0
        t=np.linspace((-.6-o[1])/d[1],(.5-o[1])/d[1],45); X=o+d*t[:,None]; r.append((F(xc,k,X[:,1],X[:,2])-X[:,0]).max())
    return np.array(r)
def tot(v,det=0):
    xc,k,Q=split(v); C={c:curve3(xc,k,Q[c]) for c in NM}; R={(c,p):dist(p,C[c],uv) for c in NM for p,uv in T[c].items()}
    if det: return C,R,silh(xc,k)
    reg=[(k-.35)/.06,np.diff(xc,2)*4]
    for c in NM: P=Q[c]; L=np.linalg.norm(np.diff(P,axis=0),axis=1); L0=np.linalg.norm(np.diff(np.array(Y0[c]),axis=0),axis=1); reg+=[(L-L0)*8]
    return np.concatenate([*(r/2 for r in R.values()),silh(xc,k)/.008,*reg])
if __name__=='__main__':
    v0=np.r_[xc0,k0,*[unpack(Y0[c]) for c in NM]]; s=least_squares(tot,v0,loss='soft_l1',max_nfev=60); xc,k,Q=split(s.x); C,R,S=tot(s.x,1)
    print('xc',dict(zip(KZ,xc.round(3)))); print('k',k.round(3)); print('silhouette (m)',S.round(3))
    for c,r in R.items(): print(c,'rms',np.sqrt((r**2).mean()).round(1),'max',r.max().round(1))
    for c in NM: print(c,np.c_[F(xc,k,Q[c][:,0],Q[c][:,1]),Q[c]].round(3).tolist())
    json.dump(dict(KZ=KZ.tolist(),xc=xc.tolist(),KK=KK.tolist(),k=k.tolist(),**{c:np.asarray(Q[c]).tolist() for c in NM}),open('face.json','w'),indent=1)
    from PIL import Image,ImageDraw,ImageOps
    for p,b,L in (('P009',(2600,1350,4500,2750),1500),('P010',(2050,1230,3950,2700),1500),('P006',(1700,400,2700,1180),1500),('P008',(3450,1120,3950,1800),1000),('P005',(880,1170,1340,1600),1200)):
        i=ImageOps.exif_transpose(Image.open(f'ph/{p}.jpg')).convert('RGB').crop(b); e=L/i.width; i=i.resize((L,round(i.height*e))); d=ImageDraw.Draw(i)
        for c,co in zip(NM,('cyan','lime','magenta')):
            for sg in (1,-1): q=(proj(p,C[c]*[1,sg,1])-b[:2])*e; d.line([tuple(x) for x in q],fill=co,width=2)
        i.save(f'vues/sup_{p}.jpg')
