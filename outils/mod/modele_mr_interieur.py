"""Intérieur détaillé des voitures MR3V / MR6V. Appelé par modele_mr_extremite.py et modele_mr_intermediaire.py.
Cotes relevées sur P002, P003 et P004 (caméras calées, voir docs/modele/interieurs_mr.md, où figure le statut de chaque partie). Demi-coupe : (y, z), y > 0."""
import math, os, numpy as np, amenagement_mr as A, tissu_idfm as TI, sol_idfm as SI
def monter(E,typ):
    """typ : 'E' motrice d'extrémité, 'R' remorque, 'M' motrice intermédiaire."""
    Lot,objet,rr,fl,panneau=E.Lot,E.objet,E.rr,E.fl,E.panneau; AR,AV=E.AR,E.AV; N=E.N; P_=E.g['portes']; X0=AR+.03; X1=7.62 if typ=='E' else AV-.03; SO=1.10; B_=A.bouts(typ)
    for a in (('coque','#0E4463',.3,0,1,0,.5),('s_bleu',TI.moyenne('s_bleu'),.95),('s_rouge',TI.moyenne('s_rouge'),.95),('rouge','#B0182C',.22,0,1,0,.6),('plafond','#A9A5A4',.45,.2),('soffite','#C9C4C0',.25,0,1,0,.4),('ecran','#0B0C0F',.12,0,1,0,.6),('ecran_on','#B9D3E2',.3),('seuil','#ECC920',.7),('symbole','#D2D3D1',.7),('sol_clair',TI.moyenne('sol_clair'),.7),('sol_fonce',TI.moyenne('sol_fonce'),.7),('orange','#F2701D',.4),('temoin','#3A5BFF',.3),('creme','#E2DAD3',.3,0,1,0,.4),('capot','#CDC5BE',.3,0,1,0,.4)):
        if a[0] not in E.MD:
            E.M(*a)
            if a[0] in TI.DESSIN:                                         # tissu IDFM : dessin de tissu_idfm.py
                import bpy
                T=E.MD[a[0]].node_tree; i=T.nodes.new('ShaderNodeTexImage'); u=T.nodes.new('ShaderNodeUVMap'); u.uv_map='tissu'; i.image=bpy.data.images.load(os.path.normpath(os.path.join(E.OUT,'textures','tissu_idfm.png')),check_existing=True); T.links.new(u.outputs[0],i.inputs[0]); T.links.new(i.outputs[0],T.nodes['Principled BSDF'].inputs['Base Color'])
    def barre(P,r,k='barre',n=8,bouts=True,pas=2):
        """Tube le long d'une courbe lisse passant par les points P."""
        P=[np.array(p,float) for p in P]; r=list(r) if hasattr(r,'__len__') else [r]*len(P); Q=[2*P[0]-P[1],*P,2*P[-1]-P[-2]]; o=[];q=[]
        for i in range(1,len(Q)-2):
            a,b,c,d=Q[i-1:i+3]; l=np.linalg.norm(c-b); m0=(c-a)/max(np.linalg.norm(c-a),1e-9)*l; m1=(d-b)/max(np.linalg.norm(d-b),1e-9)*l
            for t in np.arange(pas)/pas: o.append((2*t**3-3*t*t+1)*b+(t**3-2*t*t+t)*m0+(3*t*t-2*t**3)*c+(t**3-t*t)*m1); q.append(r[i-1]+(r[i]-r[i-1])*t)
        B.tube([*o,P[-1]],[*q,r[-1]],k,n,bouts)
    dans=lambda c:(0,-c[1],2.2-c[2]); haut=(0,0,1); bas=(0,0,-1)
    C=Lot(); S=Lot(); B=Lot(); U=Lot(); K=Lot()                       # coque, sièges, barres, lumières, détails vus de près seulement
    # ------------------------------------------------------------ doublage du flanc
    s=1; tb=[(a+.0315,b-.0315,c+.0315,d-.0315,r-.022) for a,b,c,d,r in E.VI]; fin=AV if typ!='E' else 7.62
    noir=[(-4.66,-1.36),(1.36,4.66)]+[tuple(sorted((h*7.41,h*8.12))) for h in B_]
    X=sorted({X0,fin,*[v for n in noir for v in n],*[p+m*.825 for p in P_ for m in (1,-1)]})
    for a,b in zip(X,X[1:]):
        m=(a+b)/2
        if any(abs(m-p)<.825 for p in P_): continue
        n=any(u<m<v for u,v in noir); panneau(C,s,a,b,1.10,1.985,e=-.097,mat='creme',bord=0,vers=-1); panneau(C,s,a,b,1.985,3.10,tb if n else (),e=-.097,mat='ecran' if n else 'creme',bord=0,vers=-1)
    for a,b,c,d,r in tb: C.poly([fl(a-.02,2.947,s,-.0985),fl(b+.02,2.947,s,-.0985),(b+.02,1.225,3.20),(a-.02,1.225,3.20)],'noir',(0,1,0))      # ferme le dessus du soffite, vu du dehors
    for a,b in noir[:2 if typ=='E' else 9]+(noir[2:] if typ=='E' else []):      # tablette noire sous les vitres
        q=[(1.300,1.972),(1.252,1.972),(1.244,1.984),(1.244,2.000),(1.254,2.010),(1.300,2.014)]; C.prisme([(a,*p) for p in q],(b-a,0,0),'ecran',bouts=True)
    # ------------------------------------------------------------ sol
    # cahier design sol IDFM : clair dans les zones de passage, foncé sous les sièges et à la place fauteuil, découpes droites alignées sur les sièges, coins libres de 70 mm.
    # Les photos P002 à P004 montrent un sol clair à petits carrés, sans zones : la charte est suivie à la demande de l'utilisateur (28/12/2026)
    M=Lot(); xe=X1+.4*(typ=='E'); SI.pose(S,'sol_clair',[(X0-.03,-1.27),(xe,-1.27),(xe,1.27),(X0-.03,1.27)],SO)
    for bx,(c,XR,ap) in A.ROUGES[typ].items():
        SI.zone(S,bx-1.80,bx+1.80,.285,1.272,-c,SO); a,b=min(XR)-A.PAS/2,max(XR)+A.PAS/2      # doubles, puis banc rouge
        if not ap: SI.zone(S,bx-1.632,bx+1.632,.690,1.272,c,SO); continue
        d=min(XR)>ap[0]; u0,u1=(bx-1.632,a) if d else (b,bx+1.632); SI.zone(S,u0,u1,.46,1.272,c,SO,(d,not d)); SI.zone(S,*((a,bx+1.632) if d else (bx-1.632,b)),.690,1.272,c,SO,(not d,d)); SI.symbole(K,sum(ap)/2,c,1.200-.300,SO)
    for h in B_:
        x0,x1=7.43,(-X0 if h<0 else X1); SI.zone(S,*sorted((h*x0,h*x1)),.690,1.272,1,SO,(1,0) if h>0 else (0,1)); SI.zone(S,*sorted((h*x0,h*x1)),.690,1.272,-1,SO,(1,0) if h>0 else (0,1))
    # ------------------------------------------------------------ plafond : LED, bandeau noir incliné, corniche, soffite
    XP=7.62 if typ=='E' else X1; PR=[(0,3.300),(.505,3.300),(.518,3.240),(.660,3.232),(.648,3.180),(.800,2.996),(.812,2.990),(.792,2.964),(1.160,2.945),(1.262,2.945)]; km=('plafond','joint','led_int','barre','ecran','barre','barre','soffite')
    for (p,q),k in zip(zip(PR,PR[1:]),km):
        (U if k=='led_int' else C).poly([(X0,*p),(XP,*p),(XP,*q),(X0,*q)],k,dans)
    xs=[X0,*[p+m*.87 for p in P_ for m in (-1,1)],XP]
    for a,b in zip(xs[::2],xs[1::2]): C.poly([(a,*PR[8]),(b,*PR[8]),(b,*PR[9]),(a,*PR[9])],'soffite',bas)
    for p in P_:                                                       # au-dessus des portes : retombée du soffite, vue porte ouverte ; voyant orange encastré
        a,b=p-.87,p+.87; C.poly([(a,1.160,2.945),(b,1.160,2.945),(b,1.160,3.098),(a,1.160,3.098)],'soffite',(0,1,0)); C.poly([(a,1.160,3.098),(b,1.160,3.098),(b,1.262,3.098),(a,1.262,3.098)],'joint',bas); [C.poly([(x,1.160,2.945),(x,1.262,2.945),(x,1.262,3.098),(x,1.160,3.098)],'soffite',(h,0,0)) for x,h in ((a,1),(b,-1))]
        C.poly([(x,y,2.945+.0205*(1.16-y)/.368-.004) for x,y in rr(p-.22,p+.22,1.050,1.096,.020,3)],'orange',bas)      # centré sur la porte (demande de l'utilisateur, 29/12/2026 ; il était décalé vers l'avant)
        C.poly([(a+.01,1.165,1.1045),(b-.01,1.165,1.1045),(b-.01,1.262,1.1075),(a+.01,1.262,1.1075)],'seuil',haut); [C.poly([(a+.01,y,1.1115),(b-.01,y,1.1115),(b-.01,y+.014,1.1115),(a+.01,y+.014,1.1115)],'joint',haut) for y in (1.180,1.207,1.234)]      # seuil rainuré
    for p in P_:                                                       # deux écrans par porte sur le bandeau noir, sans logo ni plan
        for m in (1,-1):
            a,b=sorted((p+m*.17,p+m*1.08)); f=lambda x,t:(x,.648+.152*t-.004*.77,3.180-.184*t-.004*.64); C.poly([f(a,.10),f(b,.10),f(b,.88),f(a,.88)],'ecran_on',dans)
    for x in np.arange(-1.41,1.42,.564):                               # spots carrés du soffite
        for bx in (-3,3): U.poly([(bx+x-.032,1.070,2.9455),(bx+x+.032,1.070,2.9455),(bx+x+.032,1.110,2.9432),(bx+x-.032,1.110,2.9432)],'led_int',bas)
    for x in (*[h*7.35 for h in B_],*([7.35] if typ=='E' else [])): U.poly([(x-.032,1.070,2.9455),(x+.032,1.070,2.9455),(x+.032,1.110,2.9432),(x-.032,1.110,2.9432)],'led_int',bas)
    for x in (-7.5,-4.5,-1.5,1.5,4.5,7.5): X0<x<XP and C.poly([(x-.004,0,3.2965),(x+.004,0,3.2965),(x+.004,.505,3.2965),(x-.004,.505,3.2965)],'joint',bas)      # joints des panneaux
    # ------------------------------------------------------------ piliers de porte : habillage clair, pied bleu, poignées noires
    for p in P_:
        for m in (1,-1):
            x=lambda d:p+m*d; Q=[(.862,1.262),(.875,1.232),(.91,1.215),(1.32,1.215),(1.375,1.235),(1.385,1.262)]
            C.grille([[(x(d),y,z) for d,y in Q] for z in (1.55,2.945)],'creme',lambda c,xm=x(1.12):((c[0]-xm)*.6,-1,0))
            F0=[(.862,1.255),(.875,1.150),(.91,1.135),(1.33,1.135),(1.352,1.150),(1.370,1.255)]; F1=[(.862,1.255),(.875,1.220),(.91,1.205),(1.33,1.205),(1.352,1.225),(1.370,1.255)]; vv=lambda c,xm=x(1.12):((c[0]-xm)*.8,-1,.15)
            C.grille([[(x(d),y,z) for d,y in q] for q,z in ((F0,1.10),(F0,1.36),(F1,1.60))],'coque',vv); C.poly([(x(d),y,1.60) for d,y in F1],'coque',haut)
            U.disque((x(.8685)-m*.004,1.200,1.335),(-m,-.12,0),.020,'led_int',10)      # éclairage de seuil : lampe ronde au pied du montant (S034 p. 38, P002)
            for d in (.915,): B.tube([(x(d),1.208,1.71),(x(d),1.165,1.725),(x(d),1.150,1.785),(x(d),1.150,2.72),(x(d),1.165,2.78),(x(d),1.208,2.795)],[.022,.022,.018,.018,.022,.022],'noir_int',6)
            C.poly([(x(d),1.2115,z) for d,z in ((1.03,1.86),(1.21,1.86),(1.21,2.52),(1.03,2.52))],'creme',(0,-1,0))
    H=Lot(); H.ajoute(C); H.miroir(); C=H; B.miroir(); U.miroir(); M.miroir()
    for bx,(c,_,ap) in A.ROUGES[typ].items():
        if ap: x=(ap[0] if abs(ap[0]-bx)>abs(ap[1]-bx) else ap[1]); x+=.14*(1 if x>bx else -1); B.tube([(x,c*y,z) for y,z in ((1.208,1.71),(1.165,1.725),(1.150,1.785),(1.150,2.72),(1.165,2.78),(1.208,2.795))],[.022,.022,.018,.018,.022,.022],'noir_int',6)
    for p in P_:                                                       # poignée d'urgence rouge : un pilier sur deux, en diagonale
        for sy in (1,-1):
            x=p-sy*1.12; C.prisme([(a,sy*1.2115,b) for a,b in rr(x-.055,x+.055,2.26,2.54,.018,3)],(0,-sy*.012,0),'soffite'); C.boite(x-.030,x+.030,sy*1.1995,sy*1.186,2.40,2.51,'rouge')
    # ------------------------------------------------------------ soubassement bleu nuit entre les piliers
    for bx in (-3,3):
        for sy in (1,-1): C.prisme([(bx-1.632,sy*y,z) for y,z in ((1.278,1.10),(1.228,1.10),(1.258,1.385),(1.274,1.400),(1.278,1.400))],(3.264,0,0),'coque',bouts=False)
    for bx in (-3,3):                                                  # témoins bleus du trumeau, vus sur P002 et P003
        for sy in (1,-1): [K.disque((bx+u,sy*(float(E.sec(z))-.101),z),(0,-sy,0),.009,'temoin',6) for u in (-.035,.035) for z in (2.185,2.245)]
    # ------------------------------------------------------------ sièges
    AV_=[(.058,2.205),(.066,2.10),(.092,1.86),(.108,1.68),(.122,1.555),(.150,1.505),(.200,1.490),(.36,1.482),(.50,1.474),(.548,1.462),(.572,1.436),(.566,1.408),(.535,1.396)]      # face avant : dossier puis assise
    CO_=[(0,1.455),(0,2.205),(.010,2.232),(.044,2.232)]+[(u-.002,z-.002) for u,z in AV_[:-4]]+[(.540,1.455),(.558,1.436),(.552,1.412),(.530,1.402),(.20,1.405),(.05,1.43)]
    def coque(W,co,i0,n,v0,v1,joints,k,bouts=True):
        """Coque du contour co entre v0 et v1 ; les n faces à partir de la face i0 (sous le tissu) ne sont gardées que dans les intervalles « joints »."""
        P=lambda i,v:np.array(W(co[i][0],v,co[i][1])); m=len(co); g=np.array([W(*q) for q in ((0,0,0),(1,0,0),(0,0,1))]); eu,ez=g[1]-g[0],g[2]-g[0]
        for i in range(m):
            j=(i+1)%m; d=np.array(co[j])-co[i]; vers=eu*(-d[1])+ez*d[0]      # contour parcouru dans le sens horaire (u, z) : dehors à gauche
            for a,b in (joints if i0<=i<i0+n else [(v0,v1)]): S.poly([P(i,a),P(i,b),P(j,b),P(j,a)],k,vers)
        if bouts: w=np.array(W(0,1,0))-W(0,0,0); [S.poly([P(i,v) for i in range(m)],k,h*w) for v,h in ((v0,-1),(v1,1))]
    def hasard(W,v): p=W(0,v,0); return np.random.default_rng([int(round(abs(c)*1000)) for c in (p[0],p[1],p[1]+2)])      # tissu posé au hasard, mais toujours pareil pour un même siège
    def tissu(W,v0,v1,k,prof=AV_,e=.012):
        """Deux coussins (dossier, assise) cousus au pli, chacun coupé n'importe où dans le tissu (cahier IDFM p. 63)."""
        n=len(prof); cols=[(v0,.0),(v0+.012,1.),(v1-.012,1.),(v1,.0)]; prof=[np.array(p,float) for p in prof]
        def pt(i,v,h):
            d0=prof[i]-prof[max(i-1,0)] if i else prof[1]-prof[0]; d1=prof[min(i+1,n-1)]-prof[i] if i<n-1 else d0; d=d0/np.hypot(*d0)+d1/np.hypot(*d1); d/=np.hypot(*d); a=prof[i]+np.array([-d[1],d[0]])*h; return W(a[0],v,a[1])
        G=[[pt(i,v,e*h*(1 if 0<i<n-1 else .2)) for v,h in cols] for i in range(n)]; o=np.array(W(0,0,0)); l=np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]; pli=next(i for i,p in enumerate(prof) if p[1]<1.52)
        g=hasard(W,(v0+v1)/2); var=int(g.integers(2)); r0=(g.uniform(20,TI.HAU-20-l[pli]*TI.PX),g.uniform(20,TI.HAU-20-(l[-1]-l[pli])*TI.PX)-l[pli]*TI.PX)
        for i in range(n-1):                                           # chaque bande tournée selon la normale du profil : juste aussi sous le bord avant
            d=prof[i+1]-prof[i]; vers=np.array(W(-d[1],0,d[0]))-o; sg=np.sign(np.cross(np.array(W(0,1,0))-o,o-np.array(W(d[0],0,d[1])))@vers); u=lambda j,m:TI.uv(k,var,sg*(cols[m][0]-(v0+v1)/2),r0[i>=pli]+l[j]*TI.PX)      # sg : dessin à l'endroit
            for m in range(3): S.poly([G[i][m],G[i][m+1],G[i+1][m+1],G[i+1][m]],k,vers,[u(i,m),u(i,m+1),u(i+1,m+1),u(i+1,m)])
    def double(bx,o,d,sy,dos):
        W=lambda u,v,z:(bx+o+d*u,sy*v,z); coque(W,CO_,4,len(AV_)-1,.285,1.268,[(.285,.322),(.761,.804),(1.243,1.268)],'coque')
        tissu(W,.318,.765,'s_bleu'); tissu(W,.800,1.247,'s_bleu')
        if dos:                                                        # deux panneaux de tissu au dos des dossiers d'extrémité
            for a,b in ((.345,.735),(.825,1.215)):
                S.prisme([W(0,v,z) for v,z in rr(a-.014,b+.014,1.636,2.184,.03,3)],np.array(W(-.007,0,0))-np.array(W(0,0,0)),'coque'); q=rr(a,b,1.65,2.17,.022,3); P=[W(-.0115,v,z) for v,z in q]; g=hasard(W,a); var=int(g.integers(2)); r0=g.uniform(20,TI.HAU-1100); sg=np.sign(np.cross(np.array(W(0,1,0))-W(0,0,0),(0,0,1))@np.array((-d,0,0)))
                S.poly(P,'s_bleu',(-d,0,0),[TI.uv('s_bleu',var,sg*(v-(a+b)/2),r0+(2.17-z)*TI.PX) for v,z in q])
        a,b=(.02,.34); S.prisme([W(u,1.262,z) for u,z in ((a,1.102),(b-.06,1.102),(b,1.425),(a,1.425))],(0,-sy*.12,0),'coque'); S.prisme([W(a,y,z) for y,z in ((1.142,1.17),(.62,1.408),(1.142,1.408))],(d*.22,0,0),'coque',bouts=True)
    def longi(X,c,k,ks,rouge):
        """Rangée de sièges dos au flanc c ; X : centres."""
        a,b=min(X)-A.PAS/2,max(X)+A.PAS/2; W=lambda u,v,z:(v,c*(A.MUR-.012-u),z); R_=[(u*.96,min(z,1.965) if z>1.9 else z) for u,z in AV_]; R_=[(.030,1.955),(.045,1.88),(.075,1.70),(.095,1.570),(.125,1.512),(.170,1.496),(.33,1.486),(.50,1.478),(.562,1.466),(.588,1.438),(.582,1.408),(.550,1.394)]
        co=[(0,1.40),(0,1.968),(.026,1.968)]+[(u-.002,z-.002) for u,z in R_[:-4]]+[(.555,1.458),(.574,1.438),(.568,1.412),(.545,1.400),(.10,1.375)]
        if not rouge: h=.25; R_=[(u,z+(h*(z-1.50)/.455 if z>1.512 else 0)) for u,z in R_]; co=[(u,z+(h*(z-1.50)/.455 if z>1.512 else 0)) for u,z in co]
        XO=sorted(X); jo=[(a,XO[0]-.228)]+[(p+.228,q-.228) for p,q in zip(XO,XO[1:])]+[(XO[-1]+.228,b)]; coque(W,co,3,len(R_)-1,a,b,jo,k,bouts=not rouge)
        for i,x in enumerate(sorted(X)): tissu(W,x-.232,x+.232,ks,prof=R_)
        if rouge:
            for x,h in ((a,-1),(b,1)):                                 # accoudoirs pleins aux deux bouts
                S.prisme([W(u,x,z) for u,z in ((.02,1.40),(.02,1.80),(.07,1.775),(.12,1.735),(.50,1.655),(.565,1.632),(.582,1.60),(.590,1.44),(.560,1.394))],(h*.055,0,0),k)
            for x in sorted(X)[:-1]: S.tube([W(u,x+A.PAS/2,z) for u,z in ((.09,1.655),(.42,1.650),(.50,1.625),(.535,1.56),(.530,1.49))],[.016,.016,.016,.014,.012],k,6)
        else: S.prisme([W(u,a,z) for u,z in ((.02,1.102),(.44,1.102),(.50,1.40),(.02,1.40))],(b-a,0,0),'coque')
        return a,b
    BR=lambda y0:[(y0,1.44),(y0,1.62),(.735,2.05),(.738,2.36),(.700,2.58),(.625,2.80),(.565,2.96),(.553,3.04),(.575,3.12),(.592,3.236)]
    r=.0205
    for bx,(c,X_,ap) in A.ROUGES[typ].items():
        a,b=longi(X_,c,'rouge','s_rouge',True)
        if ap:                                                         # panneau d'appui rouge et sa poignée blanche
            x0,x1=ap; q=[(1.268,1.385),(1.215,1.385),(1.200,1.42),(1.200,1.90),(1.218,1.955),(1.268,1.968)]; e0=.06*(min(X_)>x0); S.prisme([(x0,c*y,z) for y,z in q],(x1-x0,0,0),'rouge')
            u0,u1=x0+.20,x1-.20; u0,u1=(x0+.10,x1-.28) if min(X_)>x0 else (x0+.28,x1-.10); B.tube([(u0,c*1.200,1.895),(u0+.02,c*1.150,1.895),(u0+.09,c*1.132,1.895),(u1-.09,c*1.132,1.895),(u1-.02,c*1.150,1.895),(u1,c*1.200,1.895)],.0165,'barre',8)
        xb=[a+.02,b-.02] if len(X_)<4 else [a+.02,a+2*A.PAS,b-2*A.PAS,b-.02]
        for x in xb: barre([(x,c*y,z) for y,z in BR(.700)],[.025]*2+[r]*8)
        for u,v in ((xb[0],xb[1]),) if len(xb)==2 else ((xb[0],xb[1]),(xb[2],xb[3])): B.tube([(u,c*.575,2.93),(u+.05,c*.562,2.985),(u+.13,c*.558,3.0),(v-.13,c*.558,3.0),(v-.05,c*.562,2.985),(v,c*.575,2.93)],.0175,'barre',6,bouts=False)
        for o,d in A.BLEUS: double(bx,o,d,-c,abs(o)>1)
        for x in (bx-1.74,bx+1.74):                                    # barre unique au coin de chaque dossier d'extrémité
            B.tube([(x,-c*y,z) for y,z in ((.283,2.19),(.283,2.33))],.0265,'barre',8); barre([(x,-c*y,z) for y,z in ((.283,2.33),(.283,2.50),(.315,2.64),(.42,2.82),(.515,2.95),(.553,3.05),(.575,3.12),(.592,3.236))],r)
        for h in (1,-1): barre([(bx+h*.072,-c*y,z) for y,z in ((.285,1.445),(.245,1.455),(.236,1.50),(.236,2.42))]+[(bx+h*.060,-c*.265,2.56),(bx+h*.030,-c*.355,2.70),(bx+h*.010,-c*.435,2.82)],r)
        barre([(bx,-c*y,z) for y,z in ((.40,2.77),(.515,2.95),(.553,3.05),(.575,3.12),(.592,3.236))],r)
    for h in B_:
        for sy in (1,-1): longi([h*x for x in A.COINS],sy,'coque','s_bleu',False)
    # ------------------------------------------------------------ barre en Y et couronne lumineuse à chaque porte ; barres hautes de part et d'autre
    def oval(x,a,b,z,n=5,ra=.13): return [(x+u,v,z) for u,v in rr(-a,a,-b,b,min(ra,a-.001),n)]
    for p in P_:
        q=[(.060,1.102),(.057,1.13),(.040,1.195),(.026,1.232)]; B.tube([(p,0,z) for _,z in q],[w for w,_ in q],'acier',12); B.tube([(p,0,1.22),(p,0,1.80)],.021,'barre',8)
        for sy in (1,-1): B.tube([(p,sy*y,z) for y,z in ((.004,1.77),(.018,1.90),(.040,2.25),(.066,2.75),(.080,3.02),(.082,3.16))],r,'barre',8)
        ce=lambda c:(c[0]-p,c[1],0); lo=[oval(p,*v) for v in ((.240,.410,3.298),(.255,.425,3.268),(.255,.425,3.240),(.245,.415,3.228),(.215,.345,3.150),(.205,.333,3.138),(.130,.262,3.138),(.120,.252,3.155))]
        for i,(a,b,k,v) in enumerate(zip(lo,lo[1:],('soffite','led_int','led_int','acier_sat','led_int','led_int','joint'),(ce,ce,lambda c:(c[0]-p,c[1],-.4),lambda c:(c[0]-p,c[1],-.5),lambda c:(c[0]-p,c[1],-.6),bas,lambda c:(p-c[0],-c[1],0)))): (U if k=='led_int' else B).grille([a,b],k,v,ferme=True)
        B.poly(lo[-1],'acier_sat',bas)
        for sy in (1,-1):                                              # barre haute de vestibule, vue sur P003 ; longueur estimée
            B.tube([(p-.62,sy*.592,3.236),(p-.62,sy*.572,3.06),(p-.60,sy*.562,2.99),(p-.53,sy*.558,2.965),(p+.53,sy*.558,2.965),(p+.60,sy*.562,2.99),(p+.62,sy*.572,3.06),(p+.62,sy*.592,3.236)],.0155,'barre',8)
    for x in (-3.55,2.45): [ (B.tube([(x+d,.0,3.298),(x+d,.0,3.270)],[.062,.055],'soffite',10),B.tube([(x+d,0,3.270),(x+d,0,3.245),(x+d,0,3.232)],[.040,.034,.012],'ecran',8)) for d in (0,)]      # caméras de plafond : forme vue, position estimée
    # ------------------------------------------------------------ abouts d'intercirculation : armoires claires, cadre noir, bandeau noir
    PA=E.PASSAGE
    for h in B_:
        x=AR+.028 if h<0 else AV-.028; n=(-h,0,0); Y=lambda u:x-h*u
        for sy in (1,-1):
            C.poly([(x,sy*y,z) for y,z in ((.86,1.10),(1.275,1.10),(1.275,3.02),(.86,3.02))],'creme',n)
            C.prisme([(x,sy*y,z) for y,z in rr(.915,1.225,1.80,2.965,.02,3)],(-h*.006,0,0),'creme','joint'); C.disque((Y(.0062),sy*1.17,2.80),n,.010,'acier',8,.003)
            q=[(y,z) for y,z in PA if z<3.2]; o=[(.86,1.10),(.86,1.5),(.86,2.),(.86,2.6),(.86,2.95),(.80,3.045),(.62,3.05),(0,3.05)]      # un point par point de PASSAGE
            C.grille([[(Y(.012),sy*y,z) for y,z in q],[(Y(.012),sy*min(y+.022,.86) if y else 0,min(z+(.022 if z>2.9 else 0),3.05)) for y,z in q]],'joint',n)
            C.grille([[(Y(.012),sy*min(y+.022,.86) if y else 0,min(z+(.022 if z>2.9 else 0),3.05)) for y,z in q],[(Y(.012),sy*a,b) for a,b in o]],'soffite',n)
            C.grille([[(Y(.012),sy*y,z) for y,z in q],[(AR-.001 if h<0 else AV+.001,sy*y,z) for y,z in q]],'joint',lambda c:(0,-c[1],2-c[2]))
        C.poly([(x,-1.275,3.02),(x,1.275,3.02),(x,1.275,3.10),(x,-1.275,3.10)],'creme',n); C.poly([(Y(.012),-.86,3.05),(Y(.012),.86,3.05),(Y(.012),.86,3.095),(Y(.012),-.86,3.095)],'soffite',n)
        C.poly([(Y(.008),-.64,3.095),(Y(.008),.64,3.095),(Y(.008),.505,3.30),(Y(.008),-.505,3.30)],'ecran',n); [C.poly([(Y(.008),sy*a,b) for a,b in ((.505,3.30),(.64,3.095),(.73,3.082),(.648,3.18),(.66,3.235),(.518,3.24))],'creme',n) for sy in (1,-1)]
        for i in range(3): C.boite(Y(.03+.075*i),Y(.075+.075*i),-.80,.80,1.1002,1.108,'acier',sauf='z')
    if typ=='E': poste(E,C,S,B,K)
    objet(C,'int_coque','Interior',angle=30); M.ajoute(K); objet(M,'int_details','Interior',angle=30); objet(S,'int_sieges','Interior',angle=32); objet(B,'int_barres','Interior',angle=62); objet(U,'int_lumieres','Interior',angle=20)
