"""Range les voitures détaillées (maquettes) en pièces du jeu, un .npz par famille, pour alleger_rames.py.
blender -b --factory-startup -P export_detail.py -- MR|MRV DOSSIER
Repère de chaque voiture : X + vers le nez, Z 0 = rail. Pièces : voiture|nom ; portes, bogies et essieux dans le repère de leur pivot."""
import bpy, bmesh, sys, os, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geometrie as G, tissu_idfm as TI
from export_volumes import lire, FIL
fam,dos=sys.argv[sys.argv.index('--')+1:][:2]; B=os.path.join(G.RACINE,'maquettes')
CARS=dict(MR=dict(extremite='MR_motrice_extremite',motrice='MR_motrice_intermediaire',remorque='MR_remorque'),MRV=dict(extremite='MRV_motrice_extremite',remorque='MRV_remorque'))[fam]; F='MR6' if fam=='MR' else 'MRV'
S={}
def mettre(nom,P,N,k):
    if len(P): S.setdefault(nom,[]).append((P,N,k))
def ouvrir(f): bpy.ops.wm.open_mainfile(filepath=os.path.join(B,f+'.blend')); return {o.name:o for o in bpy.data.objects if o.type=='MESH'}
def grands(P,mini=1.6):
    """triangles des morceaux larges d'au moins 1,6 m : ni essuie-glace, ni caméra"""
    _,g=np.unique(np.round(P.reshape(-1,3)*2e3),axis=0,return_inverse=True); g=g.reshape(-1,3); e=np.arange(g.max()+1)
    while True:
        m=e[g].min(1); f=e.copy(); np.minimum.at(f,g.ravel(),np.repeat(m,3)); f=f[f]
        if (f==e).all(): break
        e=f
    c=e[g[:,0]]; a=np.full((len(e),3),9e9); b=-a; np.minimum.at(a,c,P.min(1)); np.maximum.at(b,c,P.max(1)); return ((b-a)[:,1]>mini)[c]
def interieure(P,N,e):
    """peau noire tournée vers l'intérieur, à la distance e ; sans les facettes que le décalage retourne"""
    Q=P[:,::-1]-N[:,::-1]*e; n=lambda T:np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a,b=n(P),n(Q); k=-(a*b).sum(1)>.5*np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1); k&=grands(P); return Q[k],-N[k][:,::-1],np.full(k.sum(),'noir')
def tissu(m):
    """triangles garnis de tissu, avec leurs coordonnées dans la planche (v compté depuis le haut), dans l'ordre de lire()"""
    P,N,k=lire(m); u=np.empty(2*len(m.loops)); m.uv_layers['tissu'].data.foreach_get('uv',u); L=np.array([t.loops for t in m.loop_triangles]); v=np.empty(3*len(m.vertices)); m.vertices.foreach_get('co',v); Q=v.reshape(-1,3)[np.array([t.vertices for t in m.loop_triangles])]
    U=u.reshape(-1,2)[L][np.linalg.norm(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]),axis=1)>1e-9]; U[...,1]=1-U[...,1]; w=np.isin(k,TI.DESSIN); return P[w],N[w],k[w],U[w]
