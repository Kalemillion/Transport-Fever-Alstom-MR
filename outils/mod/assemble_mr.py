"""Assemble les rames MR détaillées à partir des quatre modèles.
blender --background --python assemble_mr.py -- MR3V | MR6V | MRV   -> maquettes<rame>_exterieur.blend
X = 0 au centre de la rame, voiture 1 côté + ; compositions et sens : geometrie.RAMES."""
import bpy, sys, os, math
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import geometrie as G
nom=sys.argv[sys.argv.index('--')+1]; B=os.path.join(G.RACINE,'maquettes'); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.unit_settings.system='METRIC'
FI=dict(E='MRV_motrice_extremite',R='MRV_remorque',J='MRV_raccord') if nom=='MRV' else dict(E='MR_motrice_extremite',M='MR_motrice_intermediaire',R='MR_remorque',J='MR_raccord'); MOD={}
def modele(k):
    if k not in MOD:
        with bpy.data.libraries.load(os.path.join(B,FI[k]+'.blend')) as (a,b): b.objects=a.objects
        MOD[k]=list(b.objects)
        for o in MOD[k]:                                    # une seule version de chaque matière
            for s in o.material_slots:
                n=s.material.name.split('.')[0]
                if s.material.name!=n: s.material=bpy.data.materials.get(n) or s.material
                s.material.name=n
    return MOD[k]
def pose(k,titre,x,sens,feu=None):
    c=bpy.data.collections.new(titre); S.collection.children.link(c); e=bpy.data.objects.new(titre,None); c.objects.link(e); e.location.x=x; e.rotation_euler.z=0 if sens>0 else math.pi
    for o in modele(k):
        q=o.copy(); c.objects.link(q); q.parent=e; q.name=f'{titre}_{o.name.split(".")[0]}'
        if o.name.split('.')[0] in ('anneau_avant','anneau_arriere'): q.hide_render=q.hide_viewport=o.name.split('.')[0]!='anneau_'+feu
    return e
r=G.rame(nom); 
for i,c in enumerate(r): pose('E' if c['type']=='E' else 'M' if c['motrice'] else 'R',c['role'],c['x'],c['sens'],'avant' if i==0 else 'arriere')
for i,(a,b) in enumerate(zip(r,r[1:])):                     # cadre du soufflet côté opposé à la motrice d'extrémité la plus proche (vu entre 1-2 et 2-3)
    x=(a['x']+b['x'])/2; pose('J',f'raccord_{i+1}_{i+2}',x,1 if i<len(r)//2 else -1)
for o in [o for o in bpy.data.objects if not o.users_collection]: bpy.data.objects.remove(o)
bpy.data.orphans_purge(do_recursive=True); bpy.context.view_layer.update()
print('RAME',nom,'voitures',len(r),'triangles visibles',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in S.objects if o.type=='MESH' and not o.hide_render),'matières',len(bpy.data.materials))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B,nom+'_exterieur.blend'),compress=True)