def poste(E,C,S,B,K):
    """Avant : habillage jusqu'au pare-brise, pupitre de conduite manuelle sous son capot fermé (S001 p. 11 ; forme du capot ESTIMÉE, contour d'après P001), banquettes basses latérales (vidéo V005 : ESTIMÉ)."""
    N=E.N; Lot,rr=E.Lot,E.rr; X=7.62; L=Lot(); ZP=2.125                # ZP : dessus du pupitre, juste sous le bas du pare-brise (2,17 m)
    v=N.C['vit']; i0=int(np.argmin(np.abs(v[:,1]-2.195)+9*(v[:,0]<.9))); vit=np.vstack([v[:i0+1:3],[v[i0]],[v[i0][0]-.005,ZP-.06]])
    haut=[(0,3.30),(.505,3.30),(.66,3.232),(.648,3.18),(.80,2.996),(.792,2.964),(1.16,2.945),(1.262,2.945),(1.285,2.5),(1.300,ZP-.06)]
    a=np.array([np.array(p)*(1-t)+np.array(q)*t for p,q in zip(haut,haut[1:]) for t in (0,.5)]+[haut[-1]]); la=N.absc(a); lb=N.absc(vit); b=N.a(vit,la/la[-1]*lb[-1],lb); n=len(a); G=[]
    for t in (0,.10,.35,.70,1): q=a*(1-t)+b*t; e=np.array([N.F(y,z)-.075 for y,z in b]); G.append([(X*(1-t)+e[i]*t,*q[i]) for i in range(n)])
    L.grille(G,'creme',lambda c:(0,-c[1],2.4-c[2]))
    sol=1.10; fx=lambda y,z:float(N.F(y,z))-.085
    # bas : flanc clair, cloison bleue, coque claire bombée du pupitre
    W=lambda z:np.interp(z,[1.1,2.0,3],[1.262,1.300,1.27]); x1=lambda y:7.98-.16*y*y; yb=np.linspace(0,1.292,8)
    L.grille([[(x1(y),y,z) for y in yb] for z in (sol,1.585)],'coque',(-1,0,0)); zf=[1.10,1.4,1.7,ZP-.05]; L.grille([[(x,W(z),z) for z in zf] for x in (X,7.95)],'creme',(0,-1,0))
    pr=[(7.98,1.52),(7.86,1.56),(7.79,1.63),(7.775,1.73),(7.80,1.82),(7.85,1.865)]; k=np.linspace(0,1.285,10); cr=lambda x,y:x-.16*y*y+(.10*max(0,y-.95)/.33 if y>.95 else 0); ym=lambda x:float(np.interp(x,[7.80,8.35],[1.0,.84]))
    L.grille([[(cr(x,y),y,z) for y in np.linspace(0,1.310,10)] for x,z in pr],'capot',lambda c:(-1,0,c[2]-1.70))
    m_=[(W(z),z) for z in (1.10,1.40,1.70,2.0)]+[(1.300,ZP-.06),(1.285,2.5),(1.262,2.94)]; L.grille([[(X+.001,y+e,z) for y,z in m_] for e in (-.004,.05)],'creme',(-1,0,0))      # ferme la marche entre la paroi de la voiture et celle du nez
    # plan de conduite : tablette basse, plan incliné, dessus sous le pare-brise
    pl=[(7.85,1.865),(8.13,1.915),(8.155,1.930),(8.245,2.082),(8.275,2.115),(8.33,ZP)]; pupitre=pl[:4]      # pupitre ouvert de P001
    pl=[(7.85,1.865),(7.872,1.915),(7.925,1.968),(8.01,2.020),(8.13,2.072),(8.275,2.112),(8.33,ZP)]      # capot bombé, du bord avant au dessus
    L.grille([[(cr(x,y),y*ym(x),z) for y in k] for x,z in pl],'capot',(-.4,0,1)); L.grille([[(cr(8.33,y),y*ym(8.33),ZP) for y in k],[(fx(y*.99/1.285,2.15),y*.99/1.285,2.150) for y in k]],'capot',(0,0,1))
    bo=np.array([(cr(x,1.285),1.285*ym(x),z) for x,z in pl]+[(fx(.99,2.15),.99,2.150)]); lo=np.array([g_[-1] for g_ in G]); t=np.linspace(0,1,12); re=lambda P:N.a(P,t*N.absc(P)[-1])
    lo=np.vstack([(X-.01,W(1.865),1.865),lo]); L.grille([re(bo),re(lo)],'capot',(-.3,-1,.3))      # joues entre le pupitre et les parois
    L.miroir(); C.ajoute(L); D=Lot()
    # joint du capot et deux verrous
    q=np.array(pl[:-1]); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]; f=lambda i,y,e=.0035:(cr(q[i,0],abs(y)/ym(q[i,0]))+n[i,0]*e,y,q[i,1]+n[i,1]*e); b=lambda i,k:k*ym(q[i,0])
    for sy in (1,-1): D.grille([[f(i,sy*b(i,k_)) for i in range(len(q))] for k_ in (1.04,1.047)],'joint',(-.4,0,1))
    for sy in (1,-1): i=len(q)-1; c_=np.array(f(i,sy*.36,0)); D.disque(c_+np.array([n[i,0],0,n[i,1]])*.001,(n[i,0],0,n[i,1]),.016,'acier_sat',10,.006)
    # sous le capot, invisible en service : le pupitre de P001, que découvre une caméra passée à travers (premier niveau de détail seulement)
    F_=D; D=Lot(); D.grille([[(cr(x,y),y*ym(x),z) for y in k] for x,z in pupitre],'creme',(-.4,0,1)); D.miroir()
    def plat(x0,z0,x1,z1,y0,y1,k,h=.006,r=.02,cadre=None):             # plaque posée sur un plan incliné du pupitre
        d=np.array([x1-x0,z1-z0]); l=np.linalg.norm(d); n=np.array([-d[1],d[0]])/l; f=lambda y,t,e:(cr(x0+d[0]*t/l,abs(y)/ym(x0+d[0]*t/l))+n[0]*e,y,z0+d[1]*t/l+n[1]*e); c=.022; Y=[y0,y0+c,*np.linspace(y0+c,y1-c,5)[1:-1],y1-c,y1]; T=[(.02+c*(i in (0,len(Y)-1)),l-.02-c*(i in (0,len(Y)-1))) for i in range(len(Y))]; y1-y0>.05 and D.grille([[f(y,t[j],h) for y,t in zip(Y,T)] for j in (0,1)],k,(n[0],0,n[1])); return f,l,None
    bas_=(7.85,1.865,8.13,1.915); inc=(8.155,1.930,8.245,2.082)
    for y0,y1 in ((.05,.62),(-.62,-.08)): plat(*bas_,y0,y1,'ecran')
    for y0,y1 in ((.20,.62),(-.62,-.20)): plat(*inc,y0,y1,'ecran')
    for sy in (1,-1): plat(*inc,*sorted((sy*.67,sy*.86)),'ecran')
    plat(*inc,-.165,.165,'ecran',.008); plat(8.168,1.952,8.232,2.060,-.125,.125,'ecran_on',.013)
    f,l,_=plat(*bas_,-.0,.0001,'ecran',0); pt=lambda y,t,e:np.array(f(y,l*t,e)); no=pt(0,.5,1)-pt(0,.5,0)
    for y,t,k,q in ((.42,.30,'rouge',.022),(.20,.30,'coque',.012),(.13,.30,'coque',.012),(.28,.30,'barre',.012),(.13,.62,'laiton',.012),(.20,.62,'barre',.012),(-.16,.40,'joint',.022),(-.16,.75,'chrome',.012)): D.disque(pt(y,t,.006),no,q,k,8,.014 if k!='rouge' else .03)
    D.tube([pt(.56,.70,.030),pt(.50,.70,.045),pt(.38,.70,.045),pt(.32,.70,.030)],[.024,.017,.017,.026],'joint',6); D.boite(*[v for v in (pt(.56,.6,0)[0],pt(.56,.8,0)[0])],.31,.57,1.885,1.920,'cvc')      # combiné
    D.tube([pt(-.42,.45,.0),pt(-.42,.45,.045),pt(-.42,.45,.052)],[.016,.014,.014],'joint',6); D.tube([pt(-.40,.45,.052),pt(-.54,.45,.052)],.017,'joint',8)      # manipulateur
    g_,l2,_=plat(*inc,-.0,.0001,'ecran',0); p2=lambda y,t,e:np.array(g_(y,l2*t,e)); n2=p2(0,.5,1)-p2(0,.5,0)
    for y in (-.28,-.38): D.disque(p2(y,.62,.007),n2,.032,'chrome',12,.004); D.disque(p2(y,.62,.0145),n2,.026,'joint',12)
    for y,t,k in ((-.27,.25,'bleu'),(-.35,.25,'laiton'),(-.48,.75,'laiton'),(-.50,.50,'feu_rouge'),(-.43,.25,'joint'),(-.52,.25,'joint'),(.33,.25,'barre'),(.42,.25,'joint'),(.54,.70,'joint')): D.disque(p2(y,t,.0065),n2,.011,k,8,.008)
    E.objet(D,'int_pupitre','Interior',angle=30); D=F_
    D.tube([(cr(7.735,y),y,1.80) for y in np.linspace(-1.08,1.08,11)],.021,'joint',8); [D.tube([(cr(7.735,sy*1.02),sy*1.02,1.80),(cr(7.80,sy*1.02),sy*1.02,1.765)],.014,'joint',6) for sy in (1,-1)]      # main courante noire devant le pupitre
    K.ajoute(D)
    for sy in (1,-1):                                                  # banquettes basses
        S.prisme([(7.03,sy*y,z) for y,z in ((1.262,1.102),(.93,1.102),(.86,1.45),(1.262,1.45))],(.74,0,0),'coque'); q=[(1.258,1.4545),(.862,1.4545),(.852,1.475),(.870,1.492),(1.235,1.498),(1.258,1.490)]; S.prisme([(7.045,sy*y,z) for y,z in q],(.71,0,0),'s_bleu')      # tissu posé à plat, face par face
