"""Peau du nez de la motrice d'extrémité MR3V / MR6V (mètres, X vers le nez, 0 = porte 2 ; Z 0 = rail). Numpy seul.
Données : entrees/nez_MR.json, tirées de cinq photos CC0 calées ensemble (P005, P006, P008, P009, P010 ; voir mesure_nez/)."""
import numpy as np, json, os
def PchipInterpolator(x,y):
    x,y=np.array(x,float),np.array(y,float); h=np.diff(x); d=np.diff(y)/h; m=np.r_[d[0],[0 if a*b<=0 else 2*a*b/(a+b) for a,b in zip(d,d[1:])],d[-1]]
    def f(t): i=np.clip(np.searchsorted(x,t)-1,0,len(h)-1); u=(t-x[i])/h[i]; return y[i]*(1+2*u)*(1-u)**2+m[i]*h[i]*u*(1-u)**2+y[i+1]*u*u*(3-2*u)+m[i+1]*h[i]*u*u*(u-1)
    return f
H=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(os.path.join(H,'entrees','nez_MR.json'),encoding='utf8'))
XJ=7.79                                                     # joint de cabine
FLANC=np.array(D['flanc'])                                  # (demi-largeur, z), mesuré au joint de cabine sur trois photos
def sec(z): return np.interp(z,FLANC[:,1],FLANC[:,0])
TOIT_NEZ=np.array(D['toit_nez'])                            # (y, z) de l'arête 3,41 m jusqu'à l'axe, au droit du joint
_z=np.array(D['z']); _x=np.array(D['xc']); _k=np.array(D['k'])
def F(y,z): return np.interp(z,_z,_x)-np.interp(z,_z,_k)*np.asarray(y)**2
def dF(y,z,e=.01): return (F(y+e,z)-F(y-e,z))/(2*e),(F(y,z+e)-F(y,z-e))/(2*e)
def normale(y,z):
    a,b=dF(y,z); n=np.stack([np.ones_like(a),-a,-b],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
C={k:np.array(D[k]) for k in ('ext','int','vit')}           # demi-contours (y, z), axe haut -> axe bas
ANC=dict(ext=[(1.078,3.436),(1.212,2.210),(.593,1.629)],int=[(1.070,3.353),(1.147,2.262),(.564,1.760)])   # joints des segments
def absc(P): return np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
def a(P,s,S=None): S=absc(P) if S is None else S; return np.stack([np.interp(s,S,P[:,i]) for i in range(P.shape[1])],-1)
def ancres(n): P=C[n]; S=absc(P); return np.array([0,*[S[np.argmin(np.hypot(*(P-q).T))] for q in ANC[n]],S[-1]])
def decale(P,d):
    """Décalage (m) d'un demi-contour dans le plan (y, z), + vers l'extérieur."""
    t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; q=P+d*np.c_[-t[:,1],t[:,0]]*np.sign(-t[len(t)//2,1]); q[0,0]=q[-1,0]=0; return q
def stations(n=56,c=.10):
    """Abscisses sur le contour extérieur, resserrées dans les angles, passant par les joints."""
    P=C['ext']; S=absc(P); t=np.gradient(P,axis=0); an=np.unwrap(np.arctan2(t[:,1],t[:,0])); k=np.abs(np.gradient(an,S)); k=np.convolve(np.pad(k,6,'edge'),np.ones(13)/13,'valid'); w=1+c*np.minimum(k,14)*3
    W=np.r_[0,np.cumsum((w[1:]+w[:-1])/2*np.diff(S))]; A=ancres('ext'); WA=np.interp(A,S,W); r=[]
    for i in range(4): m=max(2,round(n*(WA[i+1]-WA[i])/W[-1])); r+=list(np.linspace(WA[i],WA[i+1],m,endpoint=False))
    return np.interp(np.r_[r,W[-1]],W,S)
SE=stations()
def sur(n,d=0): s=np.interp(SE,ancres('ext'),ancres(n)); P=C[n]; return a(decale(P,d) if d else P,s,absc(P))
def bez(A,B,T,h0,h1,n=60):
    L=np.linalg.norm(B-A); q=np.array([A,A+np.array([1,0,0])*h0*L,B+T*h1*L,B]); t=np.linspace(0,1,n)[:,None]; return (1-t)**3*q[0]+3*(1-t)**2*t*q[1]+3*(1-t)*t*t*q[2]+t**3*q[3]
def yc(z): P=C['ext']; m=P[:,1]<3.402; return np.maximum(np.interp(z,P[m][::-1,1],P[m][::-1,0]),np.interp(z,[1.12,1.8],[.98,1.04]))
_t=np.linspace(1.0,3.6,1301); _y=np.convolve(np.pad(yc(_t),40,'edge'),np.hanning(83)[1:-1]/np.hanning(83).sum(),'valid')
def yc(z): return np.interp(z,_t,_y)
def contour(z,x0=XJ+.015):
    """Coupe horizontale de la peau, de l'axe vers le flanc."""
    c=float(yc(z)); y=np.linspace(0,c,40); f=np.c_[F(y,z),y,np.full(40,z)]; T=np.array([dF(c,z)[0],1,0]); T/=np.linalg.norm(T)
    return np.vstack([f,bez(np.array([x0,sec(z),z]),f[-1],T,.42,.30)[::-1][1:]])
def peau(M=16,bas=9,z0=1.12,ext=None):
    """Grille (rangées, M+1, 3) de la demi-peau y >= 0, du bord de l'anneau vers le joint ; puis le bas du nez. Renvoie (haut, bas)."""
    E=sur('ext',.007) if ext is None else ext; ic=int(np.argmax(E[:,1]<3.4005)); R=[]; ts=np.linspace(0,1,M+1)
    S=TOIT_NEZ; l=absc(S); lE=absc(E[:ic+1])
    for i in range(ic):                                     # dessus : de l'axe à l'angle
        w=lE[i]/lE[-1]; A=np.r_[XJ+.015,a(S,(1-w)*l[-1])]; B=np.r_[F(*E[i]),E[i]]; u=w*w*(3-2*w); n=np.array([np.sin(u*np.pi/2),np.cos(u*np.pi/2)]); g=np.dot(dF(*E[i]),n)*u-.85*(1-u); T=np.r_[g,n]; T/=np.linalg.norm(T)
        q=bez(A,B,T,.37*(1-u)+.42*u,.31*(1-u)+.30*u)[::-1]; s=absc(q); R.append(a(q,ts*s[-1],s))
    lt=absc(E); e=E[ic:]; lt=lt[ic:]; m=lt[np.argmin(np.abs(e[:,1]-2.2))]; zj=PchipInterpolator([lt[0],m,lt[-1]],[e[0,1],2.12,1.40])(lt)    # au joint, les rangées s'écartent : pas de facettes effilées
    CZ=np.linspace(1.0,3.45,491); CT=np.array([contour(z) for z in CZ]); CS=np.array([absc(q) for q in CT])
    def pt(z,y0,t):
        k=min(int((z-CZ[0])/(CZ[1]-CZ[0])),len(CZ)-2); f=(z-CZ[k])/(CZ[1]-CZ[0]); c=CT[k]*(1-f)+CT[k+1]*f; s=CS[k]*(1-f)+CS[k+1]*f; s0=np.interp(y0,c[:40,1],s[:40]); return a(c,s0+t*(s[-1]-s0),s)
    w=lambda t:t*t*(3-2*t)*.5+t*.5
    for q,z in zip(e,zj): R.append(np.array([pt(q[1]+(z-q[1])*w(t),q[0],t) for t in ts]))
    R[ic]=np.array([pt(e[0,1],e[0,0],t) for t in ts]); zl=R[-1][:,2]
    B=[R[-1]]+[np.array([pt(z*(1-f)+z0*f,0,t) for z,t in zip(zl,ts)]) for f in np.linspace(0,1,bas+1)[1:]]
    return np.array(R),np.array(B)
def tris(G):
    r=[]
    for i in range(len(G)-1):
        for j in range(G.shape[1]-1): p,q,s,t=G[i,j],G[i,j+1],G[i+1,j+1],G[i+1,j]; r+=[(p,q,s),(p,s,t)]
    return np.array(r)
def angle(x,y): return np.degrees(np.arctan2(np.abs(y),np.asarray(x)-7.4))
def lisse(n,l):
    """Table (abscisse, z) adoucie sur l unités, pour des limites de couleur sans angles."""
    q=np.array(D[n]); t=np.linspace(q[0,0]-2*l,q[-1,0]+2*l,801); p=lambda t:np.interp(np.where(t<q[0,0],2*q[0,0]-t,t),q[:,0],q[:,1]); d=np.linspace(-l,l,31); w=1-(d/l)**2; return t,sum(p(t+e)*g for e,g in zip(d,w))/w.sum()
_L={n:lisse(n,l) for n,l in (('bleu_nez',5),('carenage_nez',2),('bleu_flanc',.06),('gris_flanc',.06))}
def z_bleu(x,y): return np.interp(angle(x,y),*_L['bleu_nez'])
def z_carenage(x,y): return np.interp(angle(x,y),*_L['carenage_nez'])
def accroche(n=60):
    """Ligne de contact du carénage sur la peau, du joint de cabine vers l'axe."""
    r=[]
    for t in np.linspace(74,23.4,n):
        z=float(np.interp(t,*_L['carenage_nez'])); c=contour(z); w=angle(c[:,0],c[:,1]); r.append([*[np.interp(t,w,c[:,i]) for i in (0,1)],z])
    return np.array(r)
def z_flanc(n,x): return np.interp(x,*_L[n])
