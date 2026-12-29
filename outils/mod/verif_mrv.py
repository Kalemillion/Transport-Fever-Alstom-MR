"""Contrôles de la motrice MRV détaillée, sur le maillage enregistré.
blender --background maquettes/MRV_motrice_extremite.blend --python verif_mrv.py   -> controle/controle_MRV_extremite.json
Même méthode que verif_mr_extremite.py. Les photos ont servi à l'ajustement : contrôle de fidélité aux relevés, pas preuve indépendante."""
import bpy, os, sys, json, numpy as np
from mathutils import Matrix, Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import geometrie as G, nez_mrv as N
TOL_MOY,TOL_P95=.010,.025
J=json.load(open(os.path.join(H,'entrees','cameras_MRV.json'),encoding='utf8')); C=J['cameras']; ZC,ZD=J['niveaux']; T=json.load(open(os.path.join(H,'entrees','traces_MRV.json'),encoding='utf8'))
def aretes(n,f):
    o=bpy.data.objects[n]; m=o.data; M=o.matrix_world; V=np.array([M@v.co for v in m.vertices]); d={}; mt=[k.name.split('.')[0] for k in m.materials]
    for p in m.polygons:
        for e in p.edge_keys: d.setdefault(e,[]).append(mt[p.material_index])
    r=[(V[a],V[b]) for (a,b),k in d.items() if f(k,V[a],V[b])]; return np.array(r) if r else np.zeros((0,2,3))
def pres(c,d):                                              # arête dont les deux bouts sont à moins de d du contour voulu
    q=N.C[c]; s=np.linspace(0,1,12)[:,None]; q=np.vstack([a+(b-a)*s for a,b in zip(q,q[1:])]); return lambda k,a,b:all(np.min(np.linalg.norm(q-[abs(p[1]),p[2]],axis=1))<d for p in (a,b))
A=dict(ext=np.vstack([aretes(n,pres('ext',.012)) for n in ('nez','masque')]),led_e=aretes('anneau',pres('led_e',.005)),led_i=aretes('anneau',pres('led_i',.005)),vit=np.vstack([aretes(n,pres('vit',.012)) for n in ('masque','pare_brise')]))
FL=np.vstack([aretes(o.name,lambda k,a,b:(len(set(k))>1 or len(k)==1) and min(abs(a[1]),abs(b[1]))>1.0) for o in bpy.data.objects if o.name=='caisse' or o.name.startswith('porte')])
def proj(p,X):
    X=np.array(X,float); X[...,2]=np.interp(X[...,2],ZD,ZC)+np.where(X[...,2]>ZD[-1],X[...,2]-ZD[-1],0)          # hauteurs du dossier -> hauteurs du calage
    c=C[p]; W,h=c['taille']; R=np.array(Matrix.Rotation(np.linalg.norm(c['rotvec']),3,Vector(c['rotvec']))); q=X@R.T+c['t']; u,v=q[...,0]/q[...,2],q[...,1]/q[...,2]; d=1+c['k1']*(u*u+v*v); f=c['f_milliers_px']*1000; return np.stack([W/2+f*u*d,h/2+f*v*d],-1),q[...,2]
def ecart(p,uv,E):
    s,z=proj(p,E.reshape(-1,3)); s=s.reshape(-1,2,2); z=z.reshape(-1,2).mean(1); a,d=s[:,0],s[:,1]-s[:,0]; dd=np.maximum((d*d).sum(1),1e-9); r=[]
    for q in np.array(uv,float): t=np.clip(((q-a)*d).sum(1)/dd,0,1); e=np.linalg.norm(a+t[:,None]*d-q,axis=1); i=e.argmin(); r.append(e[i]*z[i]/(C[p]['f_milliers_px']*1000))
    return np.array(r)
res={}; tous=[]; loin=[]
for k,d in [*T['contours'].items(),('flanc',{p:[q[2:] for q in v] for p,v in T['flanc'].items()})]:
    for p,uv in d.items(): m=ecart(p,uv,FL if k=='flanc' else A[k]); res.setdefault(p,{})[k]=dict(points=len(uv),median_mm=round(float(np.median(m)*1000),1),au_dela_de_25mm=int((m>TOL_P95).sum()),moyen_mm=round(float(m.mean()*1000),1),p95_mm=round(float(np.percentile(m,95)*1000),1),max_mm=round(float(m.max()*1000),1)); tous.append(m); loin+=[(p,k,[round(x) for x in uv[i][-2:]],round(float(m[i]*1000))) for i in np.where(m>TOL_P95)[0]]
m=np.concatenate(tous); st=dict(points=len(m),median=round(float(np.median(m)*1000),1),au_dela_de_25mm=int((m>TOL_P95).sum()),moyen_sans_ces_points=round(float(m[m<=TOL_P95].mean()*1000),1),moyen=round(float(m.mean()*1000),1),p95=round(float(np.percentile(m,95)*1000),1),max=round(float(m.max()*1000),1)); ko=[f'{p}/{k}' for p,d in res.items() for k,r in d.items() if r['moyen_mm']>TOL_MOY*1000 or r['p95_mm']>TOL_P95*1000]
def boite(f): V=np.vstack([[o.matrix_world@v.co for v in o.data.vertices] for o in bpy.data.objects if o.type=='MESH' and f(o.name)]); return V.min(0),V.max(0)
g=G.MRV; a,b=boite(lambda n:True); ca,cb=boite(lambda n:n=='caisse'); na,nb=boite(lambda n:n in('nez','masque')); ra,rb=boite(lambda n:'essieu' in n)
co=[('Largeur de caisse',cb[1]-ca[1],2.45,2.55,'S008 : 2,50 m environ'),('Hauteur hors tout',b[2],3.85,4.00,'S008'),('Pointe du nez',nb[0],8.02,8.14,'M08 : 8,08'),('Bout d’attelage',b[0],8.58,8.74,'M08 : 8,66'),('Bas des roues, boudins compris',ra[2],-.035,-.020,'boudin ≈ 28 mm')]
co=[dict(cote=n,valeur=round(float(x),3),min=l,max=u,source=s,ok=bool(l<=x<=u)) for n,x,l,u,s in co]
M=[o for o in bpy.data.objects if o.type=='MESH']; tri={o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in M}; deg=sum(p.area<1e-9 for o in M for p in o.data.polygons)
out=dict(date='2026-12-27',points_ecartes_avant_ajustement=T['points_ecartes'],tolerance=dict(moyenne_mm=10,p95_mm=25),ecarts=res,forme_mm=st,forme_dans_la_tolerance=bool(m.mean()<=TOL_MOY and np.percentile(m,95)<=TOL_P95),series_au_dessus_du_seuil=ko,note_points_lointains="Points à plus de 25 mm : suivi automatique accroché au logo, à l'attelage ou au décor du hall, vérifié sur les photos le 27 décembre 2026. Ils pèsent sur la moyenne et sur les séries signalées.",cotes=co,faces_degenerees=deg,triangles_total=sum(tri.values()),triangles=tri)
json.dump(out,open(os.path.join(G.RACINE,'controle','controle_MRV_extremite.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
for p,d in res.items(): print('CTRL',p,{k:tuple(r.values()) for k,r in d.items()})
print('CTRL global',st,out['forme_dans_la_tolerance'],'au-dessus',ko); [print('CTRL',c) for c in co]; [print('LOIN',*x) for x in loin]; print('CTRL dégénérées',deg,'triangles',out['triangles_total'],{k:len(v) for k,v in A.items()})
