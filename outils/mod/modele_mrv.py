"""Rame MRV (ligne 18), détaillée (ROADMAP, étape 5) : motrice d'extrémité, remorque, raccord.
blender --background --python modele_mrv.py -- motrice | remorque | raccord
Cotes : geometrie.py (flanc, bogies) et entrees/nez_MRV.json (nez, mesuré sur trois photos). Outils : modele_mr_extremite.py. Le statut de chaque partie est dans docs/modele/modeles_MRV.md."""
import sys, os, math, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, modele_mr_extremite as E, nez_mrv as N, geometrie as G, tissu_idfm as TI
from modele_mr_extremite import Lot, objet, rr, fl, panneau, baie, nappe, face3, cordon, tour, coupe, Vector, delaunay_2d_cdt
from modele_mr_intermediaire import coffre
from mathutils.geometry import tessellate_polygon
TI.famille('mrv'); import modele_mrv_interieur as I; PASSAGE=I.PASSAGE
E.N=N; E.sec=sec=N.sec; E.FZ=[float(z) for z in N.FLANC[:,1]]; E.mat_flanc=lambda z:'gris' if z<1.34 else 'blanc' if z<1.92 else 'bleu' if z<3.34 else 'blanc'
E.M('gris_clair','#C2C5C7',.4,.1,1,0,.5); E.M('vert_att','#1E5A48',.5,.1); E.M('patin','#A8742A',.6,.3); E.M('paroi','#96979B',.4)
TY='I' if E.arg and E.arg[0]=='remorque' else 'E'; g=G.voiture('MRV',TY); E.g=g; E.Z=Z=g['z']; AR=g['arr']; AV=N.XJ-.015 if TY=='E' else g['av']; E.AR,E.AV=AR,AV; DV=.925; ZH=3.222; ZG=3.38; FZ=E.FZ
VI=[(*sorted(b),Z['vitre_bas'],Z['vitre_haut'],.075) for b in g['vitres']+([g['cabine_vitre']] if TY=='E' else [])]; VP=[(*sorted((p+m*g['vitre_porte'][0],p+m*g['vitre_porte'][1])),Z['vitre_bas'],Z['vitre_haut'],.065) for p in g['portes'] for m in (1,-1)]; E.VI=VI
TOIT=[(1.186,3.38),(1.166,3.445),(1.128,3.52),(1.072,3.588),(1.0,3.638),(.98,3.646),(.90,3.662),(.60,3.688),(.30,3.70),(0,3.705)]; E.TOIT=TOIT
zt=lambda y:float(np.interp(abs(y),[p[0] for p in TOIT[::-1]],[p[1] for p in TOIT[::-1]]))
# ---------------------------------------------------------------- caisse et portes
def caisse():
    L,V=Lot(),Lot(); s=1; q=[AR]+[v for p in g['portes'] for v in (p-DV,p+DV)]+[AV]
    for a,b in zip(q[::2],q[1::2]): panneau(L,s,a,b,1.104,ZH,VI)
    JB=[-5.60,-3.57,-1.02,1.02,3.57,5.70]; JJ=[-5.65,-1.0,1.0,5.65]
    for J,z0,z1,k in ((JJ,.93,1.094,'gris_clair'),(JB,3.232,3.34,'bleu'),(JB,3.34,ZG,'blanc')):
        q=[AR,*J,AV]
        for i,(a,b) in enumerate(zip(q,q[1:])): panneau(L,s,a+.0025*(i>0),b-.0025*(i<len(q)-2),z0,z1,mat=k,bord=.03)
    q=[AR,*JB,AV]
    for i,(a,b) in enumerate(zip(q,q[1:])): a+=.0025*(i>0); b-=.0025*(i<len(q)-2); [L.poly([(a,*p),(b,*p),(b,*r),(a,*r)],'blanc',lambda c:(0,c[1],c[2]-2.6)) for p,r in zip(TOIT[:4],TOIT[1:5])]
    [L.poly([(AR,*p),(AV,*p),(AV,*r),(AR,*r)],'joint' if i==4 else 'toit',(0,.3,1)) for i,(p,r) in enumerate(zip(TOIT,TOIT[1:])) if i>=4]
    for t in VI: baie(L,V,s,*t)
    h=g['passage']/2; trous=[(a+.0315,b-.0315,c+.0315,d-.0315,r-.022) for a,b,c,d,r in VI]+[(p-h,p+h,1.10,3.08,.0005) for p in g['portes']]
    panneau(L,s,AR,AV,.93,ZG,trous,e=-.051,mat='noir',bord=0)
    for p in g['portes']:                                   # embrasure, seuil, rail de seuil vissé (P017)
        q=[1.10,*[z for z in FZ if 1.10<z<3.08],3.08]
        for x,k in ((p-h,1),(p+h,-1)): [L.poly([fl(x,c,s,-.050),fl(x,d,s,-.050),fl(x,d,s,-.098),fl(x,c,s,-.098)],'joint',(k,0,0)) for c,d in zip(q,q[1:])]
        L.poly([fl(p-h,3.08,s,-.050),fl(p+h,3.08,s,-.050),fl(p+h,3.08,s,-.098),fl(p-h,3.08,s,-.098)],'joint',(0,0,-1)); L.poly([fl(p-h,1.104,s,-.047),fl(p+h,1.104,s,-.047),(p+h,1.10,1.106),(p-h,1.10,1.106)],'acier',(0,0,1))
        y=sec(1.07); L.prisme([(p-.95,y,1.096),(p-.95,y+.036,1.096),(p-.95,y+.036,1.084),(p-.95,y+.018,1.078),(p-.95,y+.016,1.030),(p-.95,y,1.026)],(1.90,0,0),'acier','joint'); [L.disque((p-.86+i*.156,y+.0175,1.054),(0,1,-.05),.009,'chassis',8) for i in range(12)]
    [L.poly([(AR,p[0]-.03,p[1]-.02),(AV,p[0]-.03,p[1]-.02),(AV,max(r[0]-.03,0),r[1]-.02),(AR,max(r[0]-.03,0),r[1]-.02)],'noir',(0,.5,1)) for p,r in zip(TOIT,TOIT[1:])]
    L.miroir(); V.miroir(); ya=float(sec(.94))-.003; L.poly([(AR,-ya,.945),(AV,-ya,.945),(AV,ya,.945),(AR,ya,.945)],'chassis',(0,0,-1))
    q=[(y,z) for y,z in N.FLANC]+TOIT[1:]; C=[tuple(map(float,p)) for p in q+PASSAGE[::-1]]; tri=tessellate_polygon([[(y,z,0) for y,z in C]])      # demi-about percé du passage
    for x,h in ((AR,-1),)+(((AV,1),) if TY=='I' else ()):   # abouts
        for sy in (1,-1): [L.poly([(x,sy*C[i][0],C[i][1]) for i in f],'joint',(h,0,0)) for f in tri]
        L.poly([(x,-q[0][0],q[0][1]),(x,q[0][0],q[0][1]),(x,.66,1.10),(x,-.66,1.10)],'joint',(h,0,0))
    objet(L,'caisse','Body'); objet(V,'baies','Windows')
