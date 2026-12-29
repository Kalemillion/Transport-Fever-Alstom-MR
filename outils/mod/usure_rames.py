"""Usure des rames (demande de l'utilisateur, 29/12/2026 : « le métro n'a aucune marque d'usure visible »).
Le jeu montre la salissure là où masque > 1 - âge du véhicule (shaders/util/dirt_rust.fs) : la valeur du masque dit quand elle arrive ; un train neuf reste propre.
Caisse et portes (matière « caisse ») : une bande de texture par couleur, dépliée en mètres, avec nuages, éclats, coulures et bas de caisse plus sale. Partout ailleurs dehors (nez, bogies, toit, dessous, niveaux éloignés) : la salissure est portée par les sommets, par un petit décalage dans la colonne de couleur de la palette.
Répartitions du toit et du dessous relevées sur le Twindexx du jeu par le projet MI20 (outils/mod/usure.py), dont l'utilisateur a jugé l'usure."""
import numpy as np, palette_rames as Q
from PIL import Image
RG=(0,1,2,5,10,20,30,40,50,60,70,80,85,90,93,95,97,98,99,100)
BAS=(40,52,60,81,111,134,149,160,170,181,195,215,223,231,235,239,243,244,247,250); TOIT=(50,53,56,64,72,86,98,115,136,154,175,205,217,230,236,242,245,247,248,250)
MATIERE=dict(dirtColor=[.40,.375,.35],dirtOpacity=.15,dirtScale=10,rustColor=[.4,.26,.2],rustOpacity=.5,rustScale=3.95)
W=2048; PMX=.008; PMZ=.0155; HB=304; MG=16; Z0=.93      # image, mètres par pixel en long et en hauteur, hauteur d'une bande et sa marge, bas de caisse
BANDES=('bleu','blanc','gris','noir','toit','chassis'); CASES=dict(joint=110,acier=90,gris_clair=150,masque=85,diffuseur=85,carenage=120,cvc=140)      # petites pièces : une seule valeur
ROUILLE=dict(chassis=.45,coffre=.35,roue=.8,acier=.2,attelage=.6,fonte=.6,cvc=.12,grille=.2); PROPRE=dict(caoutchouc=.55,acier=.4,chrome=.4,feu=.3,feu_rouge=.3,diffuseur=.5,masque=.6,vitre_loin=.3)
DU=2/512      # décalage dans la colonne : ±2 pixels sur 8, donc jamais la couleur voisine
def pente(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def bruit(g,forme,lx,lz):
    """taches de lx sur lz mètres, moyenne 0, écart type 1, sans couture en long"""
    h,w=forme; n=max(4,round(w*PMX/lx)); m=max(4,round(h*PMZ/lz)+3); a=np.pad(g.normal(0,1,(m,n)).astype('f4'),((0,0),(3,3)),'wrap'); p=round(3*w/n); a=np.asarray(Image.fromarray(a).resize((w+2*p,h),Image.BICUBIC))[:,p:p+w]; return (a-a.mean())/a.std()
def bande(k):
    """salissure et rouille (0 à 255) d'une bande de couleur"""
    g=np.random.default_rng(31); f=(HB,W); z=(Z0+(np.arange(HB)-MG)*PMZ)[:,None]      # même tirage pour les bandes des flancs : une tache passe d'une couleur à l'autre
    nu=.5*bruit(g,f,2.4,1.3)+.38*bruit(g,f,.8,.6)+.3*bruit(g,f,.28,.25)+.22*bruit(g,f,.1,.1)+.15*bruit(g,f,.04,.05); nu/=nu.std()
    fin=.7*bruit(g,f,.07,.05)+.5*bruit(g,f,.03,.04); fin/=fin.std(); ou=.75*bruit(g,f,1.9,1.2)+.65*bruit(g,f,.6,.4); ou/=ou.std(); s=2.5-.6*ou; ecl=np.clip((fin-s+.15)*4,0,1)
    cou=pente(bruit(g,f,.05,1.3),.9,2.3); v=nu+1.7*ecl+.9*cou*(1 if k=='toit' else pente(z,3.5,2.3)); r=np.clip((fin-s)*260,0,210)
    if k in('toit','chassis'): u=np.interp(v,np.percentile(v,RG),TOIT if k=='toit' else BAS)
    else:      # flancs : film de poussière qui s'épaissit vers le bas et sous le toit, coulures, quelques éclats ; des nuages trop marqués faisaient des éclaboussures de boue
        do=.75*bruit(g,f,3.1,1.1)+.45*bruit(g,f,.9,.45)+.2*bruit(g,f,.2,.2)+.1*bruit(g,f,.05,.05); do/=do.std()
        u=90+36*pente(z,2.6,1.2)+104*pente(z,1.55,.98)+52*pente(z,3.25,3.6)+17*do+80*np.clip((fin-s-.4)*4,0,1)+62*cou*pente(z,3.5,2.6)*np.clip(.75+.4*bruit(g,f,1.2,.5),0,1.4)
    return u.clip(0,250),r*(1. if k in('toit','chassis') else .6)
def feuille():
    a=np.zeros((W,W,3),'u1'); a[...,0]=255
    for i,k in enumerate(BANDES): u,r=bande(k); a[i*HB:(i+1)*HB,:,1]=u; a[i*HB:(i+1)*HB,:,2]=r; a[i*HB:(i+1)*HB,:,0]=0 if k=='bleu' else 255
    for i,v in enumerate(CASES.values()): y=len(BANDES)*HB+32*i; a[y:y+32,:,1]=v
    return a
def aplats(fam):
    """couleur, puis métal, brillance et occlusion des bandes"""
    p=dict(zip(Q.COL,Q.palette(fam))); o=[]
    for c in (lambda t:Q.rgb(t[0]),lambda t:[255*t[2],255*(1-t[1]),255]):
        a=np.zeros((W,W,3),'u1')
        for i,k in enumerate(BANDES): a[i*HB:(i+1)*HB]=np.round(c(p[k]))
        for i,k in enumerate(CASES): y=len(BANDES)*HB+32*i; a[y:y+32]=np.round(c(p[k]))
        o.append(Image.fromarray(a))
    return o
def colonnes(fam):
    """masques de la palette : la salissure croît de gauche à droite du milieu de chaque colonne"""
    n=Q.TAILLE; e=n//Q.NC; d=np.clip(((np.arange(e)+.5)/e-.5)/(2*DU*Q.NC)+.5,0,1); a=np.zeros((n,3)); a[:,0]=255
    for i,k in enumerate(Q.COL): a[i*e:(i+1)*e]=np.c_[np.full(e,0 if k=='bleu' else 255),255*d*PROPRE.get(k,1),255*ROUILLE.get(k,0)*pente(d,.55,.95)]
    return np.repeat(np.round(a).astype('u1')[None],n,0)
# ---------- mailles
code=lambda V:np.floor(V[:,6]*Q.NC).astype(int)
def caisse(V,I,porte=False):
    """coordonnées dépliées : x en long, hauteur puis retour vers l'axe en haut ; un sommet partagé par deux couleurs est dédoublé"""
    c=code(V)[I]; ct=np.median(c,1).astype(int); cle,inv=np.unique(np.c_[I.reshape(-1),np.repeat(ct,3)],axis=0,return_inverse=True); V=V[cle[:,0]].copy(); I=inv.reshape(-1,3); k=cle[:,1]; x,y,z=V[:,:3].T; h=0 if porte else abs(y).max(); noms=np.array(Q.COL)[k]; tour=np.maximum(h-abs(y),0) if h else abs(y)
    U=(x-abs(y)+np.where(y<0,7.3,0)+20)/(W*PMX); s=z-Z0+tour; f=noms=='chassis'; s=np.where(f,y+h+z-Z0,s); U=np.where(f,(x+.3*y+20)/(W*PMX),U); U=np.where(noms=='toit',(x+np.where(y<0,7.3,0)+20)/(W*PMX),U); T=np.zeros(len(V))
    for i,b in enumerate(BANDES): m=noms==b; T[m]=(i*HB+MG+np.clip(s[m]/PMZ,-8,HB-MG-8))/W
    for i,b in enumerate(CASES): m=noms==b; T[m]=(len(BANDES)*HB+32*i+16)/W; U[m]=.5
    assert np.isin(noms,BANDES+tuple(CASES)).all(),set(noms)-set(BANDES)-set(CASES)
    V[:,6]=U; V[:,7]=T; return V,I
_c={}
def _flanc(l):
    """masque des flancs adouci sur l centimètres, pour les sommets du nez et des niveaux éloignés"""
    if l not in _c:
        from scipy.ndimage import gaussian_filter1d as fl
        _c[l]=fl(fl(bande('blanc')[0].astype('f4'),l/100/PMX,axis=1,mode='wrap'),l/100/PMZ,axis=0,mode='nearest')/255
    return _c[l]
def sommets(V,nom):
    """salissure par sommet, rangée dans le petit décalage de u"""
    c=code(V); noms=np.array(Q.COL)[c.clip(0,len(Q.COL)-1)]; x,y,z=V[:,:3].T; ao=np.clip((V[:,7]*Q.TAILLE-1)/(Q.RANGS-2),0,1); on=lambda a,b,p:np.sin(a*x+p)*np.sin(b*z+1.3*p+.7*a*y); 
    if '|soufflet' in nom: x,y=abs(x)-abs(x).max(),abs(y)      # même salissure des deux côtés du milieu, quelle que soit la voiture voisine
    n=(on(3.1,4.3,.5)+on(7.7,6.1,2.1)+on(17,13,4.)+on(31,27,1.))/1.0
    if '|soufflet' in nom: n=.6*np.sin(1.9*y+.8)+.5*np.sin(4.3*y+2)      # taches larges : les plis ont trop peu de sommets pour des taches fines, qui faisaient du marbre
    d=.6+.13*n+.10*np.maximum(V[:,5],0)+.16*(1-ao)
    if '|nez' in nom or '|voiture' in nom:
        h=abs(y).max(); s=z-Z0+np.maximum(h-abs(y),0); i=np.clip(MG+s/PMZ,0,HB-1).astype(int); j=((x-abs(y)+np.where(y<0,7.3,0)+20)/PMX).astype(int)%W; F=_flanc(4 if '|nez' in nom else 25)[i,j]; m=np.isin(noms,('bleu','blanc','gris','gris_clair','noir','masque','joint','diffuseur','vitre_loin')); d=np.where(m,F,d)
    V=V.copy(); V[:,6]=(c+.5)/Q.NC+DU*(2*np.clip(d,.02,.98)-1); return V
def poser(q):
    for k in [k for k in q if k.endswith('#V')]:
        n=k[:-2].rsplit('_l',1)[0]; p=n.split('|')[-1]; i=k[:-1]+'I'
        if '|' in n and p=='caisse' or n.startswith('vantail') and n.count('_')==2: q[k],q[i]=caisse(q[k],q[i],'|' not in n)
        elif p in('dehors','nez','pantographe') or p.startswith(('soufflet','voiture','bogie','essieu')): q[k]=sommets(q[k],n)
    return q
