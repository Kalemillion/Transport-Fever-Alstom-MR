"""Marquages et petits décors en images découpées : python marques.py  -> maquettes/textures/marques_mr.png et marques_mrv.png (planche carrée, transparence comprise).
Logos et pictogrammes : fichiers officiels de Trains/commun (choix de l'utilisateur, 29/12/2026). Places relevées sur P006, P008, P009 (MR), P015, P016 (MRV) et P002, P004, P014 (salles) ; pictogrammes de salle : places supposées.
Écrans du bandeau des MR : présents mais éteints, donc sans image (décision de l'utilisateur, 29/12/2026).
Petits décors : vis, voyants et plaquettes de moins de 65 mm, remplacés par un rectangle à image de leur couleur (petits(), appelé par alleger_rames.py qui les retire et par construire_mod.py qui pose l'image)."""
import os, io, subprocess, numpy as np
import geometrie as G, palette_rames as Q, amenagement_mr as A
TR=os.environ.get('TRAINS',os.path.expanduser('~/Code/Transport_Fever/Trains')); COM=os.path.join(TR,'commun'); BI=os.path.join(COM,'Bibliotheque_objets_graphiques'); T=2048
P_=lambda *a:os.path.join(BI,*a)
PIC=dict(alarme=P_('Securite/Materiel_securite/Alarme/Alarme_RVB/Alarme_RVB.png'),fumer=P_('Interdictions/Regles_civisme/Interdit_fumer/Interdit_fumer_RVB/Interdit_fumer_RVB.png'),manger=P_('Interdictions/Regles_civisme/Interdit_boire_manger/Interdit_boire_manger_RVB/Interdit_boire_manger_RVB.png'),
 video=P_('Securite/Information_destination_usagers/Videoprotection/Videoprotection_blanc/Videoprotection_blanc_RVB/Videoprotection_blanc_RVB.png'),mains=P_('Securite/Fermeture_portes/Attention_mains_2/Attention_mains_2_jaune/Attention_mains_2_jaune_RVB/Attention_mains_2_jaune_RVB.png'),
 ufr=P_('Accessibilite/Accessiblite_materiel_roulant/Accessible_UFR/Accessible_UFR_RVB/Accessible_UFR_RVB.png'),poussette=P_('Accessibilite/Accessiblite_materiel_roulant/Accessible_poussette/Accessible_poussette_RVB/Accessible_poussette_RVB.png'),
 agee=P_('Accessibilite/Personne_agee/Personne_agee_assise/Personne_agee_assise_RVB/Personne_agee_assise_RVB.png'),enceinte=P_('Accessibilite/Femme_enceinte/Femme_enceinte_assise/Femme_enceinte_assise_RVB/Femme_enceinte_assise_RVB.png'),
 enfant=P_('Accessibilite/Personne_avec_enfant/Personne_avec_enfant_assise/Personne_avec_enfant_assise_RVB/Personne_avec_enfant_assise_RVB.png'),blessee=P_('Accessibilite/Personne_blessee/Personne_blessee_assise/Personne_blessee_assise_RVB/Personne_blessee_assise_RVB.png'),
 )
NUM=dict(mr='106',mrv='04')      # numéros lus sur P009 et P015
def police(t):
    from PIL import ImageFont
    return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',t)
def ouvre(k): from PIL import Image; i=Image.open(PIC[k]).convert('RGBA'); return i.crop(i.getchannel('A').getbbox())
def logo():
    from PIL import Image
    r=subprocess.run(['magick','-background','none','-density','40',os.path.join(COM,'logos/logo_idfmobilites.svg'),'png:-'],capture_output=True,check=True).stdout; i=Image.open(io.BytesIO(r)).convert('RGBA'); return i.crop(i.getchannel('A').getbbox())