def portes():
    for i,p in enumerate(g['portes'],1):
        for s in (1,-1):
            for m in (1,-1):
                L,V=Lot(),Lot(); a,b=sorted((p+m*.015,p+m*.916)); t=next(t for t in VP if a<t[0] and t[1]<b); panneau(L,s,a,b,1.108,3.214,[t],e=-.006,bord=.042); baie(L,V,s,*t,e=-.006,jonc=False,prof=.0415); panneau(L,s,a,b,1.108,3.214,[(t[0]+.0315,t[1]-.0315,t[2]+.0315,t[3]-.0315,.043)],e=-.048,mat='paroi',bord=0,vers=-1)
                c,d=sorted((p,p+m*.0155)); panneau(L,s,c,d,1.108,3.214,e=-.003,mat='joint',bord=.045,mbord='joint'); xo=p+m*.062; L.poly([fl(xo-.009,1.385,s,-.0052),fl(xo+.009,1.385,s,-.0052),fl(xo+.009,1.500,s,-.0052),fl(xo-.009,1.500,s,-.0052)],'gris_clair',(0,s,0))
                if m==s: xc=p+m*.205; C=rr(xc-.044,xc+.044,1.405,1.505,.012,3); L.prisme([fl(*q,s,-.006) for q in C],(0,s*.002,0),'blanc','joint'); L.disque(fl(xc,1.442,s,-.0035),(0,s,0),.010,'joint',8); [L.disque(fl(xc+u*.032,1.455+w*.036,s,-.0035),(0,s,0),.004,'joint',6) for u in (1,-1) for w in (1,-1)]
                L.ajoute(V); objet(L,f'porte{i}_{"g" if s>0 else "d"}_{"av" if m>0 else "ar"}','Doors',(p+m*g['vantaux']/4,s*g['largeur']/2,0))
# ---------------------------------------------------------------- nez
FC=lambda p:(p[0]-6.4,p[1],(p[2]-2.2)*.7)
def nez():
    L=Lot(); A=N.peau(18); fb=lambda p:p[2]-float(N.z_bleu(p[0],p[1])); fh=lambda p:p[2]-float(N.z_haut(p[0],p[1]))
    for i in range(len(A)-1):
        for j in range(A.shape[1]-1):
            bas,P=coupe([A[i,j],A[i,j+1],A[i+1,j+1],A[i+1,j]],fb); mi,ha=coupe(P,fh) if len(P)>2 else ([],[])
            for q,k in ((bas,'blanc'),(mi,'bleu'),(ha,'blanc')):
                if len(q)>2: L.poly(q,k,FC)
    b=A[:,-1]; nj=int(np.sum(N.NS[:3])); [L.poly([p,q,q*[1,.96,.99],p*[1,.96,.99]],'noir',(-1,0,0)) for p,q in zip(b[:nj],b[1:nj+1])]
    r=[p+np.array([-.05*min(1,(i)/6),-.03*(p[1]>.9),.004]) for i,p in enumerate(b[nj:])]; [L.poly([p,q,v,u],'blanc',(0,0,-1)) for p,q,u,v in zip(b[nj:],b[nj+1:],r,r[1:])]; up=lambda i:np.array([-.09*min(1,max(0,i-15)/6)-.01,-.02,.010]); [L.poly([p,q,q+up(i+1),p+up(i)],'joint',(-1,-.3,0)) for i,(p,q) in enumerate(zip(r,r[1:]))]      # repli bas, à plat : la peau s'évase au-dessus de la lèvre
    p3=lambda q,h=0:face3(q,h); E0=N.apparie(N.decale(N.C['ext'],.007),[(.95,3.405),(1.222,2.62),(1.035,1.93),(.80,1.54)],N.NS); E1=N.apparie(N.decale(N.C['ext'],.0015),[(.95,3.405),(1.222,2.62),(1.035,1.93),(.80,1.54)],N.NS)
    L.grille([p3(E0),p3(E1,-.002)],'bleu',(1,0,0)); L.grille([p3(E1,-.002),p3(E1,-.03)],'joint',lambda c:(0,-c[1],2.5-c[2])); L.miroir(); objet(L,'nez','Front',angle=45)
    L=Lot(); q=[(float(sec(z))-.03,z) for z in np.linspace(.94,3.38,14)]+[(y-.03,z-.025) for y,z in N.TOIT_NEZ[1:-1]]+[(0,N.TOIT_NEZ[-1][1]-.025)]          # joint noir de cabine
    L.grille([[(6.97,*p) for p in q],[(7.07,*p) for p in q]],'joint',lambda c:(0,c[1],c[2]-2.2)); L.poly([(6.97,0,.94),(7.07,0,.94),(7.07,1.17,.94),(6.97,1.17,.94)],'joint',(0,0,-1)); L.miroir(); objet(L,'joint_cabine','Front')
