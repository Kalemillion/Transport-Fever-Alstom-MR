"""Intérieur détaillé des voitures MRV (ligne 18). Appelé par modele_mrv.py.
Cotes relevées sur P011, P012 et P013 (caméras calées), complétées par I-19 et I-20 pour l'avant ; statut de chaque partie dans docs/modele/interieurs_MRV.md. Demi-coupe : (y, z), y > 0."""
import math, os, numpy as np, amenagement_mrv as A, tissu_idfm as TI, sol_idfm as SI
PASSAGE=[(.66,1.10),(.66,1.50),(.735,1.58),(.81,1.66),(.81,2.90),(.695,3.005),(.58,3.11),(0,3.11)]      # ouverture d'intercirculation (P012), huit points : modele_mrv.py s'en sert pour les abouts et le raccord
SO=1.10; ZF=3.24                                                       # sol, plafond
PLAF=[(0,ZF),(.430,ZF),(.436,3.264),(.592,3.250),(.600,3.226),(.628,3.212),(.790,3.052),(.797,3.030),(.825,3.020),(1.150,3.015)]
def monter(E):
    """Voiture en cours : E.g['type'] 'E' motrice, 'I' remorque."""
    Lot,objet,rr,fl,panneau=E.Lot,E.objet,E.rr,E.fl,E.panneau; t='E' if E.g['type']=='E' else 'R'; AR,AV=E.AR,E.AV; P_=E.g['portes']; X0=AR+.03; X1=6.95 if t=='E' else AV-.03; TB=A.TRAVEE; BOUTS=(-1,) if t=='E' else (-1,1); yw=lambda z:float(E.sec(z))-.097
    for a in (('coque','#C3C5C7',.3,0,1,0,.5),*((k,TI.moyenne(k),.95) for k in TI.COL),('rouge','#B0182C',.22,0,1,0,.6),('plafond','#A9A8A6',.4,.2),('soffite','#C9C4C0',.25,0,1,0,.4),('ecran','#0B0C0F',.12,0,1,0,.6),('ecran_on','#B9D3E2',.3),('orange','#F2701D',.4),('temoin','#3A5BFF',.3),('creme','#E2DAD3',.3,0,1,0,.4),('capot','#CDC5BE',.3,0,1,0,.4),('seuil','#ECC920',.7),('symbole','#D2D3D1',.7),('sol_clair',TI.moyenne('sol_clair'),.7),('sol_fonce',TI.moyenne('sol_fonce'),.7),('anthra','#54575D',.45,0,1,0,.3)):
        E.M(*a)
        if a[0] in TI.DESSIN:                                             # tissu IDFM : dessin de tissu_idfm.py
            import bpy
            T=E.MD[a[0]].node_tree; i=T.nodes.new('ShaderNodeTexImage'); u=T.nodes.new('ShaderNodeUVMap'); u.uv_map='tissu'; i.image=bpy.data.images.load(os.path.normpath(os.path.join(E.OUT,'textures',TI.nom('mrv')+'.png')),check_existing=True); T.links.new(u.outputs[0],i.inputs[0]); T.links.new(i.outputs[0],T.nodes['Principled BSDF'].inputs['Base Color'])
    haut,bas=(0,0,1),(0,0,-1); dans=lambda c:(0,-c[1],2.2-c[2]); C,S,B,U,K=(Lot() for _ in range(5))      # coque, sièges, barres, lumières, détails vus de près seulement
    def barre(P,r,k='barre',n=8,bouts=True,pas=3):
        """Tube le long d'une courbe lisse passant par les points P."""
        P=[np.array(p,float) for p in P]; r=list(r) if hasattr(r,'__len__') else [r]*len(P); Q=[2*P[0]-P[1],*P,2*P[-1]-P[-2]]; o=[];q=[]
        for i in range(1,len(Q)-2):
            a,b,c,d=Q[i-1:i+3]; l=np.linalg.norm(c-b); m0=(c-a)/max(np.linalg.norm(c-a),1e-9)*l; m1=(d-b)/max(np.linalg.norm(d-b),1e-9)*l
            for u in np.arange(pas)/pas: o.append((2*u**3-3*u*u+1)*b+(u**3-2*u*u+u)*m0+(3*u*u-2*u**3)*c+(u**3-u*u)*m1); q.append(r[i-1]+(r[i]-r[i-1])*u)
        B.tube([*o,P[-1]],[*q,r[-1]],k,n,bouts)
    def anneau(L,c,u,v,a,b,r,k,n=7,m=6):
        """Boucle ovale : centre c, demi-axes a selon u et b selon v (le plus long), tube de rayon r."""
        c,u,v=(np.array(q,float) for q in (c,u,v)); w=np.cross(u,v); P=[(a*math.cos(q),(b-a)*sg+a*math.sin(q)) for sg,q0 in ((1,0),(-1,math.pi)) for q in np.linspace(q0,q0+math.pi,m+1)]; R=[]
        for x,y in P: d=np.array([x,y-(b-a)*np.sign(y)]); d/=np.linalg.norm(d); d=u*d[0]+v*d[1]; o=c+u*x+v*y; R.append([o+r*(math.cos(q)*d+math.sin(q)*w) for q in np.linspace(0,2*math.pi,n,endpoint=False)])
        ce=[c+u*x+v*y for x,y in P]
        for i in range(len(P)):
            j=(i+1)%len(P); m_=(ce[i]+ce[j])/2; ax=ce[j]-ce[i]
            for q in range(n): L.poly([R[i][q],R[i][(q+1)%n],R[j][(q+1)%n],R[j][q]],k,lambda x,m_=m_,ax=ax:(x-m_)-ax*np.dot(x-m_,ax)/np.dot(ax,ax))
    # ------------------------------------------------------------ doublage du flanc, une moitié puis l'autre
    tb=[(a+.0315,b-.0315,c+.0315,d-.0315,r-.022) for a,b,c,d,r in E.VI]; W=Lot(); xs=[X0,*[p+m*.862 for p in P_ for m in (-1,1)],X1]
    for a,b in zip(xs[::2],xs[1::2]):
        panneau(W,1,a,b,1.10,2.010,e=-.097,mat='creme',bord=0,vers=-1); panneau(W,1,a,b,2.010,3.018,[q for q in tb if a<q[0] and q[1]<b],e=-.097,mat='creme',bord=0,vers=-1)
        W.prisme([(a,*p) for p in ((yw(1.38)+.004,1.10),(yw(1.38)-.022,1.10),(yw(1.38)-.022,1.372),(yw(1.38)+.004,1.384))],(b-a,0,0),'anthra',bouts=False)      # plinthe gris foncé
        y=yw(2.03); W.prisme([(a,*p) for p in ((y+.006,1.990),(y-.026,1.996),(y-.034,2.012),(y-.026,2.030),(y+.006,2.038))],(b-a,0,0),'creme',bouts=False)      # appui de fenêtre arrondi
    # ------------------------------------------------------------ plafond : panneau gris, bandeau lumineux, bandeau noir, soffite
    for (p,q),k in zip(zip(PLAF,PLAF[1:]),('plafond','joint','led_int','barre','barre','ecran','barre','barre','soffite')): (U if k=='led_int' else W).poly([(X0,*p),(X1,*p),(X1,*q),(X0,*q)],k,dans if k!='joint' else (0,1,0))
    W.poly([(X0,1.150,3.015),(X1,1.150,3.015),(X1,1.150,3.100),(X0,1.150,3.100)],'noir',(0,1,0))      # dos du soffite, vu du dehors
    for x in (-5.75,-3.45,-1.15,1.15,3.45,5.75): W.poly([(x-.004,0,ZF-.0035),(x+.004,0,ZF-.0035),(x+.004,.43,ZF-.0035),(x-.004,.43,ZF-.0035)],'joint',bas)      # joints des panneaux
    for x in (-5.75,-4.6,-3.45,-2.3,-1.15,0,1.15,2.3,3.45,4.6,5.75): W.poly([(x-.003,.632,3.2045),(x+.003,.632,3.2045),(x+.003,.788,3.0505),(x-.003,.788,3.0505)],'barre',dans)      # joints du bandeau noir
    for p in (-TB,TB):
        for x in (-.72,-.24,.24,.72): U.poly([(p+x-.050,.925,3.0145),(p+x+.050,.925,3.0145),(p+x+.050,.965,3.0137),(p+x-.050,.965,3.0137)],'led_int',bas)      # spots du soffite
    for p in P_:
        U.poly([(x,y,3.0135) for x,y in rr(p-.205,p+.205,.915,.962,.022,3)],'orange',bas); [K.disque((p+m*1.02,1.02,3.0125),bas,.014,'acier',7,.004) for m in (1,-1)]
        h=.862; W.poly([(p-h,yw(1.1)-.09,SO+.0080),(p+h,yw(1.1)-.09,SO+.0080),(p+h,1.170,SO+.0110),(p-h,1.170,SO+.0110)],'seuil',haut); [W.poly([(p-h,y,SO+.0150),(p+h,y,SO+.0150),(p+h,y+.013,SO+.0150),(p-h,y+.013,SO+.0150)],'joint',haut) for y in (1.035,1.062,1.089,1.116,1.143)]      # seuil rainuré
        for m in (1,-1):                                               # montant de porte : habillage clair, pied gris foncé, éclairage de seuil
            x=lambda d:p+m*d; Q=[(.862,1.160),(.870,1.118),(.905,1.100),(1.330,1.100),(1.385,1.112),(1.400,1.168)]; vv=lambda c,xm=x(1.13):((c[0]-xm)*.6,-1,.12)
            W.grille([[(x(d),y,z) for d,y in Q] for z in (1.60,3.017)],'creme',vv); F0=[(.862,1.140),(.880,1.030),(.915,1.012),(1.300,1.012),(1.335,1.030),(1.350,1.140)]; F1=[(.862,1.145),(.873,1.112),(.905,1.092),(1.330,1.092),(1.362,1.106),(1.375,1.145)]
            W.grille([[(x(d),y,z) for d,y in q] for q,z in ((F0,SO),(F0,1.33),(F1,1.605))],'anthra',vv); W.poly([(x(d),y,1.605) for d,y in F1],'anthra',haut); U.disque((x(.868)-m*.004,1.085,1.40),(-m,-.12,0),.018,'led_int',9)
    # ------------------------------------------------------------ poignées noires des montants et boîtiers de secours
    def poignee(x,z0,z1,y=1.104,L=B): L.tube([(x,y,z0),(x,y-.055,z0+.004),(x,y-.068,z0+.05),(x,y-.068,z1-.05),(x,y-.055,z1-.004),(x,y,z1)],[.026,.024,.019,.019,.024,.026],'noir_int',7)
    for p in P_:
        for m in (1,-1): court=abs(p+m*1.2)>5; poignee(p+m*.905,2.10 if court else 1.67,2.76 if court else 2.80)
    for L in (W,U,B): L.miroir()
    for (h,s),mod in A.MODULES[t].items():
        if mod=='appui': [B.tube([(x,s*y,z) for y,z in ((1.125,1.67),(1.070,1.674),(1.057,1.72),(1.057,2.75),(1.070,2.796),(1.125,2.80))],[.026,.024,.019,.019,.024,.026],'noir_int',7) for x in (h*TB-1.13,h*TB+1.13)]      # seconde poignée, côté baie (P013)
    K.miroir(); C.ajoute(W)
    for (h,s),mod in A.MODULES[t].items():
        for p in ((4.6*h,) if mod in ('double','seul') else (4.6*h,0)):      # un montant par travée côté porte d'extrémité, deux pour la place fauteuil et les appuis (P011, P013, P014, I-19)
            x=p+(1 if h*TB>p else -1)*1.035; q=lambda a,b,c,d,e:[(u,s*e,v) for u,v in rr(a,b,c,d,.02,3)]; dy=lambda e:(0,-s*e,0)
            C.prisme(q(x-.090,x+.090,2.335,2.705,1.102),dy(.020),'soffite'); C.boite(x-.034,x+.034,s*1.0815,s*1.072,2.485,2.610,'rouge'); C.prisme(q(x-.085,x+.085,1.850,2.270,1.102),dy(.020),'soffite'); K.disque((x,s*1.0815,2.405),(0,-s,0),.017,'chrome',10,.004); K.boite(x-.030,x+.030,s*1.0815,s*1.0785,2.045,2.105,'temoin'); K.disque((x+.035,s*1.0815,1.965),(0,-s,0),.013,'orange',8,.006); [K.boite(x-.035,x+.015,s*1.0815,s*1.0785,z,z+.007,'joint') for z in (1.93,1.95,1.97,2.16,2.18,2.20)]
    # ------------------------------------------------------------ sol gris clair, tapis foncés sous les sièges
    xe=X1+.3*(t=='E'); SI.pose(S,'sol_clair',[(X0-.03,-1.13),(xe,-1.13),(xe,1.13),(X0-.03,1.13)],SO)
    for (h,s),mod in A.MODULES[t].items(): SI.zone(S,h*TB-1.25,h*TB+1.25,dict(double=.06,seul=.55,ufr=.355,appui=.60)[mod],1.12,s,SO)
    for h,s,*_ in A.bancs(t): x0,x1=5.47,(-X0 if h<0 else X1 if t=='R' else 6.495); SI.zone(S,*sorted((h*x0,h*x1)),.34,1.12,s,SO,(1,0) if h>0 else (0,1))
    # ------------------------------------------------------------ sièges transversaux
    AV_=[(.044,2.190),(.045,2.02),(.050,1.84),(.062,1.70),(.086,1.605),(.130,1.560),(.200,1.546),(.340,1.540),(.490,1.534),(.535,1.522)]      # face avant : dossier puis assise ; u depuis le milieu du dossier
    CO_=[(-.046,1.44),(-.046,2.195),(-.030,2.232),(.026,2.234),(.040,2.212)]+[(u-.002,z-.002) for u,z in AV_[:-1]]+[(.548,1.522),(.566,1.500),(.560,1.472),(.535,1.462),(.200,1.470),(.115,1.490),(.060,1.440)]
    def coque(W,co,i0,n,v0,v1,joints,k,bouts=True):
        """Coque du contour co entre v0 et v1 ; les n faces à partir de la face i0 (sous le tissu) ne sont gardées que dans les intervalles « joints »."""
        P=lambda i,v:np.array(W(co[i][0],v,co[i][1])); m=len(co); g=np.array([W(*q) for q in ((0,0,0),(1,0,0),(0,0,1))]); eu,ez=g[1]-g[0],g[2]-g[0]
        for i in range(m):
            j=(i+1)%m; d=np.array(co[j])-co[i]; vers=eu*(-d[1])+ez*d[0]      # contour parcouru dans le sens horaire (u, z) : dehors à gauche
            for a,b in (joints if i0<=i<i0+n else [(v0,v1)]): S.poly([P(i,a),P(i,b),P(j,b),P(j,a)],k,vers)
        if bouts: w=np.array(W(0,1,0))-W(0,0,0); [S.poly([P(i,v) for i in range(m)],k,h*w) for v,h in ((v0,-1),(v1,1))]
    def hasard(W,v): p=W(0,v,0); return np.random.default_rng([int(round(abs(c)*1000)) for c in (p[0],p[1],p[1]+2)])
    def tissu(W,v0,v1,k,prof=AV_,e=.012,zp=1.58):
        """Deux coussins (dossier, assise) cousus au pli, chacun coupé n'importe où dans le tissu (cahier IDFM p. 63)."""
        n=len(prof); cols=[(v0,.0),(v0+.012,1.),(v1-.012,1.),(v1,.0)]; prof=[np.array(p,float) for p in prof]
        def pt(i,v,h):
            d0=prof[i]-prof[max(i-1,0)] if i else prof[1]-prof[0]; d1=prof[min(i+1,n-1)]-prof[i] if i<n-1 else d0; d=d0/np.hypot(*d0)+d1/np.hypot(*d1); d/=np.hypot(*d); a=prof[i]+np.array([-d[1],d[0]])*h; return W(a[0],v,a[1])
        G=[[pt(i,v,e*h*(1 if 0<i<n-1 else .2 if i==0 else .6)) for v,h in cols] for i in range(n)]; o=np.array(W(0,0,0)); l=np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]; pli=next((i for i,p in enumerate(prof) if p[1]<zp),n-1)
        g=hasard(W,(v0+v1)/2); r0=(g.uniform(20,TI.HAU-20-l[pli]*TI.PX),g.uniform(20,TI.HAU-20-(l[-1]-l[pli])*TI.PX)-l[pli]*TI.PX)
        for i in range(n-1):
            d=prof[i+1]-prof[i]; vers=np.array(W(-d[1],0,d[0]))-o; sg=np.sign(np.cross(np.array(W(0,1,0))-o,o-np.array(W(d[0],0,d[1])))@vers); u=lambda j,m:TI.uv(k,0,sg*(cols[m][0]-(v0+v1)/2),r0[i>=pli]+l[j]*TI.PX)
            for m in range(3): S.poly([G[i][m],G[i][m+1],G[i+1][m+1],G[i+1][m]],k,vers,[u(i,m),u(i,m+1),u(i+1,m+1),u(i+1,m)])
            if i==n-2: [S.poly([G[-1][m],G[-1][m+1],pt(n-1,cols[m+1][0],-.003),pt(n-1,cols[m][0],-.003)],k,np.array(W(1,0,-.3))-o,[u(n-1,m),u(n-1,m+1),u(n-1,m+1),u(n-1,m)]) for m in range(3)]      # chant avant du coussin
    def face(W,u,v0,v1,z0,z1,k,sens,r=.018):
        """Panneau de tissu plat, à la distance u du dossier, tourné vers sens*u."""
        q=rr(v0,v1,z0,z1,r,3); o=np.array(W(0,0,0)); n=(np.array(W(1,0,0))-o)*sens; g=hasard(W,(v0+v1)/2); r0=g.uniform(20,TI.HAU-1700); sg=np.sign(np.cross(np.array(W(0,1,0))-o,(0,0,1))@n); S.poly([W(u,v,z) for v,z in q],k,n,[TI.uv(k,0,sg*(v-(v0+v1)/2),r0+(z1-z)*TI.PX) for v,z in q])
    STR=[(-.050,1.425),(-.105,1.405),(-.160,1.425),(-.170,1.47),(-.168,1.655),(-.050,1.655)]; COU=[(-.052,1.657),(-.176,1.657),(-.186,1.70),(-.182,1.775),(-.160,1.812),(-.120,1.822),(-.056,1.800)]      # strapontin replié : coque, puis coussin prune qui la coiffe (P011)
    def siege(xc,d,s,Y,ks,v0,v1):
        """Une rangée adossée en xc, assise vers d ; Y : centres, ks : tissus intérieurs ; dos bleu et strapontins vers l'extérieur."""
        W=lambda u,v,z:(xc+d*u,s*v,z); la=.205; jo=[(v0,Y[0]-la+.004)]+[(a+la-.004,b-la+.004) for a,b in zip(Y,Y[1:])]+[(Y[-1]+la-.004,v1)]; coque(W,CO_,5,len(AV_)-2,v0,v1,jo,'coque')
        for y,k in zip(Y,ks):
            tissu(W,y-la,y+la,k); face(W,-.0500,y-la,y+la,1.47,2.180,'s_bleu',-1)
            S.prisme([W(u,y-.200,z) for u,z in STR],np.array(W(0,y+.200,0))-W(0,y-.200,0),'coque'); S.prisme([W(u,y-.203,z) for u,z in COU],np.array(W(0,y+.203,0))-W(0,y-.203,0),'s_prune'); [S.prisme([W(u,v,z) for u,z in ((-.052,1.44),(-.165,1.44),(-.165,1.70),(-.120,1.79),(-.052,1.79))],np.array(W(0,v+w,0))-W(0,v,0),'coque') for v,w in ((y-.216,.012),(y+.204,.012))]
        [S.poly([W(u,v,z) for u,z in ((-.024,1.462),(-.021,1.80),(-.004,2.06),(.018,1.98),(.026,1.80),(.040,1.67),(.066,1.572),(.105,1.520),(.150,1.500),(.060,1.462))],'anthra',(0,h_*s,0)) for v,h_ in ((v0-.0015,-1),(v1+.0015,1))]      # remplissage foncé, vu de côté entre les deux coques (P011)
        S.prisme([W(u,v0+.022,z) for u,z in ((-.040,1.385),(-.040,1.60),(.030,1.60),(.105,1.485),(.260,1.468),(.290,1.42),(.260,1.385))],np.array(W(0,v1-.01,0))-W(0,v0+.022,0),'anthra')      # traverse et remplissage foncé entre les deux coques
        S.prisme([W(-.02,v,z) for v,z in ((1.13,1.20),(1.13,1.390),(v1-(.62 if v0<.5 else .33),1.390),(1.02,1.20))],np.array(W(.24,0,0))-W(-.02,0,0),'anthra')      # console foncée en porte-à-faux
    for (h,s),mod in A.MODULES[t].items():
        cx=h*TB
        if mod in ('double','seul'):
            Y=A.Y_DOUBLE if mod=='double' else A.Y_SEUL; v0,v1=(.165,1.128) if mod=='double' else (.690,1.150)
            for d in (1,-1):
                xc=cx-d*A.DOS; siege(xc,d,s,Y,[A.COULOIR[t],'s_bleu'] if mod=='double' else ['s_rouge'],v0,v1)
                if mod=='double':                                      # barre blanche du coin couloir jusqu'au bord du bandeau lumineux
                    B.tube([(xc,s*y,z) for y,z in ((.190,2.222),(.190,2.30),(.186,2.375))],[.030,.028,.026],'noir_int',9); barre([(xc,s*y,z) for y,z in ((.186,2.372),(.184,2.52),(.196,2.68),(.262,2.86),(.365,3.02),(.415,3.12),(.424,3.236))],.0215,bouts=False)
                else: B.prisme([(xc+a,s*b,2.200) for a,b in rr(-.050,.050,.684,.728,.012,2)],(0,0,.075),'noir_int'); anneau(B,(xc,s*.708,2.462),(1,0,0),(0,0,1),.052,.190,.0165,'noir_int')      # boucle noire au-dessus du dossier
            if mod=='seul': y=yw(1.75); B.tube([(cx+h*u,s*(y-w),z) for u,w,z in ((.330,.002,1.782),(.322,.055,1.786),(.24,.068,1.808),(.12,.068,1.822),(-.04,.068,1.805),(-.22,.068,1.745),(-.34,.066,1.722),(-.385,.004,1.720))],[.020,.017,.017,.017,.018,.019,.019,.022],'noir_int',7)      # accoudoir au mur
        if mod=='appui':
            y=lambda z,e:s*(yw(z)-e)
            for d in (1,-1):
                a,b=sorted((cx+d*.225,cx+d*1.085)); C.prisme([(u,y(1.77,.002),z) for u,z in rr(a,b,1.545,2.010,.05,3)],(0,-s*.050,0),'capot'); q=rr(a+.045,b-.045,1.735,1.985,.045,4); g=np.random.default_rng([int(abs(a)*1000),int(b*100+2000)]); r0=g.uniform(20,TI.HAU-1700); S.prisme([(u,y(1.77,.0525),z) for u,z in q],(0,-s*.009,0),'s_vert'); S.poly([(u,y(1.77,.065),z) for u,z in q],'s_vert',(0,-s,0),[TI.uv('s_vert',0,(1.985-z)*1.0-.12,r0+(u-a)*TI.PX) for u,z in q])
            co=[(.0,2.015),(.05,2.020),(.38,2.030),(.42,2.012),(.432,1.96),(.420,1.86),(.375,1.76),(.27,1.68),(.12,1.61),(.0,1.555)]; C.grille([[(cx+u,s*(yw(1.8)-v*w),z-(1-w)*.25*(z>1.95)) for v,z in co] for u,w in ((-.205,.86),(-.195,.94),(-.165,1),(.165,1),(.195,.94),(.205,.86))],'capot',lambda c:((c[0]-cx)*.1,-s*.4,(c[2]-1.84)*2.5)); [C.poly([(cx+u*.205,s*(yw(1.8)-v*.86),z-.035*(z>1.95)) for v,z in co],'capot',(u,0,0)) for u in (1,-1)]
            yb=yw(1.8)-.372; B.tube([(cx,s*yb,2.022),(cx,s*yb,2.10),(cx,s*yb,2.145)],[.030,.028,.026],'noir_int',9); barre([(cx,s*v,z) for v,z in ((yb,2.142),(yb+.001,2.40),(yb+.012,2.56),(yb+.075,2.72),(yb+.165,2.84),(yb+.205,2.93),(yb+.212,3.017))],.0205,bouts=False)
        if mod=='ufr':
            y0=yw(1.7); xa,xb=cx-.92,cx+.205; PR=[(0,1.435),(.050,1.435),(.052,1.80),(.034,1.86),(.036,1.92),(.075,1.965),(.080,1.995),(.055,2.018),(0,2.018)]; C.grille([[(x,s*(y0-v),z) for v,z in PR] for x in (xa,xb+.02)],'rouge',lambda c:(0,-s,.3 if c[2]>1.98 else -.6 if 1.87<c[2]<1.97 else 0)); C.poly([(xa,s*(y0-v),z) for v,z in PR],'rouge',(-1,0,0))      # panneau rouge à dessus galbé (P014)
            B.tube([(x,s*(y0-v),z) for x,v,z in ((xa+.03,.050,1.962),(xa+.05,.115,1.964),(xa+.11,.130,1.955),(xa+.22,.130,1.900),(xa+.31,.130,1.850),(xa+.39,.130,1.846),(xb-.38,.130,1.893),(xb-.30,.122,1.903),(xb-.27,.055,1.905))],[.027,.025,.0215,.0215,.0215,.0215,.0215,.024,.026],'barre',8)
            jo=[(.0,1.435),(.0,2.030),(.055,2.030),(.095,1.92),(.140,1.76),(.200,1.690),(.440,1.672),(.462,1.655),(.466,1.480),(.440,1.450)]; C.prisme([(xb,s*(y0-v),z) for v,z in jo],(.052,0,0),'rouge')      # joue entre la place fauteuil et les sièges
            X=[cx+q for q in A.X_UFR]; a,b=xb+.052,X[-1]+.245; W=lambda u,v,z:(v,s*(y0-u),z); PL=[(.050,1.985),(.062,1.85),(.085,1.71),(.115,1.610),(.160,1.565),(.230,1.550),(.350,1.543),(.440,1.537),(.480,1.526)]; cl=[(0,1.43),(0,2.0),(.030,2.004)]+[(u-.002,z-.002) for u,z in PL]+[(.500,1.515),(.516,1.492),(.505,1.462),(.470,1.455),(.10,1.435)]
            coque(W,cl,3,len(PL)-1,a,b,[(a,X[0]-.215),(X[0]+.215,X[1]-.215),(X[1]+.215,b)],'coque'); [tissu(W,x-.218,x+.218,'s_bleu',prof=PL) for x in X]; S.prisme([W(u,a+.05,z) for u,z in ((.0,1.24),(.20,1.24),(.39,1.35),(.42,1.450),(.0,1.450))],(b-a-.10,0,0),'anthra')
            yo=y0-.425; xo=xb+.026; B.tube([(xo,s*yo,1.665),(xo,s*yo,1.74),(xo,s*yo,1.775)],[.028,.027,.025],'noir_int',9); B.tube([(xo,s*yo,1.772),(xo,s*yo,1.835)],.0205,'barre',8); anneau(B,(xo,s*yo,2.03),(.76,-s*.65,0),(0,0,1),.068,.205,.0205,'barre',8,6); barre([(xo,s*v,z) for v,z in ((yo,2.225),(yo+.001,2.44),(yo+.012,2.60),(yo+.075,2.76),(yo+.165,2.87),(yo+.205,2.95),(yo+.212,3.017))],.0205,bouts=False)
            SI.symbole(K,1.86,s,1.040-.300,SO)      # au droit de l'appui rouge, à 300 mm (cahier sol p. 20)
    # ------------------------------------------------------------ bancs d'about
    for h,s,k,X,(a,b),xm in A.bancs(t):
        x0=5.545; x1=-X0 if h<0 else X1 if t=='R' else 6.494; y0=yw(1.75); W=lambda u,v,z:(h*v,s*(y0-u),z); lar=.470; m=.16
        re=lambda e:[(x0+e,.0),(x0+e,lar-m)]+[(x0+m-(m-e)*math.cos(q),lar-m+(m-e)*math.sin(q)) for q in np.linspace(0,math.pi/2,5)[1:]]+[(x1,lar-e),(x1,.0)]      # contour vu de dessus, coin arrondi côté porte
        niv=lambda e,z:[W(v,x,z) for x,v in re(e)]; mur=lambda c:((c[0]-h*(x0+x1)/2)*(1 if abs(c[0])<x0+m else .001),-s,0)
        S.grille([niv(.03,SO),niv(.03,1.450)],'anthra',mur); S.grille([niv(.03,1.450),niv(.004,1.462),niv(0,1.480),niv(.003,1.512),niv(.014,1.524)],'capot',mur); S.poly(niv(.014,1.524),'capot',haut)
        S.grille([niv(.040,1.524),niv(.046,1.540)],k,mur); P=[W(v,x,1.540) for x,v in re(.046)]; g=np.random.default_rng([int(x1*1000),int(s+2),int(h+2)]); r0=g.uniform(100,TI.HAU-2900); S.poly(P,k,haut,[TI.uv(k,0,(abs(p[1])-y0+.235)*1.0,r0+(abs(p[0])-x0)*TI.PX) for p in P])
        S.prisme([W(u,x0,z) for u,z in ((0,1.52),(.095,1.52),(.088,1.60),(.072,1.99),(0,2.0))],(h*(x1-x0),0,0),'capot'); q=rr(a,b,1.585,1.965,.075,5); f=lambda v,z,e:W(.094-.022*(z-1.52)/.47+e,v,z); r1=g.uniform(100,TI.HAU-2900)
        Q=[f(v,z,.0) for v,z in q]; Q2=[f(a+.012+(v-a)*(b-a-.024)/(b-a),1.597+(z-1.585)*.356/.38,.030) for v,z in q]; S.grille([Q,Q2],k,lambda c:(c[0]-h*(a+b)/2,-s*.3,(c[2]-1.775)*2),ferme=True); S.poly(Q2,k,(0,-s,0),[TI.uv(k,0,1.775-p[2],r1+(abs(p[0])-a)*TI.PX) for p in Q2])
        B.boite(h*xm-.012,h*xm+.012,s*(y0-.30),s*(y0-.24),1.540,1.560,'noir_int'); anneau(B,W(.27,xm,1.600),(0,0,1),(0,1,0),.040,.125,.0125,'noir_int')      # accoudoir annulaire entre les deux places
        yb=y0-lar-.028; pied=(h*(x0+.17),s*(yb+.045),1.50)
        barre([pied,(h*(x0+.17),s*(yb+.004),1.488),(h*(x0+.17),s*(yb-.004),1.53)]+[(h*(x0+.17),s*v,z) for v,z in ((yb-.004,1.80),(yb-.004,2.30),(yb+.010,2.44),(yb+.085,2.62),(yb+.21,2.76),(yb+.33,2.86),(yb+.375,2.95),(yb+.378,3.017))],[.026]+[.0205]*10)
    # ------------------------------------------------------------ barres centrales et suspentes
    def suspente(x0,x1,s): B.tube([(x0,s*.448,3.250),(x0,s*.452,3.155),(x0+.030,s*.456,3.085),(x0+.10,s*.458,3.052),(x1-.10,s*.458,3.052),(x1-.030,s*.456,3.085),(x1,s*.452,3.155),(x1,s*.448,3.250)],.0190,'barre',7,bouts=False)
    for p in P_:
        q=[(.062,SO+.002),(.056,1.115),(.038,1.165),(.022,1.215)]; B.tube([(p,0,z) for _,z in q],[w for w,_ in q],'acier',12); B.tube([(p,0,1.205),(p,0,1.60)],.0185,'acier',8); B.tube([(p,0,1.59),(p,0,1.685)],.021,'barre',8); anneau(B,(p,0,2.185),(0,1,0),(0,0,1),.074,.520,.0205,'barre',8,6); B.tube([(p,0,2.685),(p,0,2.80),(p,0,ZF)],.021,'barre',8,bouts=False)
    for x0,x1 in ((-.92,.92),*(((-5.40,-3.85),) if t=='E' else ((-5.40,-3.85),(3.85,5.40))),*(((-6.95,-5.95),) if t=='E' else ((-6.82,-5.95),(5.95,6.82)))):      # suspentes en U sous le bandeau lumineux (P012, P013) ; longueurs relevées près des appareils, reprises ailleurs. Aucune au-dessus des sièges doubles, dont les barres montent au même endroit
        for s in (1,-1): suspente(x0,x1,s)
    for (h,s),mod in A.MODULES[t].items(): mod!='double' and suspente(h*2.165-.865,h*2.165+.865,s)
    for x in ((-3.1,-1.9,1.9,5.3) if t=='E' else (-3.1,-1.9,1.9,3.1)): B.tube([(x,0,ZF),(x,0,ZF-.034)],[.066,.058],'soffite',10); B.tube([(x,0,ZF-.034),(x,0,ZF-.058),(x,0,ZF-.070)],[.040,.034,.012],'ecran',8)      # caméras
    # ------------------------------------------------------------ abouts d'intercirculation
    for h in BOUTS:
        x=AR+.028 if h<0 else AV-.028; n=(-h,0,0); Y=lambda u:x-h*u; ext=[(yw(z)+.012,z) for z in (SO,1.50,1.58,1.66,2.07,2.48,2.90)]+[(1.150,3.03),(.815,3.042),(.612,3.275),(.0,3.275)]; pa=PASSAGE[:4]+[(.81,2.07),(.81,2.48)]+PASSAGE[4:7]+[(.56,3.11),(0,3.11)]
        for sy in (1,-1):
            pr=lambda P,u:[(Y(u),sy*a,b) for a,b in P]; re=[(a+.035 if b<3 else a+.02,min(b+.035*(b>2.95),3.146)) for a,b in pa[:-1]]+[(0,3.146)]
            C.grille([pr(re,.0),pr(ext,.0)],'creme',n); C.grille([pr(pa,.075),pr(re,.062)],'creme',n); C.grille([pr(re,.062),pr(re,0)],'creme',lambda c:(0,c[1],c[2]-2.2)); C.grille([pr(pa,.075),pr(pa,-.0265)],'anthra',lambda c:(0,-c[1],2-c[2]))
            B.tube([(Y(.040),sy*.758,z) for z in (1.60,2.2,2.955)],.019,'noir_int',7)      # barre noire du passage
        U.poly([(Y(.079),-.33,3.118),(Y(.079),.33,3.118),(Y(.079),.33,3.134),(Y(.079),-.33,3.134)],'led_int',n)
        for i in range(4): C.boite(Y(.10+.045*i),Y(.118+.045*i),-.64,.64,SO+.001,SO+.0065,'joint',sauf='z')
    if t=='E': poste(E,C,S,B,K)
    objet(C,'int_coque','Interior',angle=30); objet(K,'int_details','Interior',angle=30); objet(S,'int_sieges','Interior',angle=32); objet(B,'int_barres','Interior',angle=62); objet(U,'int_lumieres','Interior',angle=20)
