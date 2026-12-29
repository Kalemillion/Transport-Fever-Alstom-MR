"""Cherche les faces visibles à l'envers (le jeu ne les dessine pas) : rayons depuis des points de vue extérieurs.
blender --background maquettes/MR_motrice_extremite.blend --python faces_envers.py   -> bilan par objet, matière et position"""
import bpy, math, numpy as np
from collections import Counter
from mathutils import Vector
for n in ('anneau_avant','anneau_arriere','pantographe_leve'): bpy.data.objects[n].hide_viewport=True
bpy.context.view_layer.update(); D=bpy.context.evaluated_depsgraph_get(); S=bpy.context.scene; cnt=Counter(); ex={}; tot=0
vues=[((17,-.6,1.9),(8,0,1.9)),((18,-7.5,2.1),(3.6,0,1.85)),((18,7.5,1.4),(5,0,1.6)),((11.6,-2.6,1.25),(8.5,-.75,1.05)),((11.6,2.6,1.6),(8.5,.75,1.1)),((14.4,-2.9,2),(8.4,0,1.9)),((14,-9,9.5),(1.5,0,2.9)),((-14,8,8),(-2,0,2.9)),((-15,-6,3.2),(-6,0,2.2)),((8.6,-5,.6),(6.3,-1,.55)),((-3.4,-5,.6),(-6,-1,.55)),((4,-7,.35),(1,-1,.6)),((2,7,.35),(-1,1,.6)),((.4,-24,1.9),(.4,0,1.9)),((.4,24,1.9),(.4,0,1.9)),((12.2,-1.6,.75),(9,0,.85))]
for p,q in vues:
    p,q=Vector(p),Vector(q); f=(q-p).normalized(); r=f.cross(Vector((0,0,1))).normalized(); u=r.cross(f); d=(q-p).length; w=.36 if d<20 else .42
    for i in np.linspace(-w,w,300):
        for j in np.linspace(-w*.62,w*.62,186):
            v=(f+r*i+u*j).normalized(); o=p.copy()
            for _ in range(12):
                h,l,n,k,ob,_m=S.ray_cast(D,o,v)
                if not h: break
                me=ob.data; m=me.materials[me.polygons[k].material_index].name
                if m=='verre': o=l+v*.0005; continue
                tot+=1
                if n.dot(v)>1e-3: c=(ob.name,m); cnt[c]+=1; ex.setdefault(c,[]).append(tuple(round(t,3) for t in l))
                break
print('ENVERS',sum(cnt.values()),'sur',tot)
import os,json; H=os.path.dirname(os.path.abspath(__file__)); f_=os.path.join(os.path.dirname(os.path.dirname(H)),'controle','controle_MR_extremite.json'); j=json.load(open(f_,encoding='utf8')); j['faces_a_l_envers']=dict(rayons=tot,touches=sum(cnt.values()),part_pour_mille=round(1000*sum(cnt.values())/tot,2)); json.dump(j,open(f_,'w',encoding='utf8'),ensure_ascii=False,indent=1)
for c,k in cnt.most_common(): e=ex[c]; print('ENVERS',c,k,e[0],e[len(e)//2],e[-1])