AN=dict(led_e=[(.967,3.33),(1.009,3.262),(.966,1.896),(.940,1.840),(.73,1.555)],led_i=[(.945,3.315),(.985,3.247),(.930,1.934),(.899,1.883),(.62,1.675)])      # bouts du filet et de la barre (photos), coin bas
def lumieres():
    n=(16,1,26,1,10,8); e,i=(N.apparie(N.C[k],AN[k],n) for k in ('led_e','led_i')); r=np.cumsum((0,)+n); ks=[0,.15,.5,.85,1]; hs=[.0025,.006,.008,.006,.0025]
    for nom,k,d in (('anneau','diffuseur',0),('anneau_avant','led_avant',.0015),('anneau_arriere','led_arriere',.0015)):
        L=Lot(); Q=[face3(e*(1-u)+i*u,h+d) for u,h in zip(ks,hs)]
        for u,v in ((r[0],r[1]),(r[2],r[3]),(r[4],r[6])): L.grille([q[u:v+1] for q in Q],k,(1,0,0)); [L.poly([q[w] for q in Q]+[Q[-1][w]-[.008,0,0],Q[0][w]-[.008,0,0]],'joint' if nom=='anneau' else k,(0,0,h)) for w,h in ((u,1),(v,-1)) if w not in (0,r[6])]
        L.miroir(); objet(L,nom,'Lights')
    L=Lot(); c,z,l,h=.579,1.594,.092,.033                    # projecteurs : deux lampes dans un cadre noir, une grappe par moitié de barre
    pil=lambda a,b,q:[(x+q*math.cos(t),z+q*math.sin(t)) for x,ts in ((b,np.linspace(-math.pi/2,math.pi/2,7)),(a,np.linspace(math.pi/2,3*math.pi/2,7))) for t in ts]
    for a,b,q,k,d in ((c-l+h,c+l-h,h,'joint',.020),(c+.022,c+l-h,.022,'feu',.024),(c-l+h,c-.022,.022,'feu_rouge',.024)): P=face3(pil(a,b,q),d); L.poly(P,k,(1,0,0)); L.grille([np.vstack([P,P[:1]]),np.vstack([P,P[:1]])-[.020,0,0]],k,lambda x,m=P.mean(0):x-m)
    L.miroir(); objet(L,'feux_position','Lights')
def masque():
    L,V=Lot(),Lot(); vi=N.C['vit']; vi=vi[np.unique(np.r_[np.arange(0,len(vi),5),len(vi)-1])]; T=tour(vi); X=tour(N.apparie(N.decale(N.C['ext'],-.002),[(.95,3.405),(1.222,2.62),(1.035,1.93),(.80,1.54)],N.NS))
    ess=rr(-.560,-.352,1.812,2.012,.038,4); cam=rr(.345,.700,1.812,2.012,.038,4); nappe(L,X,[T,ess,cam],'masque',0,pas=.14); nappe(V,T,[],'verre',-.0015,pas=.14); q=face3(X,0); L.grille([np.vstack([q,q[:1]]),np.vstack([q,q[:1]])-[.03,0,0]],'joint',lambda c:(0,c[1],c[2]-2.4))
    so=N.decale(N.C['vit'],.030); cordon(L,tour(so[np.unique(np.r_[np.arange(0,len(so),5),len(so)-1])]),.010,.004,'joint'); ye=lambda z:float(np.interp(z,N.C['led_i'][::-1,1],N.C['led_i'][::-1,0]))-.035
    ys=np.linspace(-ye(2.085),ye(2.085),25); cordon(L,np.c_[ys,np.full(25,2.085)],.010,.004,'joint',ferme=False)      # joint entre pare-brise et bandeau bas
    for C,p in ((ess,.05),(cam,.09)):
        a=face3(C,0); b=a-[p,0,0]; L.grille([np.vstack([a,a[:1]]),np.vstack([b,b[:1]])],'joint',lambda c,m=a.mean(0):(0,m[1]-c[1],m[2]-c[2])); L.poly(b,'joint',(1,0,0)); cordon(L,C,.012,.006,'masque')
    x=float(N.F(.55,1.91)); L.boite(x-.10,x-.022,.488,.628,1.838,1.988,'gris_clair'); L.disque((x-.021,.558,1.947),(1,0,0),.032,'joint',16,.003); L.disque((x-.0175,.558,1.947),(1,0,0),.017,'masque',12); L.tube([(x-.05,.43,1.85),(x-.05,.43,1.95)],.018,'acier',10); V.poly([p-np.array([.012,0,0]) for p in face3(cam,0)],'verre',(1,0,0))
    P=lambda y,z,h:face3([(y,z)],h)[0]; po=P(-.472,1.945,.045); L.tube([P(-.472,1.945,-.03),po],.018,'chassis',10); L.tube([po,P(-.472,1.945,.062)],.027,'joint',12)      # essuie-glace : bras et balai (P018)
    L.tube([P(-.472,1.945,.05),P(-.33,2.035,.056),P(-.10,2.172,.050),P(.02,2.225,.042),P(.10,2.236,.036)],[.020,.017,.012,.010,.008],'joint',6); L.tube([P(-.515,1.920,.045),P(-.472,1.945,.050)],[.008,.016],'joint',6)
    ba=[P(y,z,h) for y,z,h in ((-.12,2.205,.012),(.05,2.228,.020),(.25,2.232,.020),(.45,2.226,.018),(.62,2.214,.012),(.72,2.203,.008))]; L.tube(ba,.007,'caoutchouc',5); L.tube([p+[.008,0,.010] for p in ba[1:5]],.008,'joint',5); objet(L,'masque','Front',angle=30); objet(V,'pare_brise','Windows')
