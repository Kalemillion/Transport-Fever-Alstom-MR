"""Appelé par blender_maquettes.py (option essai DOSSIER) : range les maillages des maquettes en pièces du jeu, un .npz par famille.
Le jeu ne dessine pas l'arrière des faces : ajoute l'envers des abouts et du nez, les tableaux des baies et portes, et un demi-soufflet par bout."""
import os, math, numpy as np, bpy
from mathutils import Matrix
FIL=5.90                                                # hauteur de l'archet : celle du Z58000, vue en jeu
CIBLE=dict(caisse='caisse',nez='dehors',masque='dehors',anti_chevauchement='dehors',attelage='dehors',toiture='dehors',coffres='dehors',amenagement='salle',sieges='salle',baies='vitres',pare_brise='pare_brise',led_avant='feux_blancs',led_arriere='feux_rouges',pantographe_leve='pantographe')
def lire(m,X=None):
    """triangles : positions, normales par coin, nom de matière"""
    m.calc_loop_triangles(); T=m.loop_triangles; n=len(T); v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    cn=np.array([c.vector for c in m.corner_normals]); I=np.array([t.vertices for t in T]); L=np.array([t.loops for t in T]); P=v[I]; N=cn[L]; k=np.array([m.materials[m.polygons[t.polygon_index].material_index].name for t in T])
    if X is not None: X=np.array(X); P=P@X[:3,:3].T+X[:3,3]; N=N@X[:3,:3].T
    a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-9; return P[a],N[a],k[a]
def exporter(B,cache,dos):
    S={}
    def mettre(nom,P,N,k): S.setdefault(nom,[]).append((P,N,k))
    def quads(nom,Q,vers=None,k=None):
        """quadrilatères orientés vers le point donné"""
        P=[];K=[]
        for q,c in Q:
            q=np.array(q,float); n=np.cross(q[1]-q[0],q[2]-q[0])
            if vers is not None and n@(np.array(vers)-q.mean(0))<0: q=q[::-1]
            P+=[q[[0,1,2]],q[[0,2,3]]]; K+=[c,c]
        P=np.array(P); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); l=np.linalg.norm(n,axis=1); ok=l>1e-9; P,n,l=P[ok],n[ok],l[ok]; mettre(nom,P,np.repeat((n/l[:,None])[:,None],3,1),np.array(K)[ok])
    for (typ,panto),(parts,l1,l2) in cache.items():
        g=B.G.voiture(B.fam,typ); car='extremite' if typ=='E' else 'motrice' if panto else 'remorque'; f=g['famille']; Z=g['z']; pl=g['plancher']
        for co,n,m,p,r in parts:
            t=lire(m)
            if n.startswith('porte'):
                i,s,a=n.split('_')
                if i!='porte1': continue
                P,N,k=t; q=k=='verre'; d=k=='paroi'
                for nom,w in ((f'vantail_{s}_{a}',~q&~d),(f'vantail_{s}_{a}_dedans',d),(f'vantail_{s}_{a}_vitre',q)): S[nom]=[(P[w],N[w],k[w])]
            elif n.startswith('bogie') and '_' not in n: S['bogie']=[t]
            elif n.startswith('bogie1_axeA'): S['essieu']=[t]
            elif n.startswith('bogie1_roueA'): X=Matrix.Translation((0,p[1],0))@Matrix.Rotation(math.pi if r=='roue_m' else 0,4,'Z'); mettre('essieu_roues',*lire(m,X))
            elif n in CIBLE:
                P,N,k=t
                if n=='pantographe_leve': z0=Z['toit']+.1; u=P[...,2]>z0; P=P.copy(); P[...,2][u]=z0+(P[...,2][u]-z0)*(FIL-z0)/(P[...,2].max()-z0)
                if n=='baies':
                    for c,w in (('g',P[...,1].mean(1)>0),('d',P[...,1].mean(1)<0)): mettre(f'{car}|vitres_{c}',P[w],N[w],k[w])
                    continue
                w=k=='led_int'; mettre(f'{car}|{CIBLE[n]}',P[~w],N[~w],k[~w])
                if w.any(): mettre(f'{car}|lumieres',P[w],N[w],k[w])
                e=k=='noir' if n=='caisse' else np.ones(len(k),bool) if n in ('nez','masque') else None      # envers visible de l'intérieur
                if e is not None: mettre(f'{car}|salle',P[e][:,::-1]-N[e][:,::-1]*.004,-N[e][:,::-1],np.full(e.sum(),'paroi' if n=='caisse' else 'noir'))
        zs=sorted({z for _,z in B.F.SECTION[f]}); Y=lambda z,e: B.ysec(f,z,e)
        for a,b,c,d in B.rects(g):                      # tableaux : du trou de la tôle à celui de l'habillage
            z=[c,*[x for x in zs if c<x<d],d]
            for s in (1,-1):
                Q=[([(a,s*Y(u,0),u),(b,s*Y(u,0),u),(b,s*Y(u,.09),u),(a,s*Y(u,.09),u)],'noir') for u in (c,d)]+[([(x,s*Y(u,0),u),(x,s*Y(v,0),v),(x,s*Y(v,.09),v),(x,s*Y(u,.09),u)],'noir') for x in (a,b) for u,v in zip(z,z[1:])]
                quads(f'{car}|salle',Q,((a+b)/2,s*Y((c+d)/2,.045),(c+d)/2))
        w=g['intercirc']/2; h=g['largeur']/2-.12; zt=Z['toit']-.1; n=6                # soufflet : une moitié par voiture, découpée en tranches pour pouvoir plier
        for bout,x0,x1 in [('ar',g['arr'],g['arr']-w)]+([('av',g['av'],g['av']+w)] if not g['nez'] else []):
            L=B.Lot(); L2=B.Lot()
            for j in range(n):
                a,b=x0+(x1-x0)*j/n,x0+(x1-x0)*(j+1)/n; e=0 if j%2 else .05
                for s in (1,-1): L.box(a,b,s*(h-e),s*(h-e-.06),1.0,zt-e,'soufflet')
                L.box(a,b,-h+e,h-e,zt-.06-e,zt-e,'soufflet'); L.box(a,b,-h+e,h-e,.98,1.04,'soufflet'); L2.box(a,b,-.65,.65,pl-.05,pl,'sol'); [L2.box(a,b,s*.65,s*.70,pl,3.12,'paroi') for s in (1,-1)]; L2.box(a,b,-.7,.7,3.12,3.16,'paroi')
            mettre(f'{car}|soufflet_{bout}',*lire(L.fin('s'))); mettre(f'{car}|passage_{bout}',*lire(L2.fin('t')))
        for lv,m in ((1,l1),(2,l2)):
            mettre(f'{car}|voiture{lv}',*lire(m)); L=B.Lot(); [L.box(a,b,-h+.03,h-.03,1.0,zt,'soufflet') for a,b in [(g['arr'],g['arr']-w-.32)]+([(g['av'],g['av']+w+.32)] if not g['nez'] else [])]; B.about(L,g,g['arr'],-1); g['nez'] or B.about(L,g,g['av'],1); mettre(f'{car}|voiture{lv}',*lire(L.fin('l')))
    S['essieu']=S['essieu']+S.pop('essieu_roues'); D={}
    for n,v in S.items(): D[n+'#P'],D[n+'#N'],D[n+'#K']=[np.concatenate([x[i] for x in v]) for i in (0,1,2)]
    os.makedirs(dos,exist_ok=True); np.savez_compressed(os.path.join(dos,B.NOM.lower()+'.npz'),**D); print('ESSAI',B.NOM,{n:len(D[n+'#P']) for n in S})