def poste(E,C,S,B,K):
    """Avant : habillage jusqu'au pare-brise, capot sur toute la largeur, main courante (I-20, I-19). Rien n'est montré sous le capot : aucune photo."""
    N=E.N; Lot=E.Lot; X=6.95; XF=6.50; L=Lot(); ZB=2.140; yw=lambda z:float(E.sec(z))-.097
    v=N.C['vit']; i0=int(np.argmin(np.abs(v[:,1]-2.20)+9*(v[:,0]<.75))); vit=np.vstack([v[:i0+1:3],[v[i0]],[v[i0][0]-.004,ZB-.03]]); w=[(0,ZF),(.43,ZF),(.592,3.250),(.628,3.212),(.790,3.052),(.825,3.020),(1.113,3.015),(yw(2.75),2.75),(yw(2.4),2.4),(yw(ZB-.05),ZB-.05)]
    a=np.array([np.array(p)*(1-t)+np.array(q)*t for p,q in zip(w,w[1:]) for t in (0,.5)]+[w[-1]]); la=N.absc(a); lb=N.absc(vit); b=N.a(vit,la/la[-1]*lb[-1],lb); G=[]
    for t in (0,.10,.35,.70,1): q=a*(1-t)+b*t; e=np.array([float(N.F(y,z))-.070 for y,z in b]); G.append([(X*(1-t)+e[i]*t,*q[i]) for i in range(len(a))])
    L.grille(G,'creme',lambda c:(0,-c[1],2.5-c[2])); L.grille([G[-1],[(p[0]+.062,p[1]-.002,p[2]) for p in G[-1]]],'noir',lambda c:(0,-c[1],2.7-c[2]))      # joint noir jusqu'au pare-brise
    # face avant du capot : plinthe foncée, panneau, coffre bombé ; joues au-dessus des bancs
    L.grille([[(XF+.02,y,z) for y in (0,.3,.69)] for z in (SO,1.555)],'anthra',(-1,0,0)); L.grille([[(XF+x,y,z) for y in (0,.3,.600)] for x,z in ((.012,1.555),(.0,1.575),(.0,1.860))],'capot',(-1,0,.1))
    pr=[(.0,1.866),(-.035,1.880),(-.052,1.905),(-.040,1.985),(-.010,2.030),(.060,2.062),(.25,2.085),(.60,2.110),(.95,2.128)]; k=[0,.3,.56,.60]; L.grille([[(XF+x,y,z) for y in k] for x,z in pr],'capot',lambda c:(-1 if c[0]<XF else -.15,0,(c[2]-1.93)*8)); L.poly([(XF+x,.60,z) for x,z in pr[:6]]+[(XF+.06,.60,1.866)],'capot',(0,1,0))
    zl=lambda x:float(np.interp(x,[.0,.06,.25,.60,.95],[2.000,2.040,2.070,2.098,2.120])); xs=[.0,.06,.25,.60,.95]; bord=lambda x:float(np.interp(XF+x,[p[0] for p in (q[-1] for q in G)],[p[1] for p in (q[-1] for q in G)]))+.035
    L.grille([[(XF+x,y,zl(x)) for y in (.600,.80,1.0,bord(x))] for x in xs],'capot',(0,0,1))
    L.grille([[(XF,y,z) for y in (.600,.80,1.0,yw(1.8)+.004)] for z in (1.500,2.000)],'capot',(-1,0,0)); fx=lambda y:float(N.F(y,ZB+.02))-.066; yf=np.linspace(0,.93,7)
    L.grille([[(XF+.95,y,2.128 if y<.6 else 2.120) for y in yf],[(fx(y),y,ZB+.018) for y in yf]],'capot',(0,0,1)); L.grille([[(fx(y)+e,y,ZB+.018) for y in yf] for e in (0,.064)],'noir',(0,0,1))
    q=G[-1][-1]; L.poly([(XF+.95,.93,2.120),(XF+.95,bord(.95),2.120),(q[0]+.02,q[1]+.02,ZB+.018),(fx(.93),.93,ZB+.018)],'capot',(0,0,1)); L.miroir(); C.ajoute(L)
    K.disque((XF-.054,0,1.955),(-1,0,.1),.014,'acier_sat',9,.004); [K.disque((XF-.002,s*.56,1.80),(-1,0,0),.012,'acier_sat',8,.004) for s in (1,-1)]
    B.tube([(XF+.002,-.50,1.822),(XF-.050,-.49,1.822),(XF-.062,-.44,1.822),(XF-.062,.44,1.822),(XF-.050,.49,1.822),(XF+.002,.50,1.822)],[.026,.024,.019,.019,.024,.026],'noir_int',8)