# ---------------------------------------------------------------- bas du nez
def carenages():
    """Carénage gris clair du flanc, capot noir et absorbeur à nervures (P016, P018)."""
    L=Lot(); n=22; S=N.absc(N.AILE); H=N.a(N.AILE,np.linspace(0,S[-1],n)); B=N.AILE_BAS; b=N.a(B,np.linspace(0,N.absc(B)[-1],n)); H=H-[0,0,.014]; R=[]
    for h,w in zip(H,b): R.append([w+(h-w)*k+np.array([0,(.0 if k<.97 else -.010),0]) for k in (0,.25,.5,.75,.93,1)])
    L.grille(R,'gris_clair',(0,1,0)); [L.poly([p,q,q-[0,.035,-.004],p-[0,.035,-.004]],k,(0,0,h)) for C,k,h in ((H,'gris_clair',1),(b,'gris_clair',-1)) for p,q in zip(C,C[1:])]; L.grille([N.AILE-[0,.028,-.004],N.AILE-[0,.028,.03]],'joint',(0,1,0))
    A,Bq,C,D=(np.array(p) for p in ((7.90,1.150,1.118),(8.035,.470,1.128),(8.205,.560,1.022),(8.205,.985,1.022))); L.poly([A,Bq,C,D],'masque',(.5,0,1)); d=lambda p,z:np.array([p[0],p[1],z])
    L.poly([A,D,d(D,.755),d(A,.755)],'masque',(.3,1,0)); L.poly([Bq,C,d(C,.755),d(Bq,.90)],'masque',(0,-1,0)); L.poly([(7.10,1.165,1.02),(7.45,1.165,1.02),A,d(A,.755),(7.10,1.165,.755)],'chassis',(0,1,0)); L.poly([(7.10,1.165,.755),d(A,.755),d(D,.755),d(C,.755),(7.10,.56,.755)],'chassis',(0,0,-1)); L.poly([(7.45,1.165,1.02),A,Bq,(7.45,.47,1.10)],'joint',(0,0,1))
    L.prisme([(8.13,y,z) for y,z in rr(.548,1.0,.742,1.020,.05,4)],(.09,0,0),'joint'); L.boite(8.22,8.262,.600,.975,.765,1.0,'grille'); [L.prisme([(8.262,.600,z-.016),(8.312,.600,z-.004),(8.312,.600,z+.006),(8.262,.600,z+.016)],(0,.375,0),'chassis') for z in (.985,.932,.880,.828,.778)]
    L.boite(7.50,7.62,1.165,1.172,.90,.945,'acier'); [L.disque((x,1.172,.922),(0,1,0),.013,'chassis',8,.008) for x in (7.535,7.585)]; L.miroir(); objet(L,'carenages','Front',angle=35)
def attelage():
    """Tête d'attelage à deux ouvertures, coffret électrique (P015, P016, P018)."""
    L=Lot(); X=8.66; k=lambda u,v:((u-972)/280,.605-(v-1155)/280); q=[k(*p) for p in ((904,1100),(908,1087),(922,1079),(935,1075),(942,1069),(1003,1068),(1010,1075),(1030,1081),(1038,1090),(1040,1145),(1037,1152),(1018,1163),(1003,1174),(940,1174),(925,1163),(908,1152),(904,1140))]; g1=[(-.116+.104*math.cos(a),.734+.104*math.sin(a)) for a in np.linspace(0,2*math.pi,24,endpoint=False)]; g2=rr(.001,.231,.608,.861,.060,5)
    cs=[q,g1,g2]; pts=[Vector(p) for c in cs for p in c]; ed=[]; n=0
    for c in cs: ed+=[(n+i,n+(i+1)%len(c)) for i in range(len(c))]; n+=len(c)
    vv,_,ff,*_=delaunay_2d_cdt(pts,ed,[],1,1e-6); W=[tuple(v) for v in vv]
    for f in ff:
        c=np.mean([W[i] for i in f],0)
        if E.dedans(c,q) and not E.dedans(c,g1) and not E.dedans(c,g2): L.poly([(X,*W[i]) for i in f],'vert_att',(1,0,0))
    m=np.mean(q,0); L.poly([(X-.06,*p) for p in q],'vert_att',(-1,0,0)); [L.poly([(X,*a),(X,*b),(X-.06,*b),(X-.06,*a)],'vert_att',(0,(a[0]+b[0])/2-m[0],(a[1]+b[1])/2-m[1])) for a,b in zip(q,q[1:]+q[:1])]
    for c,p,mt,r in ((g1,.20,'joint',.80),(g2,.035,'vert_att',.97)): o=np.mean(c,0); f=[tuple(o+(np.array(u)-o)*r) for u in c]; L.grille([[(X,*u) for u in c],[(X-p,*u) for u in f]],mt,lambda w,o=o:(0,o[0]-w[1],o[1]-w[2]),True); L.poly([(X-p,*u) for u in f],mt,(1,0,0))
    L.disque((X-.0335,.115,.734),(1,0,0),.104,'joint',24); L.tube([(X-.19,-.116,.734),(X-.09,-.116,.734),(X-.03,-.116,.734)],[.055,.045,.018],'fonte',16); L.boite(X-.18,X-.05,-.085,-.060,.69,.77,'chrome')
    L.tube([(X-.01,0,.605),(X+.008,0,.605)],.024,'joint',14); L.tube([(X+.002,0,.605),(X+.012,0,.605)],.010,'acier',10); [L.disque((X+.001,y,z),(1,0,0),r,'chrome',10,.006) for y,z,r in ((-.030,.893,.015),(.024,.893,.009),(-.045,.605,.008),(.045,.605,.008),(0,.558,.008))]
    L.boite(X-.15,X-.06,-.205,.205,.57,.88,'vert_att'); L.tube([(X-.15,0,.73),(X-.32,0,.73)],.105,'joint',16); L.tube([(X-.32,0,.73),(7.55,0,.735)],.078,'joint',14); L.tube([(X-.44,0,.73),(X-.38,0,.73)],.115,'chassis',16); L.boite(X-.36,X-.16,-.21,-.105,.64,.78,'cvc'); L.boite(X-.60,X-.42,-.23,-.12,.64,.80,'cvc'); L.boite(X-.55,X-.46,-.234,-.229,.68,.77,'alerte')
    x=8.585; L.boite(x-.17,x,-.190,.202,.392,.530,'cvc'); L.boite(x,x+.007,-.192,.204,.510,.533,'chrome'); L.boite(x,x+.007,-.192,.204,.390,.411,'chrome')
    for y in (-.108,.122): [L.poly([(x+h,y+a,.4615+b) for a,b in P],mt,(1,0,0)) for h,P,mt in ((.003,((-.036,-.036),(.036,-.036),(.036,.036),(-.036,.036)),'alerte'),(.006,((-.030,-.029),(.030,-.029),(0,.029)),'joint'),(.009,((-.020,-.023),(.020,-.023),(0,.016)),'alerte'))]
    [L.boite(x-.24,x-.14,s*.15-.02,s*.15+.02,.49,.62,'chassis') for s in (1,-1)]; L.boite(7.3,7.65,-.17,.17,.58,.90,'chassis')
    L.boite(7.86,7.985,-.288,.152,.913,1.032,'cvc'); L.boite(7.84,7.97,-.392,-.292,.93,1.060,'coffre'); [L.boite(7.892,7.902,a,a+.013,.968,1.085,'coffre') for a in np.linspace(.225,.440,9)]; L.boite(7.892,7.902,.225,.453,.958,.971,'coffre'); L.boite(7.892,7.902,.225,.453,1.072,1.10,'coffre'); L.tube([(7.985,-.20,.95),(8.05,-.17,.945)],[.03,.024],'joint',10)      # coffret, grille, projecteur noir
    L.boite(7.10,7.86,-.55,.55,.84,1.085,'joint'); [L.poly([(7.866,s*.47,1.08),(7.866,s*.30,.93),(7.866,s*.27,.62),(7.866,s*.55,.80)],'coffre',(1,0,0)) for s in (1,-1)]
    for P,r in (([(7.6,-.30,.78),(7.85,-.32,.46),(8.15,-.26,.36),(8.40,-.16,.44)],.022),([(7.6,-.20,.70),(7.95,-.24,.34),(8.2,-.15,.33),(8.42,-.08,.42)],.018),([(7.6,.16,.68),(7.95,.14,.33),(8.2,.06,.32),(8.42,.03,.42)],.018),([(7.6,.28,.70),(7.95,.26,.38),(8.25,.18,.36),(8.42,.13,.43)],.022),([(7.5,-.45,.84),(7.7,-.48,.60),(7.85,-.42,.50),(7.7,-.3,.48)],.026)):
        p=np.array(P); L.tube([(1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3] for t in np.linspace(0,1,9)],r,'caoutchouc',7)
    objet(L,'attelage','Couplers',angle=35)
