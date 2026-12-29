# -*- coding: utf-8 -*-
"""Mailles du jeu, par distance : <Trains>/.venv-mailles python alleger_rames.py DOSSIER mr|mrv   (detail_<fam>.npz de export_detail.py) -> mailles_<fam>.npz, bilan_<fam>.json
Méthode et outils de Trains/outils/mailles (visibles.py, fidele.py, simplifier.mjs, cache.py), enchaînement repris de Metros/MP14/outils/jeu/alleger.py : triangles jamais visibles retirés,
puis simplification bornée (meshoptimizer), contrôlée contre l'original (position, couleur, éclairage) et reprise là où elle est fautive."""
import sys, os, json, glob, shutil, subprocess, tempfile, pathlib, numpy as np
from concurrent.futures import ProcessPoolExecutor
ICI=pathlib.Path(__file__).resolve().parent; TR=pathlib.Path(os.environ.get('TRAINS',os.path.expanduser('~/Code/Transport_Fever/Trains'))); COM=TR/'outils/mailles'; sys.path[:0]=[str(ICI),str(COM)]
import palette_rames as Q, geometrie as G, tissu_idfm as TI, marques as MQ
BORNES=(0,25,60,80,400)      # quatre niveaux dans le mod : l0 (0 à 40 m), l1 (40 à 120 m), l3 (120 à 400 m), l4 (au-delà) ; l2 ne sert qu'aux feux vus de loin ; BORNES : distance la plus courte retenue pour chercher les faces cachées, avec une marge
# tol, n, uv : consignes de meshoptimizer ; ecart, cos : exigence de fidele.py ; petit : pièce isolée retirée ; pas : grille de contrôle (mètres)
NIV=[dict(tol=.0015,n=.010,uv=2.5,ecart=.002,cos=.90,petit=0,pas=.03),dict(tol=.020,n=.015,uv=2,ecart=.024,cos=.40,petit=.03,pas=.05),dict(tol=.025,n=.018,uv=1.7,ecart=.034,cos=.2,petit=.07,pas=.10),dict(tol=.05,n=.02,uv=1.2,ecart=.075,cos=-.2,petit=.28,pas=.2),dict(tol=.16,n=.02,uv=.7,ecart=.25,cos=-.5,petit=0,pas=.4)]
PRES=dict(mr=(dict(tol=.0035,ecart=.0045,cos=.85),dict(tol=.008,ecart=.010,cos=.65,petit=.012)),mrv=({},dict(tol=.003,ecart=.004,cos=.8,petit=0)))      # premier niveau, par famille : (toutes les pièces, salle) ; réglé sur les plafonds de 300 000 (MR6V) et 200 000 triangles
PERMIS,GRAVE=(.0012,.003,.006,.012,.03),(.00003,.0002,.0006,.002,.008); PROCS=12; TOURS=13; LIBRES=dict(nezloin_l4=(600,30),nezloin_l3=(1600,30),voiture3_l3=(7000,30))      # niveaux éloignés : triangles visés, poids des couleurs (blanc et gris sont voisins dans la palette : à 1,2 la bande blanche disparaissait) ; garde=1 : les limites de couleur ne se franchissent pas
def soude(P,N,U):
    V=np.hstack([P.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2)]); K=np.hstack([np.round(V[:,:3]*5e3),np.round(V[:,3:6]*120),np.round(V[:,6:]*1.6e4)]); _,p,i=np.unique(K,axis=0,return_index=True,return_inverse=True); I=i.reshape(-1,3); return V[p],I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
def isoles(V,I,petit):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    _,g=np.unique(np.round(V[:,:3]*1e3),axis=0,return_inverse=True); g=g.reshape(-1)[I]; n=g.max()+1; _,c=cc(coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),(n,n)),False); c=c[g[:,0]]; X=V[I][:,:,:3]
    a=np.full((c.max()+1,3),1e9); b=-a; np.minimum.at(a,c,X.min(1)); np.maximum.at(b,c,X.max(1)); q=(np.sort(b-a,1)[:,2]>petit)[c]; return I[q] if q.any() else I
