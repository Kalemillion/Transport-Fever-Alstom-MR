"""Peau du nez de la motrice MRV (mètres, X vers le nez, 0 = porte 2 ; Z 0 = rail). Numpy seul.
Données : entrees/nez_MRV.json, tirées de trois photos CC0 calées ensemble (P015, P016, P018 ; voir mesure_nez/mrv/).
Mêmes noms que nez_mr.py, pour que les fonctions de modele_mr_extremite.py s'en servent."""
import numpy as np, json, os
H=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(os.path.join(H,'entrees','nez_MRV.json'),encoding='utf8'))
XJ=7.02; FLANC=np.array(D['flanc']); TOIT_NEZ=np.array(D['toit_nez'])
def sec(z): return np.interp(z,FLANC[:,1],FLANC[:,0])
_z,_x,_k,_q=(np.array(D[n]) for n in ('z','xc','k','q'))
def F(y,z): y=np.asarray(y,float); return np.interp(z,_z,_x)-np.interp(z,_z,_k)*y**2-np.interp(z,_z,_q)*y**4
def dF(y,z,e=.01): return (F(y+e,z)-F(y-e,z))/(2*e),(F(y,z+e)-F(y,z-e))/(2*e)
def normale(y,z):
    a,b=dF(y,z); n=np.stack([np.ones_like(a),-a,-b],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
C={k:np.array(D[k]) for k in ('ext','led_e','led_i','vit')}      # demi-contours (y, z), axe haut -> axe bas
def absc(P): return np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
def a(P,s,S=None): P=np.asarray(P,float); S=absc(P) if S is None else S; return np.stack([np.interp(s,S,P[:,i]) for i in range(P.shape[1])],-1)
def decale(P,d):
    t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; q=P+d*np.c_[-t[:,1],t[:,0]]*np.sign(-t[len(t)//2,1]); q[0,0]=q[-1,0]=0; return q
def pres(P,q): return absc(P)[np.argmin(np.linalg.norm(np.asarray(P)-q,axis=1))]
def apparie(P,A,n):
    """Contour P découpé aux points d'ancrage A, n[i] pas dans chaque tronçon : deux contours appariés ont les mêmes rangs."""
    S=absc(P); s=[0,*[pres(P,q) for q in A],S[-1]]; return a(P,np.concatenate([np.linspace(u,v,k,endpoint=False) for u,v,k in zip(s,s[1:],n)]+[[s[-1]]]),S)
AILE,AILE_BAS,LEVRE=(np.array(D[k]) for k in ('aile','aile_bas','levre'))      # arête haute et basse du carénage, lèvre (coin -> axe)
def bord():
    """Bord extérieur de la peau : axe du toit au joint -> flanc -> arête du carénage -> lèvre -> axe bas."""
    x=XJ+.015; z=np.linspace(TOIT_NEZ[0,1],AILE[0,2],40)[1:]; return np.vstack([np.c_[np.full(len(TOIT_NEZ),x),TOIT_NEZ[::-1]],np.c_[np.full(len(z),x),sec(z),z],AILE[1:],LEVRE[1:]])
NS=(14,12,10,12,14)
def peau(M=16):
    """Grille (rangs, M+1, 3) de la demi-peau y >= 0 : colonne 0 = bord du masque, colonne M = bord extérieur."""
    B=bord(); E2=apparie(decale(C['ext'],.007),[(.95,3.405),(1.222,2.62),(1.035,1.93),(.80,1.54)],NS); E=np.c_[F(E2[:,0],E2[:,1]),E2]
    O=apparie(B,[(XJ+.015,1.08,3.55),(XJ+.015,sec(2.5),2.5),AILE[0],LEVRE[0]],NS); r=np.cumsum((0,)+NS); R=[]
    t2=np.gradient(E2,axis=0); t2/=np.linalg.norm(t2,axis=1)[:,None]; n2=np.c_[-t2[:,1],t2[:,0]]; n2*=np.sign(n2[len(n2)//2,0]); n2[0]=(0,1); n2[-1]=(0,-1); u=np.linspace(0,1,60)[:,None]; ts=np.linspace(0,1,M+1)
    for i,(o,e) in enumerate(zip(O,E)):
        g=float(np.dot(dF(*E2[i]),n2[i])); Te=np.r_[g,n2[i]]; Te/=np.linalg.norm(Te); d=e-o; L=np.linalg.norm(d)
        plat=np.array([d[0],0,d[2]]); plat/=np.linalg.norm(plat); h=np.array([d[0],d[1],0]); h/=np.linalg.norm(h)+1e-9
        k=np.clip((i-r[4])/8,0,1); le=h*(.55-.40*k)+np.array([0,0,.45+.55*k]); le/=np.linalg.norm(le)
        if i<=r[2]: To=np.array([1,0,-.10*max(0,1-i/r[1])])
        elif i<=r[3]: w=(i-r[2])/(r[3]-r[2]); To=np.array([1,0,0])*(1-w)+plat*w
        else: w=np.clip((i-r[3])/(r[4]-r[3]),0,1)**2; To=plat*(1-w)+le*w
        To=To/np.linalg.norm(To); h0,h1=(.36,.36) if i<=r[3] else (.36,.40); q=(1-u)**3*o+3*(1-u)**2*u*(o+To*h0*L)+3*(1-u)*u*u*(e+Te*h1*L)+u**3*e; q=q[::-1]; R.append(a(q,ts*absc(q)[-1]))
    return np.array(R)
def angle(x,y): return np.degrees(np.arctan2(np.abs(y),np.asarray(x)-6.6))
def _t(n): q=np.array(D[n]) if n in D else np.array([[0,0],[90,0]]); return q[:,0],q[:,1]
_L={n:_t(n) for n in ('bleu_bas','bleu_haut')}
def z_bleu(x,y): return np.interp(angle(x,y),*_L['bleu_bas'])
def z_haut(x,y): return np.interp(angle(x,y),*_L['bleu_haut'])
def tris(G):
    p,q,s,t=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1]; return np.concatenate([np.stack([p,q,s],2).reshape(-1,3,3),np.stack([p,s,t],2).reshape(-1,3,3)])
