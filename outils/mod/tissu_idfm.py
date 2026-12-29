"""Tissu des sièges d'Île-de-France Mobilités : python tissu_idfm.py  -> maquettes/textures/tissu_idfm.png et tissu_idfm_relief.png
Dessin, échelle, fonds et pose au hasard repris du MI20 (Trains/MI20/outils/mod/siege.py, 27/12/2026), lui-même tiré du cahier design TISSUS d'IDFM, gamme fer : 02 bleu moyen (p. 33), 13 rouge (p. 44), pose p. 63.
Réglé sur les photos du MR (P002 à P004), qui passent avant le cahier : verticale, vague, trait fin et hachures bleu marine ; seule la ligne pleine est bleu clair, et elle passe devant ; mouchetures sur 37 % de la surface.
Vert (cahier, p. 37) et prune des strapontins (gris foncé, p. 38) : MRV seulement, réglés sur P012, P013 et P011.
Rouge : teinte du cahier (celle des photos du MR), et non l'orangé que le MI20 a relevé sur ses propres photos ; clarté mesurée."""
import os, numpy as np
FAB,PX,LAR=4096,2000,960                                               # planche, pixels par mètre, largeur d'une bande (48 cm de tissu sur 2,05 m)
PLANCHES=dict(mr=(('b',130.),('b',480.),('r',60.),('r',400.)),mrv=(('b',130.),('r',60.),('v',300.),('p',400.)))      # couleur et décalage du dessin en travers, une bande chacun
BANDES=PLANCHES['mr']
def famille(f):
    """planche en cours : une par famille de rames"""
    global BANDES; BANDES=PLANCHES[f]; return nom(f)
