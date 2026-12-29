"""Contrôle d'une rame MR ou MRV assemblée : cotes, dégénérées, triangles, faces visibles à l'envers sur les voitures 2 et 3 et leurs raccords.
blender --background maquettes/MR6V_exterieur.blend --python verif_mr_rames.py   -> controle/controle_<rame>_exterieur.json"""
import bpy, os, sys, json, numpy as np
from collections import Counter
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import geometrie as G
nom=os.path.basename(bpy.data.filepath).split('_')[0]; r=G.rame(nom); O=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and 'pantographe_leve' not in o.name]
def b(f): V=np.vstack([[o.matrix_world@v.co for v in o.data.vertices] for o in O if f(o.name)]); return V.min(0),V.max(0)
n=len(r); coq=lambda s:s.endswith(('_nez','_caisse')) or '_masque' in s or '_carenages' in s and nom!='MRV'; a,z=b(coq); t,u=b(lambda s:True); c=[b(lambda s,k=k:s==k['role']+'_caisse') for k in r]
L={'MR6V':108.0,'MR3V':54.0,'MRV':46.12}[nom]; mrv=nom=='MRV'; ctl=[('Longueur de nez à nez',z[0]-a[0],L-.10,L+.10,'M08' if mrv else 'S001'),('Largeur hors tout',u[1]-t[1],*((2.45,2.65) if mrv else (2.75,2.85)),'S008 : 2,50 m, seuils et absorbeurs en plus' if mrv else 'S001'),('Hauteur, pantographes repliés',u[2],3.90,4.00,'S001 : 4,00 m au plus'),('Bas des roues',b(lambda s:'essieu' in s)[0][2],-.04,.005,'plan du rail')]
if mrv: e=b(lambda s:'_carenages' in s); h=b(lambda s:'_attelage' in s); ctl+=[('Longueur sur absorbeurs',e[1][0]-e[0][0],46.3,46.8,'P016, P018'),('Longueur sur attelages',h[1][0]-h[0][0],46.9,47.5,'M08 ; S008 annonce 47 m')]
ctl+=[(f'Vide entre voitures {i+1} et {i+2}',c[i][0][0]-c[i+1][1][0],*((.80,1.05) if mrv else (.87,.95)),'geometrie.py' if mrv else 'M01') for i in range(n-1)]
pa=[(i+1,b(lambda s,k=k:s==k['role']+'_pantographe_replie')) for i,k in enumerate(r) if k['panto']]; lu={1:-1,3:1,4:-1,6:1} if n==6 else {1:-1,3:1}       # about portant l'appareil : +1 vers la voiture 1
ctl+=[(f'Pantographe de la voiture {i}, écart au centre',float((p[0][0]+p[1][0])/2-r[i-1]['x']),*sorted((lu[i]*5.5,lu[i]*8.6)),'P005, P007' if n==6 else 'transposé de la MR6V') for i,p in pa]
ctl=[dict(cote=q,valeur=round(float(x),3),min=m,max=M,source=s,ok=bool(m-1e-6<=x<=M+1e-6)) for q,x,m,M,s in ctl]
me={o.data.name:o.data for o in O}; deg=sum(p.area<1e-9 for m in me.values() for p in m.polygons); ident=[list(o.matrix_world.to_scale()) for o in O]; neg=sum(min(s)<0 for s in ident)
tri={k['role']:sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in O if o.name.startswith(k['role']+'_')) for k in r}
for o in bpy.data.objects:
    if o.type=='MESH' and o not in O: o.hide_viewport=True
bpy.context.view_layer.update(); D=bpy.context.evaluated_depsgraph_get(); S=bpy.context.scene; cnt=Counter(); ex={}; tot=0; X=[k['x'] for k in r]; j=[(p+q)/2 for p,q in zip(X,X[1:])]
vues=[]
for x in X[1:3]: vues+=[((x+m*5,s*11,h),(x+m*2.5,0,q)) for m in (1,-1) for s in (1,-1) for h,q in ((1.6,1.6),(8.5,3.2),(.35,.7))]
for x in j[:3]: vues+=[((x+m*3.5,s*5,h),(x,s*.6,q)) for m in (1,-1) for s in (1,-1) for h,q in ((1.9,2.0),(5.5,3.4),(.4,.8))]
for p,q in vues:
    p,q=Vector(p),Vector(q); f=(q-p).normalized(); d=f.cross(Vector((0,0,1))).normalized(); w=d.cross(f)
    for i in np.linspace(-.5,.5,150):
        for k in np.linspace(-.31,.31,94):
            v=(f+d*i+w*k).normalized(); o=p.copy()
            for _ in range(12):
                h,l,nn,ix,ob,_m=S.ray_cast(D,o,v)
                if not h: break
                m=ob.data.materials[ob.data.polygons[ix].material_index].name.split('.')[0]
                if m=='verre': o=l+v*.0005; continue
                tot+=1
                if nn.dot(v)>1e-3: e=(ob.name.split('_',1)[1] if not ob.name.startswith('raccord') else 'raccord',m); cnt[e]+=1; ex.setdefault(e,[]).append(tuple(round(g,3) for g in l))
                break
out=dict(date='2026-12-27',rame=nom,cotes=ctl,faces_degenerees=int(deg),echelles_negatives=neg,triangles_par_voiture=tri,triangles_rame=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in O),faces_a_l_envers=dict(rayons=tot,touches=sum(cnt.values()),part_pour_mille=round(1000*sum(cnt.values())/tot,2),detail={' / '.join(k):v for k,v in cnt.most_common(12)}))
json.dump(out,open(os.path.join(G.RACINE,'controle',f'controle_{nom}_exterieur.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
for q in ctl: print('CTRL',q['ok'],q['cote'],q['valeur'],(q['min'],q['max']))
print('CTRL dégénérées',deg,'négatives',neg,'triangles',out['triangles_rame'],tri); print('ENVERS',sum(cnt.values()),'sur',tot)
for k,v in cnt.most_common(14): e=ex[k]; print('ENVERS',k,v,e[0],e[len(e)//2],e[-1])
