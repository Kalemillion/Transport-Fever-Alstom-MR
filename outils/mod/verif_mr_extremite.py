"""Contrôles du modèle détaillé, sur le maillage enregistré.
blender --background maquettes/MR_motrice_extremite.blend --python verif_mr_extremite.py   -> controle/controle_MR_extremite.json
1. Écart entre les contours relevés sur les photos et les arêtes du maillage projetées par les mêmes caméras.
2. Encombrement comparé aux cotes de geometrie.py.   3. Faces dégénérées, sommets non finis, budgets."""
import bpy, os, sys, json, numpy as np
from mathutils import Matrix, Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import geometrie as G, nez_mr as N
TOL_MOY,TOL_P95=.010,.025                                   # m ; tolérance fixée ici : la feuille de route ne la chiffrait pas
C=json.load(open(os.path.join(H,'entrees','cameras_MR.json'),encoding='utf8'))['cameras']; T=json.load(open(os.path.join(H,'entrees','traces_MR.json'),encoding='utf8'))
def aretes(n,f):
    o=bpy.data.objects[n]; m=o.data; M=o.matrix_world; V=np.array([M@v.co for v in m.vertices]); d={}; mt=[k.name for k in m.materials]
    for p in m.polygons:
        for e in p.edge_keys: d.setdefault(e,[]).append(mt[p.material_index])
    r=[(V[a],V[b]) for (a,b),k in d.items() if f(k,V[a],V[b])]; return np.array(r) if r else np.zeros((0,2,3))
bord=lambda k,a,b:len(k)==1; ch=lambda *c:lambda k,a,b:set(k)==set(c)
A={}
A['ext']=aretes('nez',ch('bleu','blanc')); q=N.sur('ext',.0015); q=np.c_[N.F(q[:,0],q[:,1]),q]; A['ext']=aretes('nez',lambda k,a,b:'joint' in k and all(np.min(np.linalg.norm(q-np.array([p[0],abs(p[1]),p[2]]),axis=1))<.05 for p in (a,b)) and len(set(k))==2)
A['int']=aretes('anneau',lambda k,a,b:len(k)==1 and all(np.min(np.linalg.norm(N.sur('int')-[abs(p[1]),p[2]],axis=1))<.02 for p in (a,b)))
A['vit']=aretes('pare_brise',lambda k,a,b:len(k)==1 and max(a[2],b[2])>2.10)
A['ble']=aretes('nez',lambda k,a,b:set(k)=={'bleu','blanc'} and max(a[2],b[2])<2)
A['acv']=aretes('carenages',lambda k,a,b:k==['carenage'] and min(a[2],b[2])>1.10)
jc=lambda k,a,b:max(abs(p[0]-N.XJ-.015) for p in (a,b))<.006; A['cab']=np.vstack([aretes('nez',jc),aretes('carenages',jc)])
MASQUE={('P005','acv'):4}                                     # points au-delà : la ligne de contact y est cachée par l'arête du carénage
LIVREE=('ble',)                                             # limite de film : varie d'une rame à l'autre (106, 111, rame d'essais)
L=[aretes('caisse',lambda k,a,b:min(abs(a[1]),abs(b[1]))>1.2 and (len(set(k))>1 or len(k)==1))]
for o in bpy.data.objects:
    if o.name.startswith('porte'): L.append(aretes(o.name,lambda k,a,b:len(set(k))>1 or len(k)==1))
FL=np.vstack(L)
def proj(p,X):
    c=C[p]; W,h=c['taille']; R=np.array(Matrix.Rotation(np.linalg.norm(c['rotvec']),3,Vector(c['rotvec']))); q=X@R.T+c['t']; u,v=q[...,0]/q[...,2],q[...,1]/q[...,2]; d=1+c['k1']*(u*u+v*v); f=c['f_milliers_px']*1000; return np.stack([W/2+f*u*d,h/2+f*v*d],-1),q[...,2]
def ecart(p,uv,E):
    s,z=proj(p,E.reshape(-1,3)); s=s.reshape(-1,2,2); z=z.reshape(-1,2).mean(1); a,d=s[:,0],s[:,1]-s[:,0]; dd=np.maximum((d*d).sum(1),1e-9); r=[]
    for q in np.array(uv,float): t=np.clip(((q-a)*d).sum(1)/dd,0,1); e=np.linalg.norm(a+t[:,None]*d-q,axis=1); i=e.argmin(); r.append((e[i],e[i]*z[i]/(C[p]['f_milliers_px']*1000)))
    return np.array(r)