nom=lambda f:'tissu_idfm' if f=='mr' else 'tissu_idfm_'+f
# Sols IDFM (cahier design sol des modes ferrés, octobre 2023, p. 9 et 10) : fond et mouchetis inversés, au bas de la planche. Teintes communes avec le MP14 (Trains/Metros/MP14/outils/salle/signes.py).
HAU=3072; SOLPX=1250; MARGE=32; PAVE=((FAB//2-2*MARGE)/SOLPX,(FAB-HAU-2*MARGE)/SOLPX); COUVRE=.115      # rangées de tissu ; pixels par mètre au sol ; pavé qui se répète (m) ; part du mouchetis
SOLS=dict(sol_clair=((128,131,133),(62,65,68)),sol_fonce=((62,65,68),(128,131,133)))      # NCS S 5502-B et S 8502-B
COL=dict(s_bleu='b',s_rouge='r',s_vert='v',s_prune='p')
TEINTES=dict(b=((27,150,192),(24,84,152),(24,34,112),(14,118,200)),r=((192,28,52),(146,18,40),(80,10,30),(226,104,126)),v=((150,190,34),(122,166,22),(34,112,58),(66,150,72)),p=((82,70,80),(58,48,56),(30,24,32),(60,50,60)))      # fond, mouchetures, lignes foncées, ligne pleine
DESSIN=(*COL,*SOLS)      # matières prises dans la planche
def bande(k,var): q=[i for i,(c,_) in enumerate(BANDES) if c==COL[k]]; return q[var%len(q)]
def uv(k,var,s,ligne):
    """s : mètres en travers depuis le milieu du siège, vers la droite de qui le regarde ; ligne : pixels depuis le haut de la planche. v compté depuis le haut."""
    return ((bande(k,var)+.5)*LAR+s*PX)/FAB,ligne/FAB
def sol(k,P):
    """polygone convexe du plancher (x, y) -> [(morceau, coordonnées)], un morceau par pavé : le motif se raccorde d'un pavé à l'autre"""
    def coupe(P,a,v,s):
        o=[]
        for p,q in zip(P,P[1:]+P[:1]):
            f,g=s*(p[a]-v),s*(q[a]-v)
            if f>=0: o.append(p)
            if (f>0>g) or (f<0<g): t=f/(f-g); o.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
        return o
    P=[(float(a),float(b)) for a,b in P]; i=list(SOLS).index(k); r=[]; dx,dy=(.31+.8*i,.13+.37*i); ent=lambda a,d,t:range(int(np.floor((min(p[a] for p in P)-d)/t)),int(np.floor((max(p[a] for p in P)-d-1e-9)/t))+1)
    for m in ent(0,dx,PAVE[0]):
        for n in ent(1,dy,PAVE[1]):
            x,y=dx+m*PAVE[0],dy+n*PAVE[1]; q=P
            for a,v,s in ((0,x,1),(0,x+PAVE[0],-1),(1,y,1),(1,y+PAVE[1],-1)): q=coupe(q,a,v,s) if q else q
            if len(q)>2: r.append((q,[((i*FAB//2+MARGE+(a-x)*SOLPX)/FAB,(HAU+MARGE+(b-y)*SOLPX)/FAB) for a,b in q]))
    return r
def pose(k,var,P,n,ligne=1000):
    """face plane quelconque : coordonnées à plat, centrées sur la bande ; le plus long côté dans le sens du tissu"""
    P=np.array(P,float); n=np.array(n,float)/np.linalg.norm(n); h=np.array((0,0,1.)) if abs(n[2])<.8 else np.array((1.,0,0)); h=h-n*(h@n); h/=np.linalg.norm(h); a=np.cross(h,n); x,y=(P-P.mean(0))@a,(P-P.mean(0))@h
    if np.ptp(x)>max(np.ptp(y),LAR/PX): x,y=y,-x
    ligne=max(ligne,float(np.max(y))*PX+8)                               # une longue pièce reste dans la planche
    return [uv(k,var,p,ligne-q*PX) for p,q in zip(x,y)]
def moyenne(k):
    """teinte vue de loin : fond et mouchetures"""
    if k in SOLS: f,g=(np.array(c,float) for c in SOLS[k]); return '#%02X%02X%02X'%tuple(int(round(v)) for v in f*(1-COUVRE)+g*COUVRE)
    f,g,_,_=(np.array(c,float) for c in TEINTES[COL[k]]); return '#%02X%02X%02X'%tuple(int(round(v)) for v in f*.63+g*.37)
def planche():
    """couleur et hauteur, tableaux FAB x FAB"""
    from PIL import Image, ImageDraw
    rg=np.random.default_rng(5); A=np.zeros((FAB,FAB,3),np.float32); H=np.full((FAB,FAB),128,np.float32); U=2.28/1000*PX; PH,PV=220.5,567.      # une unité du dessin de la p. 33 : 2,28 mm
    VT=[(49,0),(49,62),(71,84),(71,262),(32,304),(32,418),(49,436),(49,567)]
    HZ=dict(hachures=[(0,115),(22,115),(62,76),(150,76),(188,115),(220.5,115)],pleine=[(15.5,249),(80,249),(106,224),(207,224),(236,249)],fine=[(17,417),(17,373),(24,366),(62,366),(110,417),(237.5,417)],vague=[(9.5,511.5),(82,511.5),(108,537),(204,537),(230,511.5)])
    def arrondi(P,r):
        P=[np.array(p,float) for p in P]; o=[P[0]]
        for a,b,c in zip(P,P[1:],P[2:]): u,v=a-b,c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); q=min(r,lu*.48,lv*.48); p0,p1=b+u/lu*q,b+v/lv*q; o+=[(1-t)**2*p0+2*t*(1-t)*b+t*t*p1 for t in np.linspace(0,1,7)]
        return o+[P[-1]]
    for i,(c,dx) in enumerate(BANDES):
        fond,grain,marine,claire=(np.array(q,np.float32) for q in TEINTES[c]); Z=np.empty((FAB,LAR,3),np.float32); Z[:]=fond; G=np.zeros((FAB,LAR),bool)
        den=np.asarray(Image.fromarray(rg.uniform(0,255,(60,24)).astype('uint8')).resize((LAR,FAB),Image.BICUBIC),np.float32)/255
        for y in range(0,FAB,8):                                       # tirets en rangées, 4 mm entre rangées ; plages denses et claires
            x=0
            while x<LAR-8:
                if rg.random()<.78+.30*(den[y,x]-.5)*2: o=(y//8)%2; G[y+o:y+o+4+int(rg.random()*2),x:x+4+int(rg.random()*5)]=True
                x+=6+int(rg.random()*4)
        Z[G]=grain
        def masque(P,ep):
            m=Image.new('L',(LAR,FAB),0); q=ImageDraw.Draw(m)
            for a in range(-4,4):
                for b in range(-1,4): pts=[((x+a*PH)*U+dx,(y+b*PV)*U) for x,y in P]; q.line(pts,fill=255,width=ep,joint='curve')
            return np.asarray(m)>127
        for n,ep in (('hachures',11),('fine',7),('vague',11)): m=masque(arrondi(HZ[n],9),ep); Z[m&((np.arange(LAR)%9<5) if n=='hachures' else True)]=marine
        v=arrondi(VT,9); bord=masque(v,20); m=masque(v,14); Z[bord&~m&(np.abs(Z-marine).sum(2)<1)]=fond; Z[m]=marine; Z[masque(arrondi(HZ['pleine'],9),12)]=claire      # filet clair de part et d'autre de la verticale, ligne pleine par-dessus
        f=rg.normal(0,1,(FAB,LAR)).astype(np.float32); A[:,i*LAR:(i+1)*LAR]=Z*(1+.045*f+.035*np.sin(np.arange(FAB)*np.pi/2)[:,None])[...,None]; H[:,i*LAR:(i+1)*LAR]+=np.where(G,-9,5)+f*5
    A[:,4*LAR:]=A[:,4*LAR-1:4*LAR]
    for i,(fond,motif) in enumerate(SOLS.values()):                    # grains irréguliers de 2 à 6 mm (P011, P013, P014), raccordés sur les quatre bords
        w,h=FAB//2-2*MARGE,FAB-HAU-2*MARGE; e=4; m=Image.new('L',(w*e,h*e),0); q=ImageDraw.Draw(m); rg=np.random.default_rng(31+i); aire=0
        while aire<COUVRE*w*h*1.06:
            r=float(np.clip(rg.lognormal(np.log(1.25),.38),.6,3.0))*SOLPX/1000; al=rg.uniform(1,1.9); t0=rg.uniform(0,np.pi); n=int(rg.integers(5,9)); t=np.sort(rg.uniform(0,2*np.pi,n)); ra=r*rg.uniform(.7,1.25,n); X=ra*np.cos(t)*al; Y=ra*np.sin(t)/al**.5; cx,cy=rg.uniform(0,w),rg.uniform(0,h); x,y=cx+X*np.cos(t0)-Y*np.sin(t0),cy+X*np.sin(t0)+Y*np.cos(t0); aire+=abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))/2
            for u in (-w,0,w):
                for v in (-h,0,h):
                    if -9<cx+u<w+9 and -9<cy+v<h+9: q.polygon([((a+u)*e,(b+v)*e) for a,b in zip(x,y)],fill=255)
        z=np.asarray(m.resize((w,h),Image.BOX),np.float32)[...,None]/255; c=(np.array(fond,np.float32)*(1-z)+np.array(motif,np.float32)*z)*(1+.02*rg.normal(0,1,(h,w,1)).astype(np.float32)); A[HAU:,i*FAB//2:(i+1)*FAB//2]=np.pad(c,((MARGE,MARGE),(MARGE,MARGE),(0,0)),'wrap')
    H[HAU:]=128; return A.clip(0,255).round().astype('uint8'),H
def images():
    from PIL import Image
    A,H=planche(); h=np.asarray(Image.fromarray(H).resize((2048,2048),Image.BOX),np.float32); gy,gx=np.gradient(h); nx,ny=-gx*.022,-gy*.022; l=np.sqrt(nx*nx+ny*ny+1); return Image.fromarray(A),Image.fromarray(np.stack([nx/l*127.5+127.5,ny/l*127.5+127.5,127.5/l+127.5],-1).round().astype('uint8'))
if __name__=='__main__':
    D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../maquettes/textures'); os.makedirs(D,exist_ok=True); 
    for f in PLANCHES: n=famille(f); a,r=images(); a.save(f'{D}/{n}.png'); r.save(f'{D}/{n}_relief.png')
