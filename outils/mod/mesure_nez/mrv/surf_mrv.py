"""Surface de la face avant MRV : x = xc(z) - k(z) y² - q y⁴, et contours fermés (y, z) du masque, du filet et du pare-brise."""
import numpy as np, json
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial.transform import Rotation as Ro
from ba_mrv import proj as pr, W, NZ, h6, b6
from traces import MAIN
C=json.load(open('cams.json')); T=json.load(open('traces.json')); proj=lambda p,X:pr(np.array(C[p]),X,W[p])
def rayon(p,uv):
    c=np.array(C[p]); wh=W[p]; R=Ro.from_rotvec(c[:3]).as_matrix(); q=(np.array(uv,float)-[wh[0]/2,wh[1]/2])/(c[6]*1000); x=q.copy()
    for _ in range(8): x=q/(1+c[7]*(x**2).sum(1))[:,None]
    return -R.T@c[3:6],np.c_[x,np.ones(len(x))]@R
KZ=np.array([1.12,1.35,1.60,1.9,2.2,2.6,3.0,3.3,3.5]); KK=np.array([1.2,1.7,2.3,3.4])*1.; NM=('ext','led_e','led_i','vit')
def F(xc,k,y,z): c=np.clip(z,1.2,3.4); return CubicSpline(KZ,xc,bc_type='natural')(z)-PchipInterpolator(KK,k[:4])(c)*y*y-PchipInterpolator(KK,k[4:])(c)*y**4
B0=dict(ext=[(0,3.50),(.5,3.49),(.85,3.45),(.99,3.38),(1.06,3.2),(1.11,2.95),(1.15,2.7),(1.14,2.5),(1.08,2.2),(1.0,1.9),(.92,1.68),(.8,1.5),(.6,1.42),(.3,1.40),(0,1.40)])
def dec(P,d):
    P=np.array(P,float); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; q=P-d*np.c_[-t[:,1],t[:,0]]; q[0,0]=q[-1,0]=0; return q
B0['led_e']=dec(B0['ext'],.05); B0['led_i']=dec(B0['ext'],.08); B0['vit']=np.array([(0,3.33),(.2,3.328),(.42,3.322),(.64,3.314),(.836,3.304),(.89,3.14),(.94,2.98),(.99,2.83),(1.044,2.67),(.98,2.51),(.92,2.35),(.858,2.193),(.6,2.187),(.3,2.182),(0,2.18)])
def c2(P,n=241):
    P=np.asarray(P); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return CubicSpline(s,P,bc_type=((1,np.array([1.,0])),(1,np.array([-1.,0]))))(np.linspace(0,s[-1],n))
def poly(P,n=241): P=np.asarray(P); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,s[-1],n); return np.c_[np.interp(u,s,P[:,0]),np.interp(u,s,P[:,1])]
def dist(p,Q,uv):
    f=np.vstack([Q[::-1]*[1,-1,1],Q[1:]]); q=proj(p,f); a,b=q[:-1],q[1:]; u=np.array(uv)[:,None]; t=np.clip(((u-a)*(b-a)).sum(2)/((b-a)**2).sum(1),0,1); return np.sqrt((((a+(b-a)*t[...,None])-u)**2).sum(2)+1e-9).min(1)/(max(W[p])/3000)
DAT={}
for p in W:
    for n in ('ext','led_e','led_i'):
        q=np.array(T[p][n]); r=np.hypot(*(q[:,:2]-q[:,:2].mean(0)).T); ok=[]
        c={'P015':(568,1105),'P016':(2090,960),'P018':(985,640)}[p]; r=np.hypot(q[:,0]-c[0],q[:,1]-c[1]); m=np.array([np.median(r[np.abs((q[:,2]-a+np.pi)%(2*np.pi)-np.pi)<.32]) for a in q[:,2]]); g=np.abs(r-m)<.13*m
        if p=='P015': g&=(q[:,0]<860)&~((q[:,0]>250+0)&(q[:,1]>1180)&(q[:,1]<1300)&(q[:,0]<700)&(r<220))
        DAT[p,n]=q[g,:2]
    if p in MAIN['vit']: DAT[p,'vit']=np.array(MAIN['vit'][p])