# ---------------------------------------------------------------- toiture
def decal(L,f,dx,dz): q=Lot(); f(q); q.V=[(x+dx,y,z+dz) for x,y,z in q.V]; L.ajoute(q)
def joints_toit(L,X): [L.poly([(x-.006,p[0]+.001,p[1]+.0015),(x+.006,p[0]+.001,p[1]+.0015),(x+.006,q[0],q[1]+.0015),(x-.006,q[0],q[1]+.0015)],'joint',(0,.3,1)) for x in X for p,q in zip(TOIT[5:],TOIT[6:])]
def coffre_toit(L,a,b,y=.80,z1=3.905,cales=4):
    """Coffre gris à couvercle, plaque signalétique et cales (I-01)."""
    L.boite(a,b,-y,y,3.700,z1-.02,'coffre'); L.boite(a-.02,b+.02,-y-.02,y+.02,z1-.02,z1,'cvc'); [L.boite(x-.04,x+.04,-y-.03,y+.03,3.60,3.72,'chassis') for x in np.linspace(a+.15,b-.15,cales)]
    for s in (1,-1): [L.boite(x-.012,x+.012,s*(y+.001),s*(y+.012),3.72,z1-.03,'cvc') for x in np.linspace(a+.05,b-.05,max(3,round((b-a)/.8)))]
def toiture():
    L=Lot(); joints_toit(L,(-3.55,3.55)); y=1.02
    if TY=='E':
        decal(L,E.cvc,-.19,-.022); L.miroir(); coffre_toit(L,-3.75,-1.25,cales=4); coffre_toit(L,-6.78,-3.82,z1=3.885,cales=5)          # climatisation du même type que la MR ; deux coffres gris derrière
        [L.boite(a,b,-.74,-.22,3.885,3.915,'cvc') for a,b in ((-6.3,-5.9),(-5.0,-4.6))]; L.boite(4.86,6.25,-.36,.36,3.685,3.735,'coffret')
        for x in (5.18,5.98): L.prisme([(x+.19*math.cos(t),.17*math.sin(t),3.735) for t in np.linspace(0,2*math.pi,12,endpoint=False)],(0,0,.045),'chassis'); L.boite(x-.11,x+.11,-.05,.05,3.78,3.80,'joint')      # antennes
        T=[tuple(p) for p in N.TOIT_NEZ[4:]]; tb=[(p[0],zt(p[0])) for p in T]; ti=[(p[0],max(p[1]-.004,q[1]+.002)) for p,q in zip(T,tb)]; Q=Lot(); Q.grille([[(6.62,y,z+.001) for y,z in tb],[(6.76,p[0],(p[1]*.6+q[1]*.4)) for p,q in zip(ti,tb)],[(AV,*p) for p in ti]],'blanc',(-.2,.3,1)); Q.poly([(6.62,*tb[0]),(6.76,ti[0][0],ti[0][1]*.6+tb[0][1]*.4),(AV,*ti[0]),(AV,*tb[0])],'blanc',(0,1,0)); Q.grille([[(AV,*p) for p in ti],[(AV,p[0],p[1]-.05) for p in ti]],'joint',(1,0,0)); Q.miroir(); L.ajoute(Q)      # remontée vers la cabine
    else:
        a,b=-2.85,.80; L.boite(a,b,-.84,.84,3.735,3.915,'blanc'); L.boite(a+.03,b-.03,-.70,.70,3.915,3.93,'cvc'); L.boite(a+.02,b-.02,-.80,.80,3.60,3.74,'joint')      # climatisation à grilles verticales (I-01, P020)
        for s in (1,-1): [L.boite(x,x+.29,s*.841,s*.845,3.765,3.875,'grille') for x in (-2.78,-2.45,-2.12,-1.72,-.60,-.22,.10,.43)]; [L.boite(x,x+.27,s*.845,s*.850,z,z+.008,'coffre') for x in (-2.77,-2.44,-2.11,-1.71,-.59,-.21,.11,.44) for z in (3.79,3.82,3.85)]
        coffre_toit(L,1.10,3.42,z1=3.925); L.boite(1.30,1.62,-.55,.55,3.925,3.955,'coffret'); L.tube([(3.42,s_*.60,3.90) for s_ in (-1,1)],.045,'chassis',10)
    for s in (1,-1): L.boite(AR+.30,(4.6 if TY=='E' else AV-.30),s*.965,s*.995,3.640,3.672,'coffret')
    objet(L,'toiture','Roof',angle=30)
