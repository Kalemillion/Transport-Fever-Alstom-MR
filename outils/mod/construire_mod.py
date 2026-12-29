"""Assemble le mod de sortie, MR3V, MR6V et MRV réunies : python construire_mod.py DOSSIER. N'installe rien. DOSSIER : mailles_mr.npz et mailles_mrv.npz (alleger_rames.py).
Mailles détaillées allégées, réglages de config_tf3.py, structure relevée sur les fichiers du jeu. TRAINS : dossier des outils communs (tangentes)."""
import sons_mod,couleur_mod,usure_rames as US
import json, os, re, shutil, struct, sys, glob, numpy as np
import geometrie as G, config_tf3 as T, textes_sortie as X, palette_rames as Q, marques as MQ, icones, amenagement_mr as A, amenagement_mrv as AV, tissu_idfm as TI
TR_=os.environ.get('TRAINS',os.path.expanduser('~/Code/Transport_Fever/Trains')); sys.path+=[os.path.join(TR_,'outils/mailles'),os.path.join(TR_,'outils')]; from tangentes import tangentes
SORTIE=os.environ.get('MOD_SORTIE') or os.path.join(G.RACINE,'jeu','tf3'); FAM=dict(gpe_mr='mr',gpe_mrv='mrv'); SORT=dict(gpe_mr='mr',gpe_mrv='mrv'); GRP=dict(gpe_mr='voiture_mr6v',gpe_mrv='voiture_grp');      # SORT, GRP : dossier et groupe racine choisis par l'utilisateur (28/12/2026)
dossier=lambda d:os.path.join(SORTIE,X.F[FAM[d]]['id']).replace('\\','/')      # un seul mod pour MR3V, MR6V et MRV depuis la révision 20 (décision de l'utilisateur, 29/12/2026) ; ne plus changer l'identifiant : il faudrait racheter les véhicules
COUV=os.path.join(G.RACINE,'publication'); SRC=sys.argv[1]
MAT=dict(caisse='caisse',dehors='dehors',nez='dehors',doublure='salle',salle='salle',salle_fin='salle',tissu='tissu',salle_cachee='salle',lumieres='lumiere',signal='signal',vitres_g='verre',vitres_d='verre',pare_brise='verre',feux_blancs='feux_blancs',feux_rouges='feux_rouges',pantographe='dehors',marques='marques',pictos='pictos')
JOUR=(6,20); RELAIS=('lumieres','feux_blancs','feux_rouges')      # heures de jour du jeu (emissive.fs) ; surfaces lumineuses en deux matières
K_JOUR=2.58      # lampes de salle le jour : 2 annulerait la baisse d'exposition du jeu, 3,33 celle du jeu et du shader « neige » (lampes de véhicules à 60 % le jour) ; moyenne géométrique, l'écart visible reste de 12 % dans les deux cas
# Quatre niveaux et 200 000 triangles au plus de près par rame, 300 000 pour la MR6V : choix de l'utilisateur, 29/12/2026, au-delà du guide du wiki (20 000 à 50 000 par véhicule, trois niveaux), dont l'allègement se voyait trop.
LODS=((0,40),(40,120),(120,400),(400,1600)); SOURCE=(0,1,3,4)      # SOURCE : maille d'alleger_rames.py pour chaque niveau
def utile(k): n,l=k.rsplit('_l',1); n=n.split('|')[-1]; return n!='nezloin' and (int(l)!=2 or n.startswith('loin_'))
def rectangles(Vs,Is,noms):
    """fenêtres du dernier niveau : un rectangle par vitre latérale, pare-brise simplifié ; 8 cm devant la vitre, car la caisse simplifiée est plus plate (4 cm : fenêtres des MR recouvertes)"""
    R=[]; n=0; J=[]; d=0
    for V,I,k in zip(Vs,Is,noms):
        I=I-d; d+=len(V); V=V.copy(); V[:,:3]+=.04*V[:,3:6]
        if 'pare_brise' in k:      # sommets fondus par cases de 30 cm, sur le premier de chaque case
            _,u,w=np.unique(np.floor(V[:,1:3]/.3+.5),axis=0,return_index=True,return_inverse=True); f=w.reshape(-1)[I]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0])]; f=f[np.unique(np.sort(f,1),axis=0,return_index=True)[1]]; R.append(V[u]); J.append(f+n); n+=len(u); continue
        s=np.sign(V[:,1].mean()); T=V[I]; T=T[(T[:,:,4]*s>.5).all(1)]; a,b=T[:,:,0].min(1),T[:,:,0].max(1); o=np.argsort(a); T,a,b=T[o],a[o],b[o]; g=np.r_[0,np.cumsum(a[1:]>np.maximum.accumulate(b)[:-1]+.01)]
        for h in range(g[-1]+1):
            P=T[g==h].reshape(-1,V.shape[1]); x0,x1=P[:,0].min(),P[:,0].max(); z0,z1=P[:,2].min(),P[:,2].max(); C=np.repeat(P[:1],4,0); yb,yh=(np.median(P[abs(P[:,2]-z)<.02,1]) for z in (z0,z1))
            C[:,:3]=[[x0,yb,z0],[x1,yb,z0],[x1,yh,z1],[x0,yh,z1]]; C[:,3:6]=[0,s,0]; R.append(C); f=np.array([[0,2,1],[0,3,2]]); J.append((f if s>0 else f[:,::-1])+n); n+=4
    return np.concatenate(R),np.concatenate(J)