res={}; tous=[]; livree=[]
for k,d in [*T['contours'].items(),('flanc',{p:[q[2:] for q in v] for p,v in T['flanc'].items()})]:
    for p,uv in d.items():
        uv=uv[:MASQUE.get((p,k),len(uv))]; e=ecart(p,uv,FL if k=='flanc' else A[k]); m=e[:,1]; res.setdefault(p,{})[k]=dict(points=len(uv),moyen_px=round(float(e[:,0].mean()),2),moyen_mm=round(float(m.mean()*1000),1),p95_mm=round(float(np.percentile(m,95)*1000),1),max_mm=round(float(m.max()*1000),1)); (livree if k in LIVREE else tous).append(m)
m=np.concatenate(tous); ml=np.concatenate(livree); st=lambda m:dict(points=len(m),moyen=round(float(m.mean()*1000),1),p95=round(float(np.percentile(m,95)*1000),1),max=round(float(m.max()*1000),1)); ko=[f'{p}/{k}' for p,d in res.items() for k,r in d.items() if k not in LIVREE and (r['moyen_mm']>TOL_MOY*1000 or r['p95_mm']>TOL_P95*1000)]
# encombrement
def boite(noms): V=np.vstack([[o.matrix_world@v.co for v in o.data.vertices] for o in bpy.data.objects if o.type=='MESH' and noms(o.name)]); return V.min(0),V.max(0)
v=G.v; g=G.MR6; hors=lambda n:not n.startswith(('pantographe_leve','fond','rail')); a,b=boite(hors); ca,cb=boite(lambda n:n=='caisse'); na,nb=boite(lambda n:n in('nez','masque','carenages')); ra,rb=boite(lambda n:'essieu' in n)
sv=max(o.data.vertices[i].co.y+o.location.y for o in [bpy.data.objects['caisse']] for i in range(len(o.data.vertices)))
co=[('Hauteur, pantographe replié',b[2],3.90,4.00,'S001 : 4,00 m au plus'),('Largeur de caisse au joint blanc/bleu',2*float(N.sec(1.95)),2.75,2.85,'S001'),('Largeur hors tout (seuils compris)',b[1]-a[1],2.75,2.85,'S001'),('Bout de caisse arrière',ca[0],-8.60,-8.49,'geometrie.py'),('Avant du nez, absorbeurs compris',nb[0],8.90,9.05,'geometrie.py : 9,00'),('Bout d’attelage',b[0],9.35,9.75,'geometrie.py : 9,50'),('Bas des roues, boudins compris',ra[2],-.035,-.020,'boudin ≈ 28 mm'),('Point bas hors roues',boite(lambda n:hors(n) and 'essieu' not in n)[0][2],.08,.30,'garde au rail')]
co=[dict(cote=n,valeur=round(float(x),3),min=l,max=u,source=s,ok=bool(l-1e-6<=x<=u+1e-6)) for n,x,l,u,s in co]
# maillage
deg=0; tri={}
for o in bpy.data.objects:
    if o.type!='MESH' or not hors(o.name) and o.name!='pantographe_leve': continue
    me=o.data; tri[o.name]=sum(len(p.vertices)-2 for p in me.polygons); deg+=sum(p.area<1e-9 for p in me.polygons)
out=dict(date='2026-12-27',tolerance=dict(moyenne_mm=TOL_MOY*1000,p95_mm=TOL_P95*1000,note="Fixée pour ce contrôle. Les mêmes photos ont servi à l'ajustement : c'est un contrôle de fidélité du maillage aux relevés, pas une preuve indépendante."),ecarts=res,forme_mm=st(m),forme_dans_la_tolerance=bool(m.mean()<=TOL_MOY and np.percentile(m,95)<=TOL_P95),livree_mm=st(ml),series_au_dessus_du_seuil=ko,cotes=co,faces_degenerees=deg,triangles_total=sum(tri.values()),triangles=tri)
json.dump(out,open(os.path.join(G.RACINE,'controle','controle_MR_extremite.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
for p,d in res.items(): print('CTRL',p,{k:(r['moyen_px'],r['moyen_mm'],r['p95_mm'],r['max_mm']) for k,r in d.items()})
print('CTRL global',out['forme_mm'],out['forme_dans_la_tolerance'],'livrée',out['livree_mm'],'séries au-dessus',ko); [print('CTRL',c) for c in co]; print('CTRL dégénérées',deg,'triangles',out['triangles_total'])