# ---------------------------------------------------------------- dessous
def patte(L,x,s): 
    """Patte claire en U renversé qui porte les faisceaux (P016, P017)."""
    y=s*1.13; L.boite(x,x+.21,s*1.09,s*1.17,.875,.925,'gris_clair'); [L.prisme([(x+a,y-.03,.88),(x+a+.035,y-.03,.88),(x+a+.035,y-.03+s*-.05,.70),(x+a,y-.03+s*-.05,.70)],(0,.06,0),'gris_clair') for a in (0,.175)]; L.boite(x-.01,x+.22,s*.98,s*1.12,.685,.705,'chassis')
def triangle(L,x,z,y,s,r=.045): [L.poly([(x-r*k,s*(y+d),z-r*.8*k),(x+r*k,s*(y+d),z-r*.8*k),(x,s*(y+d),z+r*k)],m,(0,s,0)) for k,m,d in ((1,'alerte',.003),(.5,'joint',.006))]
def faisceaux(L,a,b): [L.tube([(a,s*q,z),(b,s*q,z)],.020,'caoutchouc',6) for s in (1,-1) for q,z in ((1.06,.735),(1.01,.74),(.96,.735))]
def dessous():
    """Côté droit (y < 0) et côté gauche de la motrice : I-01 et P016. Remorque : côté droit sur I-01, côté gauche supposé symétrique."""
    L=Lot(); y=.95
    if TY=='E':
        coffre(L,-2.15,-1.27,.29,.80,y,-1,vis=3); coffre(L,-1.24,-.02,.29,.80,y,-1,vis=4); coffre(L,.01,.22,.29,.80,y,-1); triangle(L,-1.72,.55,y+.008,-1); triangle(L,-.80,.55,y+.008,-1); L.boite(-.36,-.24,-y-.011,-y-.006,.50,.68,'barre'); L.boite(-.36,-.24,-y-.015,-y-.011,.50,.59,'bleu'); L.boite(.04,.19,-y-.011,-y-.006,.60,.70,'barre')
        L.boite(.25,1.05,-.85,-.05,.36,.80,'grille'); L.boite(1.60,2.0,-1.02,-.60,.60,.75,'cvc'); [L.boite(1.63+i*.05,1.65+i*.05,-1.025,-1.02,.62,.73,'grille') for i in range(7)]; L.tube([(2.18,-1.02,.52),(2.05,-.70,.58)],.085,'grille',14); L.tube([(3.35,-1.0,.62),(3.35,-.35,.62)],.195,'coffret',18); L.disque((3.35,-1.0,.62),(0,-1,0),.10,'chassis',12,.012)
        coffre(L,-2.95,.10,.30,.80,y,1,vis=6); L.boite(-1.2,-.95,y+.006,y+.013,.50,.62,'barre'); L.boite(.15,1.35,.10,.85,.36,.80,'grille'); L.boite(1.45,2.6,.30,.92,.48,.80,'coffre'); X=((-3.05,-2.68,-2.12,-1.40,-1.02,.06,.40,.72,1.42,1.69,2.18,2.62),(-3.05,-2.60,-1.90,-1.50,-.20,.20,1.30,1.75,2.20,2.62))
        for s in (1,-1): L.prisme([(x,s*1.08,z) for x,z in ((6.55,.94),(6.93,.94),(6.93,.74),(6.86,.74),(6.74,.80),(6.62,.90))],(0,s*.025,0),'coffre'); L.disque((6.80,s*1.107,.85),(0,s,0),.034,'joint',14,.002)      # platine percée
    else:
        for s in (-1,1): coffre(L,-3.02,-2.36,.31,.86,y,s,vis=2); coffre(L,-2.18,-.30,.31,.88,y,s,vis=5); triangle(L,-1.93,.50,y+.008,s); triangle(L,-1.02,.50,y+.008,s); coffre(L,.33,1.92,.32,.80,y,s,vis=4); triangle(L,.80,.50,y+.008,s); triangle(L,1.38,.50,y+.008,s); coffre(L,2.52,3.12,.33,.78,y,s,vis=2); L.boite(-.60,-.46,s*(y+.006),s*(y+.009),.50,.57,'barre')
        X=((-3.0,-2.55,-.30,.05,1.95,2.30,2.75),)*2; L.boite(-.28,.30,-.8,.8,.42,.80,'grille'); L.boite(1.95,2.5,-.8,.8,.42,.80,'grille')
    for s,xs in zip((-1,1),X): [patte(L,x,s) for x in xs]
    for xb in g['bogies']:                                  # longeron ajouré au-dessus de chaque bogie
        for s in (1,-1):
            P=[(xb-.58,.93),(xb+.68,.93),(xb+.68,.84),(xb+.62,.80),(xb+.40,.80),(xb+.34,.84),(xb-.50,.855),(xb-.58,.90)]; L.prisme([(x,s*1.075,z) for x,z in P],(0,s*.02,0),'coffre'); [L.poly([(xb-.44+i*.24,s*1.096,.93),(xb-.44+i*.24,s*1.13,.93),(xb-.44+i*.24+.10,s*1.096,.85)],'coffre',(h,0,-.3)) for i in range(5) for h in (1,-1)]
    faisceaux(L,-3.2,3.0); [L.boite(-3.6,3.6,s*.70-.05,s*.70+.05,.84,.93,'chassis') for s in (1,-1)]; objet(L,'dessous','Underframe',angle=35)
    L=Lot()
    for x,h in ((AR,-1),)+(((AV,1),) if TY=='I' else ()):    # tôles d'about et attelage permanent
        L.prisme([(x,-1.12,.93),(x,1.12,.93),(x,1.0,.74),(x,-1.0,.74)],(-h*.03,0,0),'coffre'); L.boite(x-h*.75,x-h*.03,-.16,.16,.62,.86,'chassis'); L.tube([(x-h*.10,0,.72),(x+h*.40,0,.72)],.075,'joint',12); [L.tube([(x-h*.05,s*.62,.86),(x+h*.12,s*.66,.62),(x+h*.40,s*.66,.56)],.022,'caoutchouc',6) for s in (1,-1)]
    objet(L,'toles','Underframe',angle=25)