def loin(q):
    """niveaux éloignés : nez réuni à la voiture (une seule passe de dessin), soufflet réduit à un tube à la forme de son enveloppe"""
    for k in [k for k in q if '|nezloin_l' in k and k.endswith('#V')]:
        c,l=k[:-2].split('|nezloin_l'); v=f'{c}|voiture{l}_l{l}'; n=len(q[v+'#V']); q[v+'#V']=np.concatenate([q[v+'#V'],q[k]]); q[v+'#I']=np.concatenate([q[v+'#I'],q[k[:-1]+'I']+n])
    for k in [k for k in q if '|voiture3_l3#V' in k]:      # plaque de toit rabattue dans le plan de sa base : relevée de 25 mm, sinon les deux scintillent
        V=q[k]=q[k].copy(); I=q[k[:-1]+'I']; X=V[I]; w=np.cross(X[:,1,:3]-X[:,0,:3],X[:,2,:3]-X[:,0,:3]); g=[i for i in np.flatnonzero(w[:,2]>1) if np.ptp(X[i,:,2])<.002]; m=X[:,:,:2].mean(1)
        for i in g:
            for j in g:
                lo,hi=X[j,:,:2].min(0),X[j,:,:2].max(0)
                if w[i,2]<w[j,2]-.01 and abs(X[i,0,2]-X[j,0,2])<.004 and abs(X[i,0,6]-X[j,0,6])>1e-3 and (m[i]>lo).all() and (m[i]<hi).all(): V[I[i],2]=X[i,0,2]+.025
    fam='MR6' if any('motrice|' in k for k in q) else 'MRV'
    for c in sorted({k.split('|')[0] for k in q if '|voiture3_l3#V' in k}):      # fenêtres éclairées la nuit, 4 cm devant la voiture devenue opaque
        g=G.voiture(fam,'E' if c=='extremite' else 'I'); L=[(f'{c}|{n}',(0,0)) for n in ('vitres_g','vitres_d','pare_brise') if f'{c}|{n}_l0#V' in q]+[(f'vantail_{s}_{a}_vitre',(p+m*g['vantaux']/4,t*g['largeur']/2)) for p in g['portes'] for s,t in (('g',1),('d',-1)) for a,m in (('av',1),('ar',-1))]; Vs=[]; Is=[]; n=0
        for k,(x,y) in L: V=q[k+'_l0#V'].copy(); V[:,:2]+=[x,y]; V[:,:3]+=.04*V[:,3:6]; Vs.append(V); Is.append(q[k+'_l0#I']+n); n+=len(V)
        q[f'{c}|fenetres_l3#V'],q[f'{c}|fenetres_l3#I']=np.concatenate(Vs),np.concatenate(Is); q[f'{c}|fenetres_l4#V'],q[f'{c}|fenetres_l4#I']=rectangles(Vs,Is,[k for k,_ in L])
    r_=next(k for k in sorted(q) if '|soufflet_ar_l0#V' in k); T_=q[r_][q[r_[:-1]+'I']][:,:,:3]; ref=np.concatenate([T_[:,0]*(1-u)+(T_[:,1]*(1-v)+T_[:,2]*v)*u for u in np.linspace(0,1,13) for v in np.linspace(0,1,13)])      # points pris sur les surfaces : les pans droits n'ont pas de sommet au milieu
    mz=(ref[:,2].min()+ref[:,2].max())/2; a=np.arctan2(ref[:,2]-mz,ref[:,1]); m=32; ang=np.arange(m)*2*np.pi/m
    ray=np.array([np.quantile(np.hypot(ref[:,1],ref[:,2]-mz)[w],.5) for t in ang for w in [abs((a-t+np.pi)%(2*np.pi)-np.pi)<.16]]); ray=(ray+np.roll(ray[::-1],m//2+1))/2      # symétrique à gauche et à droite ; crêtes et creux mêlés
    for k in [k for k in q if '|soufflet_' in k and k.endswith('_l0#V')]:
        V=q[k]; I=q[k[:-1]+'I']; s=-1 if '_ar_' in k else 1; g=G.voiture(fam,'E' if k.startswith('extremite') else 'I'); x0,x1=(g['arr'],V[:,0].min()) if s<0 else (g['av'],V[:,0].max()); ai=np.linalg.norm(np.cross(V[I[:,1],:3]-V[I[:,0],:3],V[I[:,2],:3]-V[I[:,0],:3]),axis=1); u=V[I[:,0],6].round(4); w=np.unique(u); c=w[np.argmax([ai[u==z].sum() for z in w])]
        P=np.array([[x,r*np.cos(t),mz+r*np.sin(t),0,np.cos(t),np.sin(t),c,np.median(V[:,7])] for x in (x0,x1) for r,t in zip(ray,ang)]); i=np.arange(m); j=(i+1)%m; F=np.r_[np.c_[i,j,m+j],np.c_[i,m+j,m+i]]
        q[k.replace('_l0#','_l3#')]=P; q[k.replace('_l0#V','_l3#I')]=F if s>0 else F[:,::-1]
    return q
def bords(q,n=11):
    """caoutchouc du bord des vantaux vu de la salle : il n'avait de face que vers le dehors, et le jour passait sur 3 cm au milieu de chaque porte (essai d'étanchéité, etancheite.py). Une bande de n rangs, 4 mm derrière le caoutchouc."""
    for k in [k for k in q if k.startswith('vantail_') and '_dedans_l' in k and k.endswith('#V')]:
        d=k.replace('_dedans',''); V=q[d[:-4]+'l0#V']; s=1 if '_ar_' in k else -1; t=1 if '_g_' in k else -1; b=(q[k][:,0]*s).max(); c=V[(abs(V[:,6]-Q.u(['joint'])[0])<.004)&(V[:,0]*s>b-.002)]; e=(c[:,0]*s).max(); assert len(c)>3 and e>b,k
        z=np.linspace(c[:,2].min(),c[:,2].max(),n); zc=np.unique(c[:,2].round(3)); yc=np.array([(c[abs(c[:,2]-h)<.002,1]*t).max() for h in zc]); y=np.interp(z,zc,yc)-.004
        A=np.array([[s*x,t*yy,zz,0,-t,0,c[0,6],np.median(V[:,7])] for zz,yy in zip(z,y) for x in (b-.006,e)]); I=np.array([f for r in range(n-1) for f in ((2*r,2*r+1,2*r+3),(2*r,2*r+3,2*r+2))]); P=A[I[0],:3]; I=I if np.cross(P[1]-P[0],P[2]-P[0])[1]*t<0 else I[:,::-1]; m=len(q[k]); q[k]=np.concatenate([q[k],A]); q[k[:-1]+'I']=np.concatenate([q[k[:-1]+'I'],I+m])
    return q
def fermetures(q,mr):
    """deux fentes trouvées par etancheite.py : 3 cm au sol entre la salle et le soufflet avant, d'où l'on voyait la voie ; rebord de la doublure qui ressortait au joint du nez"""
    def ajoute(k,P,N,F,m):
        V=q[k+'#V']; n=len(V); P=np.asarray(P,float); q[k+'#V']=np.concatenate([V,np.c_[P,np.tile(N,(len(P),1)),np.full(len(P),Q.u([m])[0]),np.full(len(P),np.median(V[:,7]))]]); q[k+'#I']=np.concatenate([q[k+'#I'],np.asarray(F)+n])
    x0,x1,y,z=(8.46,8.60,.85,1.085) if mr else (6.83,7.05,.70,1.085)
    for c in ('motrice','remorque') if mr else ('remorque',):
        for l in (0,1): ajoute(f'{c}|salle_l{l}',[(x0,-y,z),(x1,-y,z),(x1,y,z),(x0,y,z)],(0,0,1),[(0,1,2),(0,2,3)],'grille')
    bord=7.855 if mr else 7.085
    for l in (0,1):      # rebord de la doublure, au joint du nez : il traversait la peau de quelques millimètres
        k=f'extremite|doublure_l{l}'; V,I=q[k+'#V'],q[k+'#I']; T=V[I]; w=(abs(T[:,:,0]-bord)<.003).all(1)&(T[:,0,3]>.7); assert w.any() or l,k; q[k+'#I']=I[~w]; print('rebord de doublure retiré',k,int(w.sum()),'triangles',flush=True)
    return q
rgb=lambda h:[int(h[i:i+2],16) for i in (1,3,5)]
# ---------- textures : blocs unis, écrits directement
def b565(c): r,g,b=c; return round(r/255*31)<<11|round(g/255*63)<<5|round(b/255*31)
def bloc(c,f): a=lambda v:struct.pack('<BB6x',v,v); k=struct.pack('<HHI',b565(c[:3]),b565(c[:3]),0) if f!='BC5' else b''; return k if f=='BC1' else a(c[3])+k if f=='BC3' else a(c[0])+a(c[1])
def dds(p,colonnes,taille,f):
    """image faite de colonnes unies de 16 px (ou d'une seule teinte), avec tous ses niveaux"""
    o=b''; n=taille.bit_length(); cols=np.array(colonnes,float)
    for k in range(n):
        w=max(1,(taille>>k)//4 or 1); q=[cols[min(len(cols)-1,int((x+.5)/w*len(cols)))] if w>=len(cols) else cols[int(x*len(cols)/w):max(int((x+1)*len(cols)/w),int(x*len(cols)/w)+1)].mean(0) for x in range(w)]; o+=b''.join(bloc([int(round(v)) for v in c],f) for c in q)*w
    cc,t=dict(BC1=(b'DXT1',8),BC3=(b'DXT5',16),BC5=(b'BC5U',16))[f]
    open(p,'wb').write(struct.pack('<4s7I44x',b'DDS ',124,0xA1007,taille,taille,(taille//4)**2*t,0,n)+struct.pack('<2I4s5I',32,4,cc,0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)+o)
def dds_ombre(p,colonnes):
    """métal, brillance, occlusion : une colonne par matière, dégradé d'occlusion sur les premières rangées (BC1, un dégradé vertical par bloc)"""
    o=b''; n=Q.TAILLE.bit_length(); c=np.array(colonnes,float); ao=np.ones(Q.TAILLE); ao[:Q.RANGS]=np.clip((np.arange(Q.RANGS)-.5)/(Q.RANGS-2),0,1)
    for k in range(n):
        t=Q.TAILLE>>k; w=max(1,t//4); a=ao.reshape(t,-1).mean(1) if t>=4 else np.ones(4); q=[c[min(len(c)-1,int((x+.5)/w*len(c)))] if w>=len(c) else c[int(x*len(c)/w):int((x+1)*len(c)/w)].mean(0) for x in range(w)]
        for y in range(w):
            for m in q:
                h,b=(b565([*[int(round(v)) for v in m[:2]],int(round(255*z))]) for z in (a[4*y],a[4*y+3])); lig=(0,2,3,1)
                if h<b: h,b,lig=b,h,(1,3,2,0)
                if h==b: lig=(0,0,0,0)
                o+=struct.pack('<HH4B',h,b,*[v*0x55 for v in lig])
    open(p,'wb').write(struct.pack('<4s7I44x',b'DDS ',124,0xA1007,Q.TAILLE,Q.TAILLE,(Q.TAILLE//4)**2*8,0,n)+struct.pack('<2I4s5I',32,4,b'DXT1',0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)+o)
# ---------- mailles
def maille(p,V,I,pli=None,relief=None):
    """pli=(x de la paroi, longueur de la moitié) : poids des deux os, 1 = cette voiture, 2 = la voisine, à parts égales au milieu du soufflet"""
    A,I=tangentes(V,I,relief)
    if pli: v=.5*np.clip(abs(A[:,0]-pli[0])/pli[1],0,1); z=np.zeros_like(v); A=np.c_[A,1+.999*(1-v),2+.999*v,z,z]
    I=I.reshape(-1).astype('<u4'); b=b''; va={}
    for nom,a in (('position',A[:,:3]),('normal',A[:,3:6]),('uv0',A[:,6:8]),('tangent',A[:,8:12]),*([('jointWeights',A[:,12:])] if pli else [])): a=np.ascontiguousarray(a,'<f4'); va[nom]=dict(count=a.nbytes,numComp=a.shape[1],offset=len(b)); b+=a.tobytes()
    ix={nom:dict(count=I.nbytes,offset=len(b)) for nom in va}; b+=I.tobytes()
    open(p,'w',encoding='utf8',newline='\n').write(T.data(dict(subMeshes=[dict(indices=ix)],vertexAttr=va))); open(p+'.blob','wb').write(b); return len(I)//3
# ---------- matières
def sa(s,f,rg=0): return dict(fragmentSamplers={s:dict(fileName=f'tex/{f}.dds',**(dict(redGreen=True) if rg else {}),type='TWOD',wrapS='REPEAT',wrapT='REPEAT')})
fp=lambda **k:dict(fragmentProperties=[k])
def matieres(D,mr):
    e=lambda n,t,**p:open(f'{D}/mat/{n}.mtl','w',encoding='utf8',newline='\n').write(T.data(dict(__version='',order=0,params=p,type=t))); com=lambda a='palette',m='palette_mga',r='plat':dict(map_albedo=sa('albedoTex',a),map_metal_gloss_ao=sa('metalGlossAoTex',m),map_normal=sa('normalTex',r,1),texcoord_scale=fp(texCoordScale=1))
    # Caisse colorable par le joueur : seul le bleu change (masque noir dans teinte.dds), comme les bandes des trains du jeu. albedoScales : la formule du jeu rend la couleur choisie telle quelle quand échelle × (min + max) / 2 du bleu vaut 0,5.
    # Même matière que les trains du jeu ; saleté et rouille selon l'âge : usure_rames.py.
    b=[(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in (c/255 for c in Q.rgb(Q.PAL['bleu'][0]))]; sh=lambda s,f,rg=0:dict(fragmentSamplers={s:dict(fileName=f'::/vehicle/shared/mat/tex/{f}.dds',**(dict(redGreen=True) if rg else {}),type='TWOD',wrapS='REPEAT',wrapT='REPEAT')})
    joueur=dict(color_blend=fp(albedoScales=[round(1/(min(b)+max(b)),3),0],colors=[[-1,-1,-1],[-1,-1,-1]]),dirt_rust=fp(**US.MATIERE),map_cblend_dirt_rust=sa('cblendDirtRustTex','teinte'),map_dirt=sh('dirtTex','dirt_albedo'),map_dirt_normal=sh('dirtNormalTex','dirt_normal',1),map_rust=sh('rustTex','rust_albedo'),map_rust_normal=sh('rustNormalTex','rust_normal',1))
    e('caisse','PHYSICAL_NRML_MAP_CBLEND_DIRT',light_receiver=fp(isLegacyMaterial=False,disableShadowMapWrite=True,lightMask=2),**com('caisse','caisse_mga'),**{**joueur,'map_cblend_dirt_rust':sa('cblendDirtRustTex','caisse_usure')}); e('dehors','PHYSICAL_NRML_MAP_CBLEND_DIRT',light_receiver=fp(isLegacyMaterial=False,lightMask=2),**com(),**joueur); e('salle','PHYSICAL_NRML_MAP',light_receiver=fp(isLegacyMaterial=False,lightMask=32),**com())
    e('soufflet','SKINNING_PHYS_NRML_MAP_CBLEND_DIRT',light_receiver=fp(isLegacyMaterial=False,lightMask=2),**{k:v for k,v in com().items() if k!='texcoord_scale'},**joueur)      # matière du soufflet du Citaro du jeu : il se salit ; avant, le toit entre deux voitures restait propre et bleuté (vu en jeu, révision 15)
    e('tissu','PHYSICAL_NRML_MAP',light_receiver=fp(isLegacyMaterial=False,lightMask=32),**com('tissu','tissu_mga','tissu_relief'))
    e('verre','PHYS_TRANSPARENT_NRML_MAP',alpha_test=fp(cutout=False,disableDepthAndNormalWrite=True,sorted=True),light_receiver=fp(isLegacyMaterial=False,lightMask=2),map_albedo_opacity=sa('albedoOpacityTex','verre'),map_metal_gloss_ao=sa('metalGlossAoTex','verre_mga'),map_normal=sa('normalTex','plat',1))
    for n,m in (('marques',2),('pictos',32)): e(n,'PHYS_TRANSPARENT_NRML_MAP',alpha_test=fp(cutout=True,sorted=False),light_receiver=fp(isLegacyMaterial=False,lightMask=m),map_albedo_opacity=sa('albedoOpacityTex','marques'),map_metal_gloss_ao=sa('metalGlossAoTex','marques_mga'),map_normal=sa('normalTex','plat',1))      # images découpées, comme les logos du MP14
    # Le jeu double l'exposition la nuit (hdrExposureNight = 2) : deux matières qui se relaient, pour un aspect égal à toute heure (demande de l'utilisateur, 28/12/2026).
    # Bandeaux de la salle : toujours leur aspect de nuit, même blanc neutre que les lampes, 4 500 K tels que l'œil les voit. Anneau de face : toujours son aspect de jour, la lumière sur la voie vient des phares.
    # Fenêtres au loin : seulement la nuit ; clarté du pare-brise vu de près, mesurée en jeu le 29 décembre 2026 (révisions 12 et 4 : 3,5 à 5 fois trop fort).
    e('fenetres','EMISSIVE',emissive_scale=fp(emissiveScale=[.052,.0504,.0484],fromTime=JOUR[1],toTime=JOUR[0]),light_receiver=fp(isLegacyMaterial=True,lightMask=2),map_emissive=dict(fragmentSamplers=dict(emissiveTex=dict(fileName='tex/lumiere.dds',type='TWOD'))),polygon_offset=fp(factor=-2,units=-2))
    for n,c,kj,kn in (('lumiere',[1.1,1.067,1.023],2,1),('signal',[1.5,.36,.03],1,None),('feux_blancs',[.85,.83,.8],1,.42),('feux_rouges',[1.05,.025,.015],1,.42)):      # face : 1,45 et 1,7 éblouissaient, avec un halo (utilisateur, 29/12/2026) ; l'écran sature au blanc à 0,87 (formule toneMap du jeu), le reste partait en halo ; la nuit, 0,42 × l'exposition doublée reste dessous
        for x,k,(a,b) in (('',kj,JOUR if kn else (0,24)),*([('_nuit',kn,JOUR[::-1])] if kn else [])): e(n+x,'EMISSIVE',emissive_scale=fp(emissiveScale=[round(v*k,4) for v in c],fromTime=a,toTime=b),light_receiver=fp(isLegacyMaterial=True,lightMask=2),map_emissive=dict(fragmentSamplers=dict(emissiveTex=dict(fileName='tex/lumiere.dds',type='TWOD'))),polygon_offset=fp(factor=-2,units=-2))
def souple(D):
    for n,m in (('passage',32),): open(f'{D}/mat/{n}.mtl','w',encoding='utf8',newline='\n').write(T.data(dict(__version='',order=0,params=dict(color_blend=fp(albedoScales=[1.2,0,0,0],colors=[[-1,-1,-1]]*4),light_receiver=fp(isLegacyMaterial=False,lightMask=m),map_albedo=sa('albedoTex','palette'),map_cblend=sa('cblendTex','sans_teinte'),map_metal_gloss_ao=sa('metalGlossAoTex','palette_mga')),type='SKINNING_PHYS_CBLEND4')))      # même matière que le soufflet de l'ETR 450 du jeu
def textures(D,mr):
    c=Q.palette('mr' if mr else 'mrv'); x=lambda n,q,t,f:dds(f'{D}/mat/tex/{n}.dds',q,t,f)
    x('palette',[rgb(a) for a,_,_ in c],Q.TAILLE,'BC1'); dds_ombre(f'{D}/mat/tex/palette_mga.dds',[[255*m,255*(1-r),255] for _,r,m in c]); x('plat',[[128,128]],64,'BC5'); x('verre',[rgb('#22333D')+[115]],64,'BC3'); x('verre_mga',[[0,240,255]],64,'BC1'); x('lumiere',[[255,255,255]],64,'BC1'); x('marques_mga',[[0,150,255]],64,'BC1'); x('sans_teinte',[[255,255,255,255]],64,'BC3')
    from dds import dds as compresse                                   # encodeur commun à tous les trains, comme pour le tissu du MI20
    from PIL import Image; f_='mr' if mr else 'mrv'; ca,cm=US.aplats(f_)
    for n,i in (('caisse',ca),('caisse_mga',cm),('caisse_usure',Image.fromarray(US.feuille())),('teinte',Image.fromarray(US.colonnes(f_)))): compresse(i,f'{D}/mat/tex/{n}.dds','BC1')
    TI.famille('mr' if mr else 'mrv'); a,r=TI.images(); compresse(a,f'{D}/mat/tex/tissu.dds','BC1'); compresse(r,f'{D}/mat/tex/tissu_relief.dds','BC5'); from PIL import Image; m_=np.zeros((64,64,3),'u1'); m_[:]=(0,36,222); m_[TI.HAU*64//TI.FAB:]=(0,70,235); compresse(Image.fromarray(m_),f'{D}/mat/tex/tissu_mga.dds','BC1')      # brillance du velours du MI20 ; occlusion : moyenne calculée sur les sièges (0,87)
# ---------- voitures
trad=lambda n,q:X.PROPRE[n] if q=='NAME' and n in X.PROPRE else T.L(f'_("{X.CLE(n,q)}")')      # MR3V et MR6V : noms écrits tels quels, choix de l'utilisateur
SA='::/vehicle/shared/ani/'
def nd(n,m,mat,pos=(0,0,0),ani=None,enf=None): return T.noeud(n,f'msh/{m}.msh',[f'mat/{mat}.mtl'],pos,enf,ani)
def voisine(cle):
    """distances des deux bogies de la voiture voisine depuis le milieu du soufflet ; toutes les voitures MR se valent, l'extrémité MRV touche la remorque et inversement"""
    f=T.JEU[cle]['f']; o=G.voiture(f,'E' if (f=='MRV' and T.JEU[cle]['t']=='I') else 'I'); m=o['arr']-o['intercirc']/2; return sorted(b-m for b in o['bogies'])
def pli(k,dos):
    if '|souffl' not in k and '|passage' not in k: return None
    g=G.voiture('MR6' if dos=='gpe_mr' else 'MRV','E' if k.startswith('extremite') else 'I'); return (g['arr'] if k.endswith('ar') else g['av'],g['intercirc']/2)
def voiture(cle,Z):
    dos_mr=cle.startswith('gpe_mr/'); j=T.JEU[cle]; car=cle.split('_')[-1]; g=G.voiture(j['f'],j['t']); d=T.modele(cle); md=d['metadata']; h=g['largeur']/2; pl=g['plancher']; r=g['roue']/2; tete=bool(g['nez']); evt=lambda k:{f'{k}_{o}':T.ref(f'{SA}{k}_{o}.ani') for o in ('on','off')}
    def f(n,l):                                          # maille du niveau l, ou celle du dernier niveau plus proche
        q=[int(x) for k in Z for m,x in [k.rsplit('_l',1)] if m==n and int(x)<=l]; return f'{n.replace("|","_")}_l{max(q)}' if q else None
    fixes=[n for n in MAT if f(f'{car}|{n}',9)]; plis=[f'{n}_{b}' for n in ('soufflet','passage') for b in ('ar','av') if f(f'{car}|{n}_{b}',9)]; feux=[n for n in fixes if n.startswith('feux')]
    def relais(x): return [x,{**x,'name':x['name']+'_nuit','materials':[x['materials'][0].replace('.mtl','_nuit.mtl')]}]
    def feu(n,l): return nd(n,f(f'{car}|loin_{n}',l) or f(f'{car}|{n}',l),MAT[n],ani=evt(dict(feux_blancs='front_forward_parts',feux_rouges='back_backward_parts')[n]))
    def souffle(n,l): return dict(children=[T.noeud(f'{n}_{o}') for o in ('ici','voisine')],name=n,skin=f'msh/{f(f"{car}|{n}",l)}.msh',skinMaterials=[f'mat/{n.split("_")[0]}.mtl'],transf=T.tr())      # os 1 : cette voiture ; os 2 : la voisine
    def niveau(l):
        if l>2: return [T.noeud('voiture_grp',enf=[nd('voiture',f(f'{car}|voiture{l}',l),'dehors')]+([nd('fenetres',f(f'{car}|fenetres',l),'fenetres')]+[y for n in feux for y in relais(feu(n,l))]))]+([souffle(n,l) for n in plis if n[:8]=='soufflet'] if l==3 else [])      # fenêtres et anneau jusqu'à 1 600 m : absents du dernier niveau, la rame s'éteignait d'un coup à 400 m (vu en jeu, révisions 13 et 5)
        fx=lambda v:[nd(n,f(f'{car}|{n}',l),MAT[n]) for n in fixes if n not in feux and (MAT[n]=='verre')==v and (l==0 or n not in ('salle_fin','salle_cachee','tissu','pictos'))]; c=[y for x in fx(False) for y in (relais(x) if x['name'] in RELAIS else [x])]+[y for n in feux for y in relais(feu(n,l))]; bog=[]
        for i,b in enumerate(g['bogies'],1): m_='bogie_tete' if tete and i==2 and f('bogie_tete',l) else 'bogie_ar' if tete and i==1 and f('bogie_ar',l) else 'bogie'; bog.append(nd(f'bogie{i}',f(m_,l),'dehors',(b,0,0),enf=[nd(f'essieu{2*i-1+k}',f('essieu',l),'dehors',(m*g['empattement']/2,0,r)) for k,m in enumerate((1,-1))]))
        for i,p in enumerate(g['portes'],1):
            for s,k,cote in ((1,'g','left'),(-1,'d','right')):
                for m,x in ((1,'av'),(-1,'ar')):
                    an={e:T.ref(f'ani/{"open" if e.startswith("open") else "close"}_{cote}_{x}.ani') for e in (f'open_doors_{cote}',f'close_doors_{cote}','open_all_doors','close_all_doors')}; v=f'vantail_{k}_{x}'; n=f'porte{i}_{k}_{x}'
                    c.append(nd(n,f(v,l),'caisse',(p+m*g['vantaux']/4,s*h,0),an,[nd(n+'_dedans',f(v+'_dedans',l),'salle'),nd(n+'_vitre',f(v+'_vitre',l),'verre'),nd(n+'_marque',f(v+'_marque',l),'marques')]+([nd(n+'_mains',f(v+'_mains',l),'pictos')] if l==0 else [])))
        return [T.noeud('voiture_grp',enf=c+fx(True))]+bog+[souffle(n,l) for n in plis if l<2 or n[:8]=='soufflet']      # la caisse tient sur ses pivots, comme front_body_grp de l'ETR 450
    fb=[dict(group='voiture_grp',offset=0,position=b) for b in sorted(g['bogies'],reverse=True)]; q=g['intercirc']/2; vo=voisine(cle)
    for n in plis: s=-1 if n.endswith('ar') else 1; x=g['arr']-q if s<0 else g['av']+q; fb+=[dict(group=f'{n}_ici',offset=0,position=b) for b in sorted(g['bogies'],reverse=True)]+[dict(group=f'{n}_voisine',offset=0,position=round(b,4)) for b in sorted((x+s*v for v in vo),reverse=True)]
    rac=lambda e:T.noeud('RootNode',enf=e)
    d['lods']=[dict(node=rac(niveau(l)),visibleFrom=a,visibleTo=b) for l,(a,b) in zip(SOURCE,LODS)]
    ap=fb[:2]; ext=ap+[f_ for f_ in fb if f_['group'].startswith('soufflet')]; md['railVehicle']=dict(config=dict(axles=[f'essieu{i}' for i in range(1,5)],fakeBogies=[fb,fb,ext,ap])); nom=X.VOITURE[cle.split('/')[1]]
    md['description']=dict(name=trad(nom,'NAME'),description=trad(nom,'DESCRIPTION')); md['versioning']=dict(__version='_v12'); md['transformatorConfig']['skipFromLod']=len(LODS)      # niveau à partir duquel le jeu n'anime plus : à 2, comme les trains du jeu à trois niveaux, les feux rouges restaient allumés aux deux bouts au-delà de 60 m
    for l in md['lightSourceList']['lights']: l['meshId']='salle' if l['meshId']=='amenagement' else l['meshId'].replace('_avant','')
    md['lightSourceList']['lights']=[y for l in md['lightSourceList']['lights'] for y in ([l] if l['meshId']!='salle' else [dict(l,fromTime=JOUR[1],toTime=JOUR[0]),dict(l,strength=round(l['strength']*K_JOUR,3),fromTime=JOUR[0],toTime=JOUR[1])])]      # salle : même aspect jour et nuit
    a,b=[list(d['boundingInfo'][k]) for k in ('bbMin','bbMax')]      # la boîte englobante contient la portée des lumières, comme sur les trains du jeu
    for l in md['lightSourceList']['lights']:
        p=l['transf'][12:15]; r=l['radius']
        if l['type']=='CYLINDRICAL': l['visibleTo']=min(l['visibleTo'],LODS[1][1]); l['fadeOutStart']=min(l['fadeOutStart'],l['visibleTo']-5); u=[-l['length']/2-r,-r,-r]; v=[-x for x in u]      # la salle n'existe que de près
        else: t=r*np.sin(np.radians(l['angleMax'])); u=[0,-t,-t]; v=[r,t,t]
        a=[round(float(min(x,y+z)),2) for x,y,z in zip(a,p,u)]; b=[round(float(max(x,y+z)),2) for x,y,z in zip(b,p,v)]
    d['boundingInfo']=dict(bbMin=a,bbMax=b)
    if not j['mot']: md['transportVehicle']['engineTransportModes']=[]
    fa=cle.split('/')[0]; md['soundConfig']=dict(soundSet=dict(name=f"{X.F[FAM[fa]]['id']}::/vehicle/train/{SORT[fa]}/sound/gpe_{'motrice' if j['mot'] else 'remorque'}.snd"))
    deb=(A if dos_mr else AV).debout(dict(mr_extremite='E',mr_remorque='R',mr_motrice='M',mrv_extremite='E',mrv_remorque='R')[cle.split('/')[1]])
    md['seatProvider']['seats']=[{**s,'group':'salle'} for s in md['seatProvider']['seats']]+[dict(animation='idle',group='salle',transf=T.tr(x,y,pl,q)) for x,y,q in deb]
    # caméra avant : devant la vitre, 10 cm au-delà du nez (demande de l'utilisateur, 29/12/2026)
    oeil=lambda x,y,z,cap,fov=60:dict(fov=fov,group='voiture_grp',noTransf=False,transf=T.tr(x,y,z,cap)); md['cameraConfig']=dict(positions=([oeil(g['nez']+.1,0,2.6,0,72)] if tete else [])+[oeil(g['portes'][0]-.9,0,2.75,0),oeil(g['portes'][1],-.75,2.6,90)])
    return d
def main():
    tri={}
    for dos,npz in (('gpe_mr','mailles_mr'),('gpe_mrv','mailles_mrv')):
        if not os.path.exists(f'{SRC}/{npz}.npz'): print('absent :',npz); continue
        MOD=dossier(dos); tri.clear()
        if dos=='gpe_mr' and os.path.exists(MOD): shutil.rmtree(MOD)
        D=f'{MOD}/content/vehicle/train/{SORT[dos]}'; [os.makedirs(f'{D}/{x}') for x in ('mat/tex','msh','ani','icons')]; fam_=FAM[dos]; planche,cases=MQ.image(fam_); q=MQ.poser(loin(dict(np.load(f'{SRC}/{npz}.npz'))),fam_,np.load(f'{SRC}/detail_{fam_}.npz'),cases); q=US.poser(fermetures(bords(q),fam_=='mr')); Z=[k[:-2] for k in q if k.endswith('#V') and utile(k[:-2])]
        for k in Z: tri[dos,k]=maille(f"{D}/msh/{k.replace('|','_')}.msh",q[k+'#V'],q[k+'#I'],pli(k.rsplit('_l',1)[0],dos),(lambda u:np.ones(len(u),bool)) if '|tissu' in k else None)
        if dos=='gpe_mr': couleur_mod.ecrire(os.path.dirname(os.path.dirname(os.path.dirname(D))),X.F[FAM[dos]]['id'],f'vehicle/train/{SORT[dos]}')      # un seul script pour toutes les rames du mod
        sons_mod.ecrire(D,X.F[FAM[dos]]['id'],f'/vehicle/train/{SORT[dos]}',FAM[dos]); textures(D,dos=='gpe_mr'); MQ.dds_(planche,f'{D}/mat/tex/marques.dds'); planche.save(os.path.join(G.RACINE,'maquettes/textures',f'marques_{fam_}.png')); matieres(D,dos=='gpe_mr'); souple(D)
        for f in glob.glob(os.path.join(T.D,'content/vehicle/train',dos,'ani','*.ani')): shutil.copy(f,f'{D}/ani')
        for cle in T.JEU:
            if cle.startswith(dos+'/'): open(f"{D}/{cle.split('/')[1]}.mdl",'w',encoding='utf8',newline='\n').write(T.data(voiture(cle,Z)).replace('voiture_grp',GRP[dos]))
        if dos=='gpe_mr':      # fiche de menu, jamais vendue : elle donne son nom au groupe de la boutique (multipleUnitOnly et filterTags vides, déjà ceux des voitures)
            m=voiture('gpe_mr/mr_extremite',Z); m['metadata']['description']=dict(name=X.GROUPE,description=trad('metropolis','DESCRIPTION')); open(f'{D}/metropolis.mdl','w',encoding='utf8',newline='\n').write(T.data(m).replace('voiture_grp',GRP[dos]))
        for k,v in T.RAMES.items():
            if not k.startswith(dos+'/'): continue
            n=k.split('/')[1]; open(f'{D}/{n}.mu.lua','w',encoding='utf8',newline='\n').write(T.data(dict(vehicles=[dict(name=a+'.mdl',forward=bool(s)) for a,s in v],name=trad(n,'NAME'),desc=trad(n,'DESCRIPTION'),filterTags=['default'],groupFileName=X.F['mr']['id']+'::/vehicle/train/mr/metropolis.mdl')))
        [icones.poser(cle.split('/')[1],f'{D}/icons') for cle in [*T.JEU]+['gpe_mr/metropolis'] if cle.startswith(dos+'/')]      # faites par le Model Editor : icones.py
        j=lambda p,o:(os.makedirs(os.path.dirname(f'{MOD}/{p}'),exist_ok=True),open(f'{MOD}/{p}','w',encoding='utf8',newline='\n').write(json.dumps(o,indent=2,ensure_ascii=False))); fa='mr'
        j('mod.json',dict(modId=X.F[fa]['id'],revision=X.F[fa]['revision'],severityAdd='None',severityRemove='Warning')); j('_metadata/modinfo.json',X.fiche()); j('strings.json',X.chaines())
        for im_,src_ in enumerate(('images/0','images/1','images/2','images/3')):
            if os.path.exists(f'{COUV}/{src_}.png'): shutil.copy(f'{COUV}/{src_}.png',f'{MOD}/_metadata/{im_}.png')      # couverture ; mod.io_fileid.txt, écrit par le jeu à la première publication, est à ranger au même endroit
        if os.path.exists(f'{COUV}/tf3/mod.io_fileid.txt'): shutil.copy(f'{COUV}/tf3/mod.io_fileid.txt',f'{MOD}/_metadata/mod.io_fileid.txt')
        fs=sorted(os.path.relpath(p,f'{MOD}/content').replace('\\','/') for p in glob.glob(f'{MOD}/content/**/*',recursive=True) if os.path.isfile(p)); j('_content.json',dict(archives=None,files=fs)); print(X.F[fa]['id'],len(fs),'fichiers,',sum(os.path.getsize(f'{MOD}/content/{f}') for f in fs)//1024,'Ko,',sum(tri.values()),'triangles distincts')
if __name__=='__main__': main()