IMG={}; LUM={}      # LUM : pièces ombrées, (pose, ce qui arrête la lumière, portée en mètres, sol dessous ?)
def controle(a):
    from fidele import verrous,Image
    from scipy.spatial import cKDTree
    f,d,i,tour,tex=a; V=np.fromfile(f+'.v','<f4').reshape(-1,8).astype(float); I=np.fromfile(f+'.i','<u4').reshape(-1,3).astype(int); K=np.fromfile(f+'.o','<u4').reshape(-1,3).astype(int)
    if not len(K): return f,np.unique(I),1
    if i not in IMG: IMG[i]=Image([tex],i)
    part=.12 if tour<5 else .25 if tour<9 else 1; plein=tour>=10; X=V[K]; nf=np.cross(X[:,1,:3]-X[:,0,:3],X[:,2,:3]-X[:,0,:3]); ar=np.linalg.norm(nf,axis=1); ret=((nf*X[...,3:6].sum(1)).sum(1)<0)&(ar>1e-9); L,n,g,vus=verrous(V,I,K,d['ecart'],d['uv'],d['cos'],d['pas'],part,tour,IMG[i],1. if plein else .3)
    r=ar[ret].sum()>(.001,.0015,.0015,.0015,.0015)[i]*ar.sum()      # facettes repliées : invisibles dans le jeu
    if r: g_=np.unique(np.round(V[K[ret]].reshape(-1,8)[:,:3],4),axis=0); L=np.union1d(np.asarray(L,int),np.unique(np.concatenate([np.asarray(q,int) for q in cKDTree(V[:,:3]).query_ball_point(g_,(.004,.01,.02,.04,.1)[i])])))
    tard=4 if tour>=10 and tour!=99 else 1; return f,L,max(n,1) if r or n>PERMIS[i]*vus*tard or g>max(4*(tard>1),GRAVE[i]*vus*tard) else 0
def voir(a):
    from visibles import visibles
    n,X,O,ded,loin,z=a; m,e=visibles(X,O,ded,loin); return n,z,m,e
def tourne(P,a,axe='z'):
    c,s=np.cos(a),np.sin(a); return P@(np.array([[c,s,0],[-s,c,0],[0,0,1]]) if axe=='z' else np.array([[c,0,-s],[0,1,0],[s,0,c]]))