m=15; nk=len(KZ); nq=2*len(KK); L=2*m-2
pack=lambda w:np.vstack([(0,w[0]),w[1:-1].reshape(-1,2),(0,w[-1])]); unp=lambda P:np.r_[P[0][1],np.array(P)[1:-1].ravel(),P[-1][1]]
split=lambda v:(v[:nk],v[nk:nk+nq],{c:pack(v[nk+nq+i*L:nk+nq+(i+1)*L]) for i,c in enumerate(NM)})
SILH=[h6(*q) for q in [(1590,560),(1605,700),(1618,850),(1643,1000),(1672,1200),(1702,1400)]]+[b6(*q) for q in [(1525,165),(1557,450),(1578,560),(1588,650),(1583,740)]]; oS,dS=rayon('P016',SILH)
def silh(xc,k):
    t=np.linspace(-.2,1.25,60)[None]; t=(t-oS[1])/dS[:,1:2]; X=oS+dS[:,None]*t[...,None]; return (F(xc,k,X[...,1],X[...,2])-X[...,0]).max(1)
PTS=[(.504,1.591,7.962),(.654,1.591,7.928),(.858,2.193,7.724),(1.044,2.67,7.472),(.836,3.304,7.528),(.98,3.337,7.48),(.948,1.875,7.71)]
V2=(lambda P:P[2:]-2*P[1:-1]+P[:-2])(np.array(B0['vit']))
def tot(v,det=0):
    xc,k,Q=split(v); D={c:(poly if c=='vit' else c2)(Q[c]) for c in NM}; X={c:np.c_[F(xc,k,q[:,0],q[:,1]),q] for c,q in D.items()}; R={(c,p):dist(p,X[c],uv) for (p,c),uv in DAT.items()}
    if det: return X,R,silh(xc,k)
    P=np.array(PTS); reg=[silh(xc,k)/.008,(F(xc,k,P[:,0],P[:,1])-P[:,2])/.015,(k[:4]-.2)/.1,(k[4:]-.15)/.1,np.diff(k[:4])/.08,np.diff(k[4:])/.08,np.diff(xc,2)*4]
    for c in NM: P=Q[c]; l=np.linalg.norm(np.diff(P,axis=0),axis=1); l0=np.linalg.norm(np.diff(np.array(B0[c]),axis=0),axis=1); d2=P[2:]-2*P[1:-1]+P[:-2]; reg+=[(l-l0)*(80 if c=='vit' else 8),(d2-(0 if c!='vit' else V2)).ravel()*(20 if c=='vit' else 2)]
    return np.concatenate([*(r/2 for r in R.values()),*reg])
if __name__=='__main__':
    v0=np.r_[[8.12,8.05,8.03,7.95,7.88,7.80,7.72,7.66,7.62],[.2]*4,[.15]*4,*[unp(B0[c]) for c in NM]]; s=least_squares(tot,v0,loss='soft_l1',max_nfev=80); xc,k,Q=split(s.x); X,R,S_=tot(s.x,1); print('silhouette mm',(S_*1000).round())
    print('xc',dict(zip(KZ,xc.round(3)))); print('k',k.round(3))
    for c,r in R.items(): print(c,'méd',np.median(r).round(1),'rms90',np.sqrt((np.sort(r)[:int(.9*len(r))]**2).mean()).round(1),len(r))
    for c in NM: print(c,np.c_[F(xc,k,Q[c][:,0],Q[c][:,1]),Q[c]].round(3).tolist())
    json.dump(dict(xc=xc.tolist(),k=k.tolist(),**{c:Q[c].tolist() for c in NM}),open('face.json','w'))
    from PIL import Image,ImageDraw
    E=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../../../../references/photos/mrv/exterieur/'; O=[]
    for p,(b,e) in dict(P018=((690,330,1290,1000),2),P016=((1640,480,2480,1500),1.4),P015=((215,750,905,1450),2)).items():
        i=Image.open(E+p+'.jpg').convert('RGB').crop(b); i=i.resize((int(i.width*e),int(i.height*e)),3); d=ImageDraw.Draw(i)
        for c,co in zip(NM,('yellow','lime','magenta','red')):
            for sg in (1,-1): d.line([tuple(x) for x in (proj(p,X[c]*[1,sg,1])-b[:2])*e],fill=co,width=1)
        O.append(i)
    r=Image.new('RGB',(sum(i.width for i in O),max(i.height for i in O))); x=0
    for i in O: r.paste(i,(x,0)); x+=i.width
    r.save('sup.jpg',quality=90)
