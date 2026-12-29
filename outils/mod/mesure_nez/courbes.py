import numpy as np, json
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation as Ro
from traces import T,SIL
W=dict(P005=(4000,3000),P006=(3000,2250),P008=(4000,3000),P009=(5794,3863),P010=(6000,4000)); C=json.load(open('cams.json'))
def proj(p,X):
    c=np.array(C[p]); wh=W[p]; R=Ro.from_rotvec(c[:3]).as_matrix(); q=X@R.T+c[3:6]; u=q[:,0]/q[:,2]; v=q[:,1]/q[:,2]; d=1+c[7]*(u*u+v*v); f=c[6]*1000
    return np.stack([wh[0]/2+f*u*d,wh[1]/2+f*v*d],1)
def rayon(p,uv):
    c=np.array(C[p]); wh=W[p]; R=Ro.from_rotvec(c[:3]).as_matrix(); q=(np.array(uv)-[wh[0]/2,wh[1]/2])/(c[6]*1000); x=q.copy()
    for _ in range(8): x=q/(1+c[7]*(x**2).sum(1))[:,None]
    d=np.c_[x,np.ones(len(x))]@R; return -R.T@c[3:6],d
if __name__=='__main__':
    print('SECTION au joint de cabine (plan x=7.79) : z, |y|')
    S=[]
    for p,uv in T['cab'].items():
        o,d=rayon(p,uv); k=(7.79-o[0])/d[:,0]; X=o+d*k[:,None]; S+= [(round(z,3),round(-y,3),p) for x,y,z in X]
    for s in sorted(S): print(*s)
    K=dict(ext=13,int=13,vit=13)
    ini=dict(ext=[(8.35,0,3.6),(8.3,.5,3.57),(8.15,1.08,3.44),(8.08,1.24,3.3),(8.1,1.28,2.9),(8.12,1.28,2.5),(8.2,1.215,2.21),(8.35,1.08,1.95),(8.5,.95,1.78),(8.65,.8,1.68),(8.75,.6,1.63),(8.85,.3,1.6),(8.87,0,1.59)])
    ini['int']=[(x,y*.93,2.6+(z-2.6)*.91) for x,y,z in ini['ext']]; ini['vit']=[(8.4,0,3.4),(8.35,.5,3.38),(8.2,.98,3.28),(8.15,1.1,3.15),(8.15,1.14,2.9),(8.18,1.14,2.65),(8.22,1.12,2.45),(8.28,1.06,2.3),(8.38,.98,2.18),(8.5,.8,2.17),(8.6,.5,2.16),(8.64,.25,2.16),(8.66,0,2.16)]
    R={}
    def courbe(P,n=260):
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; bc=((1,np.zeros(3)),(1,np.zeros(3)))
        L=s[-1]; g=[(1,np.array([0,1.,0])),(1,np.array([0,-1.,0]))]; return CubicSpline(s,P,bc_type=tuple(g))(np.linspace(0,L,n))
    for nm in ('ext','int','vit'):
        P0=np.array(ini[nm],float); fr=np.ones_like(P0,bool); fr[0,1]=fr[-1,1]=False
        def deb(v): P=P0.copy(); P[fr]=v; return P
        def res(v):
            P=deb(v); Q=courbe(P); F=np.vstack([Q[::-1]*[1,-1,1],Q[1:]]); r=[]
            for p,uv in T[nm].items():
                q=proj(p,F); a,b=q[:-1],q[1:]; u=np.array(uv)[:,None]; t=np.clip(((u-a)*(b-a)).sum(2)/((b-a)**2).sum(1),0,1); d=np.sqrt((((a+(b-a)*t[...,None])-u)**2).sum(2)+1e-9)
                if p in('P005','P008'): h=len(Q); d=d[:,h-1:] if (p=='P005' and nm=='zz') else d
                r.append(d.min(1)/(W[p][0]/4000)/2)
            return np.concatenate(r)
        def tot(v): P=deb(v); d2=P[2:]-2*P[1:-1]+P[:-2]; return np.r_[res(v),d2[:,0]*6,(np.linalg.norm(np.diff(P,axis=0),axis=1)-np.linalg.norm(np.diff(P0,axis=0),axis=1))*3]
        s=least_squares(tot,P0[fr],loss='soft_l1',max_nfev=80); P=deb(s.x); r=res(s.x)*2; print(nm,'rms px',np.sqrt((r**2).mean()).round(2),'max',r.max().round(1)); print(np.array2string(P.round(3),separator=',')); R[nm]=courbe(P,121).tolist(); R[nm+'_p']=P.tolist()
    json.dump(R,open('courbes.json','w'))
    # silhouettes de P008 : ramenées au plan médian y=0 (profil supérieur du nez)
    for k,uv in SIL.items(): o,d=rayon('P008',uv); q=-o[1]/d[:,1]; print(k,[(round(x,3),round(z,3)) for x,y,z in o+d*q[:,None]])