def image(fam):
    """(planche, {nom : (u0, v0, u1, v1, largeur / hauteur)}), v compté depuis le haut"""
    from PIL import Image, ImageDraw
    a=np.zeros((T,T,4),'u1'); a[...,:3]=128; R={}; cur=[8,8,0]      # rangées de gauche à droite
    def pose(n,i,h):
        i=i.resize((max(1,round(i.width*h/i.height)),h),Image.LANCZOS); w=i.width
        if cur[0]+w+8>T: cur[0]=8; cur[1]+=cur[2]+16; cur[2]=0
        x,y=cur[0],cur[1]; assert y+h+8<=T,n; p=np.asarray(i).copy(); al=p[...,3:]/255.; m=(p[...,:3]*al).sum((0,1))/al.sum(); p[...,:3]=np.where(al>.02,p[...,:3],m).astype('u1')      # couleur du dessin sous la transparence : pas de liseré gris de loin
        a[y-8:y+h+8,x-8:x+w+8,:3]=m.astype('u1'); a[y:y+h,x:x+w]=p
        if (p[[0,-1]][...,3]>250).mean()>.95:                                 # image pleine : bords prolongés
            a[y-8:y,x:x+w]=p[0]; a[y+h:y+h+8,x:x+w]=p[-1]; a[y-8:y+h+8,x-8:x]=a[y-8:y+h+8,x:x+1]; a[y-8:y+h+8,x+w:x+w+8]=a[y-8:y+h+8,x+w-1:x+w]
        R[n]=(x/T,y/T,(x+w)/T,(y+h)/T,w/h); cur[0]+=w+16; cur[2]=max(cur[2],h)
    L=logo(); pose('logo',L,240)
    p=np.asarray(L).copy(); n_=p[...,:3].max(-1)<90; p[n_,:3]=236; pose('logo_face',Image.fromarray(p),200)      # sur fond noir : « mobilités » en blanc
    # icône seule, inversée : carré blanc où le personnage est découpé ; il prend ainsi la couleur de la caisse, choisie par le joueur ou bleue
    w=L.height; I=L.crop((round(L.width*.81),0,L.width,L.height)); I=I.crop(I.getchannel('A').getbbox()); p=np.asarray(I).astype(float); f=np.array([103,180,231.]); t=((p[...,:3]-f)@(255-f)/((255-f)@(255-f))).clip(0,1)[...,None]; p[...,:3]=255; p[...,3]*=1-t[...,0]; pose('icone',Image.fromarray(p.astype('u1')),360)
    d=ImageDraw.Draw(Image.new('L',(4,4))); b=d.textbbox((0,0),NUM[fam],police(200)); i=Image.new('RGBA',(b[2]-b[0],b[3]-b[1]),(236,236,231,0)); ImageDraw.Draw(i).text((-b[0],-b[1]),NUM[fam],font=police(200),fill=(236,236,231,255)); pose('numero',i,110)
    for k in ('alarme','fumer','manger','video','mains','ufr','poussette'): pose(k,ouvre(k),180)
    q=[ouvre(k) for k in ('agee','enceinte','enfant','blessee')]; h=180; q=[x.resize((round(x.width*h/x.height),h),Image.LANCZOS) for x in q]; w=max(x.width for x in q)+12; i=Image.new('RGBA',(4*w,h),(0,0,0,0)); [i.paste(x,(k*w+(w-x.width)//2,0)) for k,x in enumerate(q)]; pose('priorite',i,150)
    co=dict(zip(Q.COL,Q.palette(fam))); K=[(m,r) for m in Q.COL for r in (0,1)]
    for m,r in K:                                                             # petits décors : disque ou plaquette de chaque matière, bord ombré, creux au centre pour les vis
        c=np.array(Q.rgb(co[m][0]),float); n=48; y,x=np.mgrid[:n,:n]; x=(x+.5)/n*2-1; y=(y+.5)/n*2-1; d=np.hypot(x,y) if r else np.maximum(abs(x),abs(y)); o=np.ones((n,n,4))*255; o[...,:3]=(c*np.where(d>.80,.72,1-.10*y)[...,None]).clip(0,255)
        if r and m in ('acier','acier_sat','chrome','joint'): o[d<.34,:3]=c*.45
        o[...,3]=255*(d<.98); pose(f'{m}_{r}',Image.fromarray(o.astype('u1')),n)
    return Image.fromarray(a),R
def dds_(im,p):
    import sys; sys.path[:0]=[os.path.join(TR,'outils')]; from dds import dds; dds(im,p,'BC3')
def petits(P,N,K,dehors):
    """(garder, rectangles) : morceaux isolés, plats, de moins de 65 mm et d'au moins dix triangles. Rectangle : (4 coins, normale, matière, rond ?)"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    P=np.asarray(P,float); _,g=np.unique(np.round(P.reshape(-1,3)*1e4),axis=0,return_inverse=True); g=g.reshape(-1,3); n=g.max()+1; _,c=cc(coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),(n,n)),False); c=c[g[:,0]]; o=np.argsort(c,kind='stable'); garder=np.ones(len(P),bool); L=[]
    for w in np.split(o,np.flatnonzero(np.diff(c[o]))+1):
        X=P[w]; e=np.ptp(X.reshape(-1,3),axis=0)
        if len(w)<10 or e.max()>.066 or (K[w]!=K[w[0]]).any() or str(K[w[0]]) in ('feu','feu_rouge','led_int'): continue
        ax=int(np.argmin(e)); m=X.reshape(-1,3).mean(0); s=(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0])/2).sum(0); ai=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1).sum()/2
        if np.linalg.norm(s)>.12*ai: nn=s/np.linalg.norm(s)                    # fond ouvert : la somme des faces donne le dehors
        elif ax==0 or ax==1 and abs(m[1])<.05: continue
        else: nn=np.zeros(3); nn[ax]=((1 if dehors else -1)*np.sign(m[1]) if ax==1 else (1 if (m[2]<2)!=dehors or dehors and m[2]>2 else -1))
        u=np.cross((0,0,1.),nn) if abs(nn[2])<.8 else np.array([1.,0,0]); u-=nn*(u@nn); u/=np.linalg.norm(u); v=np.cross(nn,u); Y=X.reshape(-1,3); a,b,h=Y@u,Y@v,Y@nn
        if np.ptp(h)>.0125 or np.ptp(a)<.006 or np.ptp(b)<.006: continue
        z=h.max()+.0005; L.append((np.array([p*u+q*v+z*nn for p,q in ((a.min(),b.min()),(a.max(),b.min()),(a.max(),b.max()),(a.min(),b.max()))]),nn,str(K[w[0]]),int(len(np.unique(np.round(a,4)))>4 and .75<np.ptp(a)/np.ptp(b)<1.33))); garder[w]=False
    return garder,L
def rayon(T_,o,d):
    """premier point touché : (point, indice du triangle) ou None"""
    a=T_[:,0]; e1,e2=T_[:,1]-a,T_[:,2]-a; p=np.cross(d,e2); D=(e1*p).sum(1); D=np.where(abs(D)<1e-14,1e-14,D); t=o-a; u=(t*p).sum(1)/D; q=np.cross(t,e1); v=(q@d)/D; w=(e2*q).sum(1)/D; k=np.flatnonzero((u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(w>1e-6)&(D>0))      # D > 0 : face tournée vers l'œil
    return None if not len(k) else (o+d*w[k].min(),int(k[np.argmin(w[k])]))
def decalque(S,centre,droite,haut,vers,larg,cell,n=(1,1),e=.003,borne=None,rate=.0):
    """Maille posée sur la surface S (triangles) : rectangle de largeur larg centré sur « centre », projeté selon « vers ». borne=(axe, min, max) : partie gardée."""
    d,h,v=[np.array(x,float) for x in (droite,haut,vers)]; u0,v0,u1,v1,r=cell; H=larg/r; s=np.linspace(0,1,n[0]+1); t=np.linspace(0,1,n[1]+1); c=np.array(centre,float)
    if borne: ax,lo,hi=borne; x=c[ax]+(s-.5)*larg*d[ax]; g=np.sort(np.clip((np.array([lo,hi])-c[ax])/(larg*d[ax])+.5,0,1)); s=np.linspace(*g,n[0]+1)
    if np.ptp(s)<1e-3: return None
    P=np.array([[c+d*(a-.5)*larg+h*(.5-b)*H for a in s] for b in t]).reshape(-1,3); X=[rayon(S,p,v) for p in P]; ok=[x[0] if x else None for x in X]; manque=sum(x is None for x in ok)
    if manque>rate*len(P): raise SystemExit(f'marquage dans le vide : {centre}, {manque} points sur {len(P)}')
    m=np.median([x@v for x in ok if x is not None]); Z=np.array([(p+v*(m-p@v)) if x is None else x for p,x in zip(P,ok)])-v*e; W=Z.reshape(len(t),len(s),3); N=np.cross(np.gradient(W,axis=1),-np.gradient(W,axis=0)); N/=np.linalg.norm(N,axis=2)[...,None]; N=N.reshape(-1,3); N*=np.sign(-(N@v))[:,None]
    U=np.array([[u0+(u1-u0)*a,v0+(v1-v0)*b] for b in t for a in s]); w=len(s); I=np.array([q for j in range(n[1]) for i in range(n[0]) for q in ((j*w+i,j*w+w+i,j*w+w+i+1),(j*w+i,j*w+w+i+1,j*w+i+1))])
    f=np.cross(Z[I[:,1]]-Z[I[:,0]],Z[I[:,2]]-Z[I[:,0]]); I=np.where(((f*N[I[:,0]]).sum(1)<0)[:,None],I[:,::-1],I); return np.c_[Z,N,U],I
def rect(L,R):
    """petits décors : deux triangles chacun"""
    V=[];I=[]
    for C,n,m,r in L: u0,v0,u1,v1,_=R[f'{m}_{r}']; k=len(V)*4; V.append(np.c_[C,np.repeat(n[None],4,0),[(u0,v1),(u1,v1),(u1,v0),(u0,v0)]]); I+=[(k,k+1,k+2),(k,k+2,k+3)]
    return (np.concatenate(V),np.array(I)) if V else None
def ajoute(q,k,M):
    M=[m for m in M if m]
    if M: q[k+'#V']=np.concatenate([m[0] for m in M]); d=np.r_[0,np.cumsum([len(m[0]) for m in M])]; q[k+'#I']=np.concatenate([m[1]+a for m,a in zip(M,d)])
def poser(q,fam,detail,R):
    """ajoute à q (mailles du mod) : voiture|marques, voiture|pictos, vantail_*_marque, vantail_*_mains"""
    F='MR6' if fam=='mr' else 'MRV'; tri=lambda *n:np.concatenate([q[k+'#V'][q[k+'#I']][:,:,:3] for k in n if k+'#V' in q]).astype(float); hz=(0,0,1); flanc=lambda s:((-s,0,0),hz,(0,-s,0))      # vu du dehors, côté s
    for c in sorted({k.split('|')[0] for k in q if '|caisse_l0#V' in k}):
        g=G.voiture(F,'E' if c=='extremite' else 'I'); ext=tri(f'{c}|caisse_l0',f'{c}|nez_l0'); M=[]; h=g['largeur']/2
        if g['nez']:
            x,w,z=g['logo']; M+=[decalque(ext,(x,s*3,z+w/2),*flanc(s),w,R['icone'],(2,4)) for s in (1,-1)]
            y,l,zl,yn,zn,hn=(.045,.44,1.97,.725,1.95,.13) if fam=='mr' else (.05,.48,1.86,.80,1.93,.12); av=((0,1,0),hz,(-1,0,0))      # face : droite de l'observateur = +y
            M+=[decalque(ext,(12,y,zl),*av,l,R['logo_face'],(8,2)),decalque(ext,(12,yn,zn),*av,hn*R['numero'][4],R['numero'],(4,2))]
        ajoute(q,f'{c}|marques_l0',M+[rect([x for k in ('dehors',) for x in petits(*[detail[f'{c}|{k}#{a}'] for a in 'PNK'],True)[1]],R)])
        ajoute(q,f'{c}|marques_l1',[(m[0]+np.c_[m[0][:,3:6]*.005,np.zeros((len(m[0]),5))],m[1]) for m in M])
        # salle
        S=tri(f'{c}|salle_l0',f'{c}|doublure_l0',f'{c}|tissu_l0'); M=[]; dd=lambda s:((s,0,0),hz,(0,s,0)); d=lambda x,s,z,w,k,y=.95,**o:M.append(decalque(S,(x,s*y,z),*dd(s),w,R[k],e=.002,**o))      # vu du dedans, paroi du côté s ; à droite = s·x
        if fam=='mr':
            for p in g['portes']:
                for s in (1,-1):
                    d(p-s*1.12,s,2.302,.062,'alarme'); d(p+s*1.12,s,2.36,.105,'fumer'); d(p+s*1.12,s,2.235,.105,'manger'); d(p+s*1.12,s,2.11,.105,'video')
            for bx,(s,X,ap) in A.ROUGES[dict(extremite='E',remorque='R',motrice='M')[c]].items():
                d(bx,s,2.45,.40,'priorite',y=1.0)
                if ap: m=sum(ap)/2; d(m-.09,s,1.70,.13,'ufr'); d(m+.09,s,1.70,.13,'poussette')
        else:
            import amenagement_mrv as AV
            for (hx,s),m in AV.MODULES['E' if c=='extremite' else 'R'].items():
                cx=hx*AV.TRAVEE
                if m=='ufr': d(cx-.45,s,1.66,.13,'ufr',y=.6); d(cx-.27,s,1.66,.13,'poussette',y=.6)
            E=c=='extremite'; mod=AV.MODULES['E' if E else 'R']; pl={(round(p+(1 if h_*AV.TRAVEE>p else -1)*1.035,3),s) for (h_,s),m in mod.items() for p in ((4.6*h_,) if m in ('double','seul') else (4.6*h_,0))}      # montants déjà pris par une poignée d'urgence
            for (h_,s),m in mod.items():
                for p,v in ((4.6*h_,-h_),(0,h_)):
                    x=p+v*1.035
                    if (round(x,3),s) in pl: continue
                    for z,k in ((2.52,'fumer'),(2.40,'manger'),(2.28,'video')): d(x,s,z,.10,k,y=.75)
                    if m in ('seul','double'): d(x+v*.06,s,2.64,.22,'priorite',y=.75)      # à côté de la barre
        L=[x for k in ('salle','salle_fin') if f'{c}|{k}#P' in detail for x in petits(*[detail[f'{c}|{k}#{a}'] for a in 'PNK'],False)[1]]; ajoute(q,f'{c}|pictos_l0',M+[rect(L,R)])
    g=G.voiture(F,'I'); m=g['vantaux']/4; lar=.62; b=g['vitre_porte'][0]
    for s,t in (('g',1),('d',-1)):                                            # logo à cheval sur les deux vantaux, sous les vitres (P008, P016) ; repère : pivot du vantail
        for a,k in (('av',1),('ar',-1)):
            v=f'vantail_{s}_{a}'; S=tri(v+'_l0'); x0,x1=S[...,0].min()+.004,S[...,0].max()-.004
            for l,e in ((0,.003),(1,.008)): ajoute(q,f'{v}_marque_l{l}',[decalque(S,(-k*m,t*3,1.80),*flanc(t),lar,R['logo'],(4,3),e=e,borne=(0,x0,x1))])
            W=tri(v+'_vitre_l0'); x=-k*(m-b-.075); y0=W[...,1].mean(); z=2.16; w=.10; u0,v0,u1,v1,r=R['mains']; H=w/r; C=np.array([(x-t*w/2,y0-t*.012,z+H/2),(x+t*w/2,y0-t*.012,z+H/2),(x+t*w/2,y0-t*.012,z-H/2),(x-t*w/2,y0-t*.012,z-H/2)]); n=np.array((0,-t,0.)); V=np.c_[C,np.repeat(n[None],4,0),[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]]; I=np.array([(0,2,1),(0,3,2)]); ajoute(q,f'{v}_mains_l0',[(V,I if np.cross(C[2]-C[0],C[1]-C[0])@n>0 else I[:,::-1])])
    return q
if __name__=='__main__':
    for f in ('mr','mrv'): i,R=image(f); i.save(os.path.join(G.RACINE,'maquettes/textures',f'marques_{f}.png')); print(f,{k:[round(v,3) for v in R[k]] for k in list(R)[:12]})