def roue(L,x,s,r):
    q=Lot(); E.roue(q,x,s,r); q.m=['chassis' if k=='roue' else k for k in q.m]; L.ajoute(q); y=s*(.7825+.060); L.tube([(x,y,r),(x,y+s*.030,r)],[.082,.078],'grille',18); [L.disque((x+.05*math.cos(a),y+s*.030,r+.05*math.sin(a)),(0,s,0),.009,'laiton',6,.007) for a in (.5,2.6,4.7)]
def bogie(i,xb,capteurs):
    """Flexx Eco : châssis intérieur aux roues, frein à sabot ; frotteurs de troisième rail sur les motrices seulement (P016, P017, I-01)."""
    e=g['empattement']/2; r=g['roue']/2; L=Lot(); y=.50; hz=[(-e-.22,.50),(-e+.16,.53),(-.62,.60),(.62,.60),(e-.16,.53),(e+.22,.50)]; bz=[(-e-.22,.36),(-e+.16,.33),(-.55,.40),(.55,.40),(e-.16,.33),(e+.22,.36)]
    L.prisme([(x,y-.07,z) for x,z in hz+bz[::-1]],(0,.14,0),'grille','chassis'); L.boite(-.22,.22,0,.62,.38,.58,'chassis')
    L.tube([(0,.52,.60),(0,.52,.655),(0,.52,.72),(0,.52,.785),(0,.52,.84)],[.20,.265,.275,.265,.20],'caoutchouc',20); L.tube([(0,.52,.84),(0,.52,.93)],.21,'coffre',16); L.boite(-.30,.30,.30,1.05,.90,.935,'chassis')
    L.tube([(.10,.93,.50),(.10,.93,.80)],.045,'grille',12); L.tube([(.10,.93,.80),(.10,.93,.925)],.028,'chassis',10); L.tube([(.10,.60,.49),(.10,.97,.49)],.03,'chassis',8)      # amortisseur vertical
    for m in (1,-1):
        L.boite(m*(e-.60),m*(e-.50),.70,.86,.24,.58,'chassis'); L.prisme([(m*(e-.475),.72,.21),(m*(e-.445),.72,.38),(m*(e-.475),.72,.56),(m*(e-.515),.72,.54),(m*(e-.515),.72,.23)],(0,.12,0),'roue'); L.tube([(m*(e-.55),.68,.51),(m*(e-.55),.90,.51)],.045,'coffre',10); L.tube([(m*(e-.55),.68,.29),(m*(e-.55),.90,.29)],.045,'coffre',10)      # porte-sabot et sabot
    L.tube([(.13,.55,.33),(.13,.84,.33),(.13,.845,.33),(.13,.93,.33)],[.115,.115,.098,.098],'grille',18); L.disque((.13,.93,.33),(0,1,0),.070,'joint',12,.008); L.tube([(.13,.70,.33),(.13,.77,.33)],.121,'alerte',18,False)      # cylindre à étiquette jaune
    L.tube([(-e,.86,r),(-e,.965,r)],[.092,.092],'acier',14); L.tube([(-e,.965,r),(-e,.975,r)],.062,'cvc',12); L.tube([(-e+.02,.93,r+.09),(-e+.24,.93,r+.115),(-e+.50,.90,r+.095)],.018,'cvc',6); L.tube([(-e+.02,.95,r+.07),(-e+.12,.98,r+.16),(-e+.07,1.02,.75),(-e-.05,1.02,.93)],.014,'caoutchouc',6)      # capteur en bout d'essieu, une roue sur deux
    if capteurs:
        L.boite(-.41,-.20,.97,1.13,.20,.59,'cvc'); L.boite(-.375,-.255,1.13,1.135,.335,.425,'bleu'); L.poly([(-.35,1.135,.485),(-.29,1.135,.485),(-.32,1.135,.54)],'alerte',(0,1,0)); L.tube([(-.36,1.05,.20),(-.33,1.05,.13),(-.24,1.05,.13),(-.21,1.05,.18)],.014,'patin',6)
        L.boite(-.14,.19,1.0,1.15,.115,.525,'coffre'); L.boite(-.05,.11,1.15,1.156,.28,.38,'barre'); [L.boite(x,x+.016,1.15,1.152,.33,.43,'joint') for x in (-.115,.150)]; [L.disque((x,1.15,z),(0,1,0),.014,'joint',8,.005) for x in (-.09,.14) for z in (.245,.47)]; L.poly([(0,1.156,.425),(.05,1.156,.425),(.025,1.156,.475)],'alerte',(0,1,0)); L.boite(.13,.24,.95,1.13,.10,.20,'coffre'); L.boite(-.10,.21,1.12,1.29,.140,.165,'patin')
        for q in (([(-.12,1.08,.53),(.2,1.10,.64),(.45,1.0,.50),(.62,.92,.62)]),([(-.10,1.05,.53),(.3,1.02,.52),(.5,.98,.55),(.72,.90,.80)]),([(-.20,1.05,.59),(-.45,1.05,.72),(-.62,1.0,.74),(-.80,.9,.90)])): p=np.array(q); L.tube([(1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3] for t in np.linspace(0,1,8)],.015,'caoutchouc',6)
    L.miroir(); L.boite(-.16,.16,-.62,.62,.38,.58,'chassis')
    if TY=='E': [L.boite(m*.28,m*.80,-.36,.36,.24,.56,'grille') for m in (1,-1)]; [L.tube([(m*e,.05*m-.12,r),(m*e,.05*m+.12,r)],.22,'coffret',16) for m in (1,-1)]      # moteurs et réducteurs, cachés : ESTIMÉS
    if TY=='E' and xb>0:                                   # chasse-pierres et patin devant la première roue (P017)
        for s in (1,-1): L.prisme([(e+.40,s*.74,.34),(e+.55,s*.74,.30),(e+.56,s*.74,.08),(e+.47,s*.74,.06),(e+.38,s*.74,.20)],(0,s*.02,0),'grille'); L.boite(e+.20,e+.52,s*.70,s*.77,.33,.39,'chassis'); L.boite(e+.36,e+.50,s*.765,s*.81,.175,.205,'cvc'); L.tube([(e+.50,s*.79,.19),(e+.72,s*.80,.18),(e+.82,s*.84,.40),(e+.74,s*.90,.78)],.011,'caoutchouc',6)
    objet(L,f'bogie{i}','Bogies',(0,0,0),35).location=(xb,0,0)
    for m in (1,-1): L=Lot(); [roue(L,0,s,r) for s in (1,-1)]; L.tube([(0,-.72,r),(0,.72,r)],.080,'chassis',14); L.V=[(x,y_,z-r) for x,y_,z in L.V]; objet(L,f'bogie{i}_essieu{"A" if m>0 else "B"}','Wheels').location=(xb+m*e,0,r)
