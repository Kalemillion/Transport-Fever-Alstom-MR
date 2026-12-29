"""Réimporte chaque FBX dans Blender et compare ses dimensions à geometrie.py."""
import bpy, os, sys, glob, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import geometrie as G
from mathutils import Vector
o={}
for p in sorted(glob.glob(os.path.join(G.RACINE,'maquettes/fbx/*/*.fbx'))):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p); bpy.context.view_layer.update()
    M=[x for x in bpy.data.objects if x.type=='MESH']; n=os.path.basename(p)[:-4]; mr='mrv' not in n; g=G.voiture('MR6' if mr else 'MRV','E' if 'extremite' in n else 'I')
    P=[x.matrix_world@Vector(v) for x in M if not x.name.split('__')[-1].startswith('attelage') for v in x.bound_box]; d=[max(q[i] for q in P)-min(q[i] for q in P) for i in range(3)]
    att=(g['nez'] or g['av'])-g['arr']; o[n]=dict(objets=len(M),triangles=sum(len(f.vertices)-2 for x in M for f in x.data.polygons),longueur=round(max(d[0],d[1]) if d[0]>5 or d[1]>5 else d[0],3),attendue=round(att,3),axe='X' if d[0]>d[1] else 'Y',dims=[round(x,3) for x in d])
json.dump(o,open(os.path.join(G.RACINE,'controle/controle_fbx.json'),'w'),indent=1); [print('FBX',k,v) for k,v in o.items()]