UV={}
for car,f in CARS.items():
    O=ouvrir(f); g=G.voiture(F,'E' if car=='extremite' else 'I')
    for n,o in sorted(O.items()):
        P,N,k=lire(o.data); b=n.split('.')[0]
        if b.startswith('porte'):
            if not b.startswith('porte1_'): continue
            _,s,a=b.split('_'); q=k=='verre'; d=np.isin(k,('paroi','coque'))
            for nom,w in ((f'vantail_{s}_{a}',~q&~d),(f'vantail_{s}_{a}_dedans',d),(f'vantail_{s}_{a}_vitre',q)): S[nom]=[(P[w],N[w],k[w])]
        elif 'essieu' in b: S['essieu']=[(P,N,k)]
        elif b.startswith('bogie'): S['bogie_tete' if car=='extremite' and o.location.x>0 else 'bogie_ar' if car=='extremite' and fam=='MRV' else 'bogie']=[(P,N,k)]
        elif b in ('baies','pare_brise'):
            if b=='pare_brise': mettre(f'{car}|pare_brise',P,N,k); continue
            for c,w in (('g',P[...,1].mean(1)>0),('d',P[...,1].mean(1)<0)): mettre(f'{car}|vitres_{c}',P[w],N[w],k[w])
        elif b=='pantographe_replie': continue
        elif b=='pantographe_leve': z0=g['z']['toit']+.1; u=P[...,2]>z0; P[...,2][u]=z0+(P[...,2][u]-z0)*(FIL-z0)/(P[...,2].max()-z0); mettre(f'{car}|pantographe',P,N,k)
        elif b.startswith('anneau_'): mettre(f'{car}|feux_'+('blancs' if b.endswith('avant') else 'rouges'),P+.005*N,N,k); mettre(f'{car}|loin_feux_'+('blancs' if b.endswith('avant') else 'rouges'),P+.03*N,N,k)      # 5 mm devant l'anneau éteint
        elif b=='int_pupitre': mettre(f'{car}|salle_cachee',P,N,k)      # sous le capot : ni trié ni ombré, sinon il disparaîtrait
        elif b=='int_details': mettre(f'{car}|salle_fin',P,N,k)      # motif du sol, traits du tissu, boutons : premier niveau seulement
        elif b.startswith('int_'):
            w=k=='led_int'; ora=k=='orange'; mettre(f'{car}|lumieres',P[w],N[w],k[w]); mettre(f'{car}|signal',P[ora],N[ora],k[ora]); w|=ora; mettre(f'{car}|salle',P[~w],N[~w],k[~w])      # intérieur détaillé
            if b=='int_sieges': T=tissu(o.data); mettre(f'{car}|tissu',*T[:3]); UV[f'{car}|tissu#U']=T[3]      # premier niveau : dessin du tissu ; plus loin, sa teinte moyenne dans « salle »
        elif b=='caisse': w=k=='paroi'; mettre(f'{car}|caisse',P[~w],N[~w],k[~w]); mettre(f'{car}|salle',P[w],N[w],k[w])
        elif b=='carenages' and fam=='MRV': w=k=='gris_clair'; mettre(f'{car}|nez',P[w],N[w],k[w]); mettre(f'{car}|dehors',P[~w],N[~w],k[~w])      # le bas du flanc se voit de loin, comme le nez
        else:
            mettre(f'{car}|'+('nez' if b in ('nez','masque','joint_cabine','feux_position','anneau') else 'dehors'),P,N,k)
            if b in ('nez','masque'): w=(k!='joint')&(N[:,0,2]>-.7); mettre(f'{car}|doublure',*interieure(P[w],N[w],.05))      # le jeu ne dessine pas l'arrière des faces ; 5 cm : la simplification ne la fait pas ressortir. Ni joints ni retours de lèvre : décalés, ils perceraient la peau
# raccord : coupé au milieu, une moitié par voiture, en tranches pour plier dans les courbes
O=ouvrir(fam+'_raccord'); d=G.v((G.MR6 if fam=='MR' else G.MRV)['intercirc'])/2; me=O['raccord'].data; bm=bmesh.new(); bm.from_mesh(me)
for x in np.linspace(-d,d,13)[1:-1]: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-5,plane_co=(x,0,0),plane_no=(1,0,0))
bm.to_mesh(me); bm.free(); P,N,k=lire(me); m=P[...,0].mean(1); dans=np.isin(k,('grille','sol','anthra','acier_sat'))      # dedans du passage
for cote,w,bout in (('plus',m>0,'ar'),('moins',m<0,'av')):       # côté + du raccord : bout arrière d'une voiture ; côté − : bout avant de la suivante
    for car in CARS:
        g=G.voiture(F,'E' if car=='extremite' else 'I')
        if bout=='av' and g['nez']: continue
        q=P[w].copy(); q[...,0]+=g['arr']-d if bout=='ar' else g['av']+d
        for nom,v in (('soufflet',~dans[w]),('passage',dans[w])): mettre(f'{car}|{nom}_{bout}',q[v],N[w][v],k[w][v])
D={}
for n,v in S.items(): D[n+'#P'],D[n+'#N'],D[n+'#K']=[np.concatenate([x[i] for x in v]) for i in (0,1,2)]
np.savez_compressed(os.path.join(dos,'detail_'+fam.lower()+'.npz'),**D,**UV); print('DETAIL',fam,{n:len(D[n+'#P']) for n in S}); print('MATIERES',sorted({str(x) for n in S for x in np.unique(D[n+'#K'])}))