def volume(TV,c,g): P,N,K=(TV[f'{c}|voiture1#{x}'] for x in 'PNK'); x=P[...,0]; w=(x.max(1)<g['av']+.001)&(x.min(1)<g['av']-.01) if g['nez'] else np.ones(len(P),bool); return P[w].astype(float),N[w].astype(float),K[w]
def pieces(src,fam):
    """nom -> (P, N, matières, niveaux, liste de scènes (pose de la pièce, ce qui la cache), simplifier ?)"""
    z=np.load(src); TV=np.load(src.with_name('mr6v.npz' if fam=='mr' else 'mrv.npz')); B={k[:-2]:[z[k[:-2]+c] for c in ('#P','#N','#K')] for k in z.files if k.endswith('#P')}; M={}; F='MR6' if fam=='mr' else 'MRV'
    for b in B.values(): b[0]=b[0].astype(float); b[1]=b[1].astype(float)
    for k in B:
        if k.startswith('bogie') or k.endswith('|dehors'): B[k][2]=np.where(B[k][2]=='bleu','repere',B[k][2])
    for k in [k for k in B if k.split('|')[-1] in ('dehors','salle','salle_fin')]: w=MQ.petits(*B[k],k.endswith('dehors'))[0]; B[k]=[x[w] for x in B[k]]      # vis, voyants, plaquettes : dessinés dans la planche des marquages
    CARS=[c for c in ('extremite','motrice','remorque') if c+'|caisse' in B]; geo={c:G.voiture(F,'E' if c=='extremite' else 'I') for c in CARS}; pose=lambda b,x,y=0,z=0:[b[0]+[x,y,z],b[1],b[2]]; bog=lambda c,i:B.get('bogie_tete' if c=='extremite' and i else 'bogie_ar' if c=='extremite' else 'bogie',B['bogie'])
    fixe={c:np.concatenate([B[f'{c}|{k}'][0] for k in ('caisse','salle','dehors','nez','doublure') if f'{c}|{k}' in B]) for c in CARS}
    for c in CARS:
        g=geo[c]
        for k in ('caisse','salle','dehors'): M[f'{c}|{k}']=(*B[f'{c}|{k}'],(0,1),[(None,fixe[c])],1)
        if f'{c}|salle_fin' in B and len(B[f'{c}|salle_fin'][0]): M[f'{c}|salle_fin']=(*B[f'{c}|salle_fin'],(0,),[(None,np.concatenate([fixe[c],B[f'{c}|salle_fin'][0]]))],0)
        if f'{c}|tissu' in B: M[f'{c}|tissu']=(*B[f'{c}|tissu'],(0,),[(None,fixe[c])],0)      # sièges de près, avec le dessin du tissu
        if f'{c}|salle_cachee' in B: M[f'{c}|salle_cachee']=(*B[f'{c}|salle_cachee'],(0,),None,0)      # pupitre sous son capot : gardé exprès
        if f'{c}|nez' in B: M[f'{c}|nez']=(*B[f'{c}|nez'],(0,1),[(None,fixe[c])],1); M[f'{c}|doublure']=(*B[f'{c}|doublure'],(0,1),[(None,fixe[c])],1); j=[np.concatenate(x) for x in zip(B[f'{c}|nez'],B[f'{c}|pare_brise'])]; M[f'{c}|nezloin']=(*j,(3,4),[(None,np.concatenate([fixe[c],j[0]]))],1)
        for k in ('vitres_g','vitres_d','pare_brise','lumieres','signal','feux_blancs','feux_rouges'):
            if f'{c}|{k}' in B: M[f'{c}|{k}']=(*B[f'{c}|{k}'],(0,),None,1 if k=='pare_brise' else 0)
            if f'{c}|loin_{k}' in B: M[f'{c}|loin_{k}']=(*B[f'{c}|loin_{k}'],(2,),None,1)
        if f'{c}|pantographe' in B: b=B[f'{c}|pantographe']; M[f'{c}|pantographe']=(*b,(0,1),[(None,b[0])],1)
        for e in ('ar','av'):
            if f'{c}|soufflet_{e}' not in B: continue
            b=B[f'{c}|soufflet_{e}']; M[f'{c}|soufflet_{e}']=(*b,(0,),None,0); M[f'{c}|passage_{e}']=(*B[f'{c}|passage_{e}'],(0,),None,0)
        L=[B[f'{c}|{k}'] for k in ('caisse','dehors','vitres_g','vitres_d','pantographe') if f'{c}|{k}' in B]; L[0]=[x[L[0][2]!='noir'] for x in L[0]]; r=g['roue']/2
        for i,x in enumerate(g['bogies']): L+=[pose(bog(c,i),x)]+[pose(B['essieu'],x+m*g['empattement']/2,0,r) for m in (1,-1)]
        L+=[pose(B[f'vantail_{s}_{a}{f}'],p+m*g['vantaux']/4,t*g['largeur']/2) for p in g['portes'] for s,t in (('g',1),('d',-1)) for a,m in (('av',1),('ar',-1)) for f in ('','_vitre')]
        j=[np.concatenate(x) for x in zip(*L)]; M[f'{c}|voiture3']=(*j,(3,),[(None,j[0])],1); M[f'{c}|voiture4']=(*volume(TV,c,g),(4,),None,0)      # au-delà de 400 m : maquette de volumes, bouts de soufflet compris
    for s in 'gd':
        for a in ('av','ar'):
            v=f'vantail_{s}_{a}'; tout=np.concatenate([B[v][0],B[v+'_dedans'][0]]); M[v]=(*B[v],(0,1),[(None,tout)],1); M[v+'_dedans']=(*B[v+'_dedans'],(0,1),[(None,tout)],1); M[v+'_vitre']=(*B[v+'_vitre'],(0,),None,0)
    # bogies : cachés par la caisse et les coffres, dans la voiture droite et dans les deux sens de courbe ; essieux : à tout angle de rotation
    ou=dict(bogie=[(c,i) for c in CARS for i in (0,1) if bog(c,i) is B['bogie']],bogie_tete=[('extremite',1)],bogie_ar=[('extremite',0)])
    for b,l in ou.items():
        if b in B and l: M[b]=(*B[b],(0,1),[((x:=geo[c]['bogies'][i],a),np.concatenate([fixe[c],tourne(B[b][0],a)+[x,0,0]])) for c,i in l[:3] for a in (0,.10,-.10)],1)
    e=geo[CARS[0]]['empattement']/2; r=geo[CARS[0]]['roue']/2; c,i=ou['bogie'][0]; x=geo[c]['bogies'][i]
    LUM.update({f'{c}|{k}':(None,np.concatenate([fixe[c]]+[bog(c,i)[0]+[x,0,0] for i,x in enumerate(geo[c]['bogies'])]),1.2 if k!='salle' else .8,k!='salle') for c in CARS for k in ('dehors','salle','nez') if f'{c}|{k}' in B}); LUM.update({b:((geo[l[0][0]]['bogies'][l[0][1]],0.),np.concatenate([fixe[l[0][0]],B[b][0]+[geo[l[0][0]]['bogies'][l[0][1]],0,0]]),1.2,True) for b,l in ou.items() if b in B and l})
    M['essieu']=(*B['essieu'],(0,1),[(('e',x+e,t,r),np.concatenate([fixe[c],B['bogie'][0]+[x,0,0],tourne(B['essieu'][0],t,'y')+[x+e,0,r]])) for t in np.arange(8)*np.pi/4],1); return M