def raccord():
    """Soufflet noir sur tout le pourtour, cadre médian, câbles de toiture (I-01, P016). Vide de 0,89 m."""
    E.M('anthra','#54575D',.45,0,1,0,.3); d=G.v(G.MRV['intercirc'])/2; L=Lot(); ha=lambda e:[(1.13+e,.98),(1.15+e,1.5),(1.155+e,2.1),(1.135+e,2.65),(1.105+e,3.1),(1.065+e,3.32),(.96+e*.8,3.47+e*.6),(.70,3.53+e),(0,3.55+e)]; fac=lambda c:(0,c[1],c[2]-2.2)
    for s in (1,-1):
        X=np.linspace(s*(d-.004),s*.035,13); R=[ha([-.03,.005,.03,.005][i%4] if 0<i<12 else -.02) for i in range(13)]; L.grille([[(x,*p) for p in q] for x,q in zip(X,R)],'caoutchouc',fac); L.grille([[(x,0,.98) for x in X],[(x,*q[0]) for x,q in zip(X,R)]],'caoutchouc',(0,0,-1))
    L.grille([[(x,*p) for p in ha(.022)] for x in (-.035,.035)],'chassis',fac); [L.grille([[(x,*p) for p in ha(.022)],[(x,*p) for p in ha(-.06)]],'chassis',(h,0,0)) for x,h in ((-.035,-1),(.035,1))]; L.poly([(-.035,0,.96),(.035,0,.96),(.035,1.152,.96),(-.035,1.152,.96)],'chassis',(0,0,-1))
    for y,h in ((.30,.24),(.48,.30),(.66,.20)): L.tube([(d*math.cos(t)*1.0,y,3.63+h*math.sin(t)) for t in np.linspace(0,math.pi,11)],.022,'caoutchouc',6)
    P=PASSAGE; L.grille([[(-d,*p) for p in P],[(d,*p) for p in P]],'anthra',lambda c:(0,-c[1],2-c[2])); L.poly([(-d,0,1.10),(d,0,1.10),(d,.66,1.10),(-d,.66,1.10)],'acier_sat',(0,0,1)); [L.poly([(x-.009,0,1.1035),(x+.009,0,1.1035),(x+.009,.655,1.1035),(x-.009,.655,1.1035)],'grille',(0,0,1)) for x in (-.375,-.335,-.295,-.255,-.13,-.09,-.05,.05,.09,.13,.255,.295,.335,.375)]; L.miroir(); objet(L,'raccord','Intercirculation',angle=35)
if __name__=='__main__':
    q=E.arg[0]
    if q=='raccord': E.VOIT.name='MRV_J'; raccord(); E.finir('MRV_raccord.blend','Raccord entre voitures MRV.')
    else:
        E.VOIT.name='MRV_E' if TY=='E' else 'MRV_R'; caisse(); portes()
        if TY=='E': nez(); lumieres(); masque(); carenages(); attelage()
        toiture(); dessous(); [bogie(i,x,TY=='E') for i,x in enumerate(g['bogies'],1)]; I.monter(E)
        if TY=='E': o=bpy.data.objects['anneau_arriere']; o.hide_render=o.hide_viewport=True
        E.finir('MRV_motrice_extremite.blend' if TY=='E' else 'MRV_remorque.blend',('Motrice' if TY=='E' else 'Remorque')+' MRV, extérieur détaillé.')