def placer(P,p):
    if p is None: return P
    return tourne(P,p[2],'y')+[p[1],0,p[3]] if p[0]=='e' else tourne(P,p[1])+[p[0],0,0]
if __name__=='__main__':
    J=pathlib.Path(sys.argv[1]).resolve(); fam=sys.argv[2]; M=pieces(J/f'detail_{fam}.npz',fam); W=tempfile.mkdtemp(); R={}; bil={}; ta=[]; libres=[]; masque={}; tex=str(J/f'palette_{fam}.png'); Q.image(fam).save(tex)
    with ProcessPoolExecutor(PROCS) as ex:
        F=[]
        for n,(P,N,K,L,O,_) in M.items():
            for d,loin in {(True,0) if l==0 else (False,BORNES[l]) for l in L} if O else ():
                for p,o in O:
                    X=placer(P,p)
                    for z in range(0,len(P),9000): F.append(ex.submit(voir,((n,loin),X[z:z+9000],o,d and n.split('|')[-1] in ('caisse','salle','tissu','dehors','nez','doublure'),loin,z)))
        for f in F: (n,loin),z,v,e=f.result(); m=masque.setdefault((n,loin),{}); m[z]=m[z]|v if z in m else v
        dessin=np.load(J/f'detail_{fam}.npz')
        for n,(P,N,K,L,O,simp) in M.items():
            U=dessin[n+'#U'] if n+'#U' in dessin.files else np.repeat(np.c_[Q.u(K),np.full(len(K),.5)][:,None],3,1)
            for l in L:
                q=np.concatenate([v for _,v in sorted(masque[n,BORNES[l]].items())]) if O else np.ones(len(P),bool)
                if l==0 and n.endswith('|salle') and n[:-5]+'tissu' in M: q=q&~np.isin(K,TI.DESSIN)
                V,I=soude(P[q],N[q],U[q]); x=f'{n}_l{l}'; bil[x]=[len(P),int(q.sum()),len(I)]; d=dict(NIV[l]); l or d.update(PRES[fam][0]); feux='feux' in n
                if n.endswith(('nez','nezloin')) and l>1: d.update([None,None,dict(tol=.010,ecart=.014,cos=.4,petit=.03,pas=.05),dict(tol=.022,ecart=.034,petit=.08,pas=.1),dict(petit=.4)][l])      # la face se reconnaît de loin
                if n.endswith('|nez') and l<2: d.update([dict(tol=.002,ecart=.0025,cos=.9985,n=.08),dict(tol=.005,ecart=.006,cos=.995,n=.05)][l])      # 3 et 6 degrés : au-delà, des stries se voient en jeu sur la peinture lisse
                if n.endswith('|caisse') and l<2: d.update([dict(cos=.9985,n=.06),dict(cos=.995,n=.04)][l])
                if n=='extremite|caisse' and not l: d.update(tol=.001,ecart=.0012,cos=.9995,n=.10)      # flanc courbe près du nez : des stries se voyaient autour du logo
                if n.endswith('_dedans') and not l: d.update(tol=.0008,ecart=.001,cos=.95)      # doublure des vantaux : le joint central ondulait
                if n.endswith('doublure'): d['petit']=.4
                if n.endswith('|salle') and not l: d.update(PRES[fam][1])      # intérieur vu à travers les vitres ou par la caméra de bord
                if feux and not l: d.update(tol=.0015,ecart=.002,cos=.9)      # anneaux posés 5 mm devant la face : 2 mm au plus
                if n.endswith('voiture3'): d.update(petit=.35)
                if n.endswith('salle') and l: d.update(petit=(.04,.30)[l-1],tol=(.030,.055)[l-1],ecart=(.036,.08)[l-1])      # intérieur vu à travers les baies
                if d['petit'] and simp and not feux: I=isoles(V,I,d['petit'])
                f=f"{W}/{x.replace('|','__')}".replace('\\','/'); V.astype('<f4').tofile(f+'.v'); I.astype('<u4').tofile(f+'.i')
                if x.rsplit('|')[-1] in LIBRES: libres.append(dict(d,f=f,s=f,cible=x.rsplit('|')[-1])); shutil.copy(f+'.i',f+'.o')
                elif len(I)>60 and (simp or feux): ta.append(dict(f=f,s=f,niv=l,garde=0,**d))
                else: shutil.copy(f+'.i',f+'.o')
        print('visibles : fait,',len(ta),'mailles a simplifier',flush=True); js=glob.glob(str(TR/'.venv-mailles/node/node_modules/meshoptimizer/meshopt_simplifier.js'))[0]; act=ta; bons=set()
        for t in libres:                                      # niveaux éloignés : tolérance relevée jusqu'au nombre voulu, sans contrôle de fidélité
            for tol in (.008,.012,.016,.02,.025,.03,.037,.045,.055,.07,.085,.1,.14,.2,.3,.45):
                json.dump(dict(taches=[dict(t,tol=tol,n=.02,uv=LIBRES[t['cible']][1],prune=True,garde=1,cos=-2)],meshopt=js),open(f'{W}/libre.json','w')); subprocess.run(['node',str(COM/'simplifier.mjs'),f'{W}/libre.json'],check=True); k=os.path.getsize(t['f']+'.o')//12
                if k<=LIBRES[t['cible']][0]: break
            print(os.path.basename(t['f']),k,'triangles, tolérance',tol,flush=True)
        for tour in range(TOURS):
            ps=[]
            for k in range(8):
                if act[k::8]: json.dump(dict(taches=act[k::8],meshopt=js),open(f'{W}/t{k}.json','w')); ps.append(subprocess.Popen(['node',str(COM/'simplifier.mjs'),f'{W}/t{k}.json']))
            assert not any([p.wait() for p in ps]); mal={}; lit=lambda L,t:list(ex.map(controle,[(x['f'],x,x['niv'],t,tex) for x in L])); res=lit(act,tour); prop=[t for t,r in zip(act,res) if not r[2]]
            if tour<10 and prop: res=[r for r in res if r[2]]+lit(prop,99)      # propre sur l'échantillon : contrôle complet
            for f,v,n in res:
                if not n: shutil.copy(f+'.o',f+'.bon'); bons.add(f); continue
                l=np.fromfile(f+'.l','u1') if os.path.exists(f+'.l') else np.zeros(os.path.getsize(f+'.v')//32,'u1'); av=l.sum(); l[v]=1
                if l.sum()==av: I=np.fromfile(f+'.i','<u4').reshape(-1,3); q=np.zeros(len(l),bool); q[v]=1; l[I[q[I].any(1)].ravel()]=1
                l.tofile(f+'.l'); mal[f]=n
            act=[t for t in act if t['f'] in mal]; print('tour',tour+1,':',len(act),'a reprendre,',sum(mal.values()),'points fautifs',flush=True)
            if not act: break
    garde=[]
    for t in ta:
        if t['f'] in bons: shutil.copy(t['f']+'.bon',t['f']+'.o')
        else:                                                 # jamais propre : maille du niveau plus proche, sinon l'original
            a=f"{t['f'][:-1]}{int(t['f'][-1])-1}"; ok=t['niv']>0 and os.path.exists(a+'.o'); garde.append(os.path.basename(t['f'])+(' (niveau précédent)' if ok else ''))
            for e in 'vio' if ok else '': shutil.copy(f'{a}.{e}',f"{t['f']}.{e}")
            ok or shutil.copy(t['f']+'.i',t['f']+'.o')
    for x in bil:
        f=f"{W}/{x.replace('|','__')}"; V=np.fromfile(f+'.v','<f4').reshape(-1,8).astype(float); I=np.fromfile(f+'.o','<u4').reshape(-1,3).astype(int); X=V[I]; a=np.linalg.norm(np.cross(X[:,1,:3]-X[:,0,:3],X[:,2,:3]-X[:,0,:3]),axis=1); I=I[a>1e-10]; u,i=np.unique(I.ravel(),return_inverse=True); V=V[u]; n,l=x.rsplit('_l',1)
        if not n.endswith('|tissu'): V[:,7]=Q.rang(1.)
        if n in LUM and l in '01':                          # part de ciel vue de chaque sommet : rangée de la palette, canal d'occlusion du jeu
            p,o,po,sol=LUM[n]; np.savez(f'{W}/lum.npz',p=placer(V[:,:3],p),n=V[:,3:6],o=o,portee=po,sol=sol); subprocess.run([sys.executable,'-B',str(COM/'lumiere.py'),f'{W}/lum.npz',f'{W}/lum.npy'],check=True); q=np.clip(np.load(f'{W}/lum.npy')/.72,.12,1); V[:,7]=Q.rang(.6+.4*q if n.endswith('|nez') else q)      # peinture lisse du nez : ombre douce, sinon chaque long triangle se devine
        R[x+'#V'],R[x+'#I']=V,i.reshape(-1,3); bil[x].append(len(I))
    np.savez_compressed(J/f'mailles_{fam}.npz',**R); json.dump(dict(colonnes=['départ','visibles','soudés','simplifiés'],pieces=bil,gardees_telles_quelles=garde),open(J/f'bilan_{fam}.json','w',encoding='utf8'),indent=0,ensure_ascii=False); shutil.rmtree(W)
    print('ALLEGER',fam,*np.sum(list(bil.values()),axis=0),'(depart, visibles, soudes, simplifies)','; gardees telles quelles',garde)
